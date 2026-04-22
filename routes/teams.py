from flask import Blueprint, render_template, request, redirect, session, abort
from extensions import mysql

team_bp = Blueprint("team", __name__)

# -------------------------
# VIEW TEAMS (GET)
# -------------------------
@team_bp.route("/teams", methods=["GET"])
def teams():
    if "user_id" not in session:
        return redirect("/login")

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT t.id, t.name, t.description,
               COUNT(tm.user_id) AS members
        FROM teams t
        LEFT JOIN team_members tm ON tm.team_id = t.id
        GROUP BY t.id
    """)
    teams = cur.fetchall()

    cur.execute("""
        SELECT tm.team_id, u.id AS user_id, u.name
        FROM team_members tm
        JOIN users u ON tm.user_id = u.id
    """)
    members = cur.fetchall()

    cur.execute("SELECT id, name FROM users WHERE role='Technician'")
    users = cur.fetchall()

    return render_template(
        "teams.html",
        teams=teams,
        members=members,
        users=users
    )

# -------------------------
# ADD TEAM (POST)
# -------------------------
@team_bp.route("/teams/add", methods=["POST"])
def add_team():
    if session.get("role") not in ("Manager", "Admin"):
        abort(403)

    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO teams (name, description) VALUES (%s, %s)",
        (request.form["team_name"], request.form.get("description"))
    )
    mysql.connection.commit()
    return redirect("/teams")

# -------------------------
# ADD MEMBER (POST)
# -------------------------
@team_bp.route("/teams/add-member", methods=["POST"])
def add_member():
    if session.get("role") not in ("Manager", "Admin"):
        abort(403)

    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO team_members (team_id, user_id)
        VALUES (%s, %s)
    """, (
        request.form["team_id"],
        request.form["user_id"]
    ))
    mysql.connection.commit()
    return redirect("/teams")

# -------------------------
# REMOVE MEMBER (POST)
# -------------------------
@team_bp.route("/teams/remove-member", methods=["POST"])
def remove_member():
    if session.get("role") not in ("Manager", "Admin"):
        abort(403)

    cur = mysql.connection.cursor()
    cur.execute("""
        DELETE FROM team_members
        WHERE team_id=%s AND user_id=%s
    """, (
        request.form["team_id"],
        request.form["user_id"]
    ))
    mysql.connection.commit()
    return redirect("/teams")

# -------------------------
# DELETE TEAM (POST)
# -------------------------
@team_bp.route("/teams/delete/<int:id>", methods=["POST"])
def delete_team(id):
    if session.get("role") not in ("Manager", "Admin"):
        abort(403)

    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM team_members WHERE team_id=%s", (id,))
    cur.execute("DELETE FROM teams WHERE id=%s", (id,))
    mysql.connection.commit()
    return redirect("/teams")

# -------------------------
# TEAM CHAT (GET)
# -------------------------
@team_bp.route("/teams/<int:id>/chat", methods=["GET"])
def team_chat(id):
    if "user_id" not in session:
        return redirect("/login")

    cur = mysql.connection.cursor()
    
    # Verify team exists
    cur.execute("SELECT id, name, description FROM teams WHERE id=%s", (id,))
    team = cur.fetchone()
    if not team:
        abort(404)

    # Fetch messages
    cur.execute("SELECT id, message, created_at FROM team_messages WHERE team_id=%s ORDER BY created_at ASC", (id,))
    messages = cur.fetchall()

    return render_template("team_chat.html", team=team, messages=messages)

# -------------------------
# TRIGGER EOD SYSTEM MESSAGE (POST)
# -------------------------
@team_bp.route("/teams/<int:id>/trigger-eod", methods=["POST"])
def trigger_eod(id):
    if session.get("role") not in ("Manager", "Admin"):
        abort(403)

    cur = mysql.connection.cursor()
    # Get pending tasks for this team with equipment details
    cur.execute("""
        SELECT mr.title, mr.type, mr.priority, e.name as equipment_name, e.department
        FROM maintenance_requests mr
        JOIN equipment e ON mr.equipment_id = e.id
        WHERE mr.team_id=%s AND mr.status IN ('New', 'In Progress')
    """, (id,))
    requests = cur.fetchall()
    
    if not requests:
        message = "✅ End of Day Summary: Great job! There are no pending maintenance requests."
    else:
        message = f"🚨 End of Day Summary: There are {len(requests)} pending maintenance requests:\n\n"
        for i, req in enumerate(requests, 1):
            message += f"{i}. {req['title']} ({req['type']})\n"
            message += f"   • Equipment: {req['equipment_name']}\n"
            message += f"   • Department: {req['department'] or 'N/A'}\n"
            message += f"   • Priority: {req['priority']}\n\n"
        message = message.strip()

    cur.execute("""
        INSERT INTO team_messages (team_id, message) 
        VALUES (%s, %s)
    """, (id, message))
    mysql.connection.commit()

    return redirect(f"/teams/{id}/chat")

# -------------------------
# CLEAR TEAM CHAT (POST)
# -------------------------
@team_bp.route("/teams/<int:id>/clear-chat", methods=["POST"])
def clear_chat(id):
    if session.get("role") not in ("Manager", "Admin"):
        abort(403)

    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM team_messages WHERE team_id=%s", (id,))
    mysql.connection.commit()

    return redirect(f"/teams/{id}/chat")