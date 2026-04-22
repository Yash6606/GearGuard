from flask import Blueprint, render_template, request, redirect, session, abort, jsonify
from extensions import mysql
from datetime import datetime

request_bp = Blueprint("request", __name__)

# ===============================
# KANBAN (VIEW + CREATE REQUEST)
# ===============================
@request_bp.route("/kanban", methods=["GET", "POST"])
def kanban():
    if "user_id" not in session:
        return redirect("/login")

    cur = mysql.connection.cursor()

    # ---------------------------
    # CREATE NEW REQUEST
    # ---------------------------
    if request.method == "POST":
        if session["role"] not in ("Employee", "Technician", "Manager", "Admin"):
            abort(403)

        scheduled_date = request.form.get("scheduled_date")

        # Preventive must have date
        if request.form["type"] == "Preventive" and not scheduled_date:
            scheduled_date = datetime.today().strftime("%Y-%m-%d")

        cur.execute("""
            INSERT INTO maintenance_requests
            (title, type, priority, equipment_id, team_id, technician_id, scheduled_date)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (
            request.form["title"],
            request.form["type"],
            request.form["priority"],
            request.form["equipment_id"],
            request.form["team_id"],
            request.form.get("technician_id") or None,
            scheduled_date
        ))
        mysql.connection.commit()
        return redirect("/kanban")

    # ---------------------------
    # FETCH REQUESTS
    # ---------------------------
    cur.execute("""
        SELECT mr.*, 
               e.name AS equipment,
               u.name AS technician
        FROM maintenance_requests mr
        JOIN equipment e ON mr.equipment_id = e.id
        LEFT JOIN users u ON mr.technician_id = u.id
        ORDER BY mr.created_at DESC
    """)
    requests = cur.fetchall()

    # ---------------------------
    # DATA FOR MODALS
    # ---------------------------
    cur.execute("SELECT id, name FROM equipment WHERE is_scrap = 0")
    equipment = cur.fetchall()

    cur.execute("SELECT id, name FROM teams")
    teams = cur.fetchall()

    cur.execute("SELECT id, name FROM users WHERE role='Technician'")
    users = cur.fetchall()

    return render_template(
        "kanban.html",
        requests=requests,
        equipment=equipment,
        teams=teams,
        users=users,
        selected_date=request.args.get("date")
    )

# ===============================
# START REQUEST
# ===============================
@request_bp.route("/request/start/<int:id>", methods=["POST"])
def start_request(id):
    if session["role"] not in ("Technician", "Manager", "Admin"):
        abort(403)

    cur = mysql.connection.cursor()
    cur.execute("""
        UPDATE maintenance_requests
        SET status='In Progress'
        WHERE id=%s
    """, (id,))
    mysql.connection.commit()
    return redirect("/kanban")

# ===============================
# COMPLETE REQUEST
# ===============================
@request_bp.route("/request/complete/<int:id>", methods=["POST"])
def complete_request(id):
    if session["role"] not in ("Technician", "Manager", "Admin"):
        abort(403)

    cur = mysql.connection.cursor()
    cur.execute("""
        UPDATE maintenance_requests
        SET status='Repaired',
            completed_at=NOW()
        WHERE id=%s
    """, (id,))
    mysql.connection.commit()
    return redirect("/kanban")

# ===============================
# SCRAP REQUEST 
# ===============================
@request_bp.route("/request/scrap/<int:id>", methods=["POST"])
def scrap_request(id):
    if session["role"] not in ("Technician", "Manager", "Admin"):
        abort(403)

    cur = mysql.connection.cursor()

    # Mark request as Scrap
    cur.execute("""
        UPDATE maintenance_requests
        SET status='Scrap'
        WHERE id=%s
    """, (id,))

    # Mark equipment as scrapped
    cur.execute("""
        UPDATE equipment
        SET is_scrap = 1
        WHERE id = (
            SELECT equipment_id
            FROM maintenance_requests
            WHERE id=%s
        )
    """, (id,))

    mysql.connection.commit()
    return redirect("/kanban")

# ===============================
# DELETE REQUEST (REPAIRED / SCRAP)
# ===============================
@request_bp.route("/request/delete/<int:id>", methods=["POST"])
def delete_request(id):
    if session["role"] not in ("Manager", "Admin"):
        abort(403)

    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM maintenance_requests WHERE id=%s", (id,))
    mysql.connection.commit()
    return redirect("/kanban")

# ===============================
# CALENDAR VIEW (GET)
# ===============================
@request_bp.route("/calendar", methods=["GET"])
def calendar_view():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("calendar.html")

# ===============================
# CALENDAR API (GET)
# ===============================
@request_bp.route("/api/calendar_events", methods=["GET"])
def calendar_events():
    if "user_id" not in session:
        return jsonify([])

    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT id, title, type, status, scheduled_date, completed_at
        FROM maintenance_requests
        WHERE status != 'Scrap'
    """)
    requests_data = cur.fetchall()

    events = []
    for req in requests_data:
        if req['status'] == 'Repaired':
            # Completed requests appear on the day they were completed
            if req['completed_at']:
                events.append({
                    "id": req['id'],
                    "title": f"✅ {req['title']}",
                    "start": req['completed_at'].strftime('%Y-%m-%d') if hasattr(req['completed_at'], 'strftime') else str(req['completed_at']).split(' ')[0],
                    "color": "#198754", # Bootstrap success green
                    "url": f"/kanban?date={req['completed_at'].strftime('%Y-%m-%d') if hasattr(req['completed_at'], 'strftime') else str(req['completed_at']).split(' ')[0]}"
                })
        else:
            # Pending requests appear on their scheduled_date
            if req['scheduled_date']:
                color = "#dc3545" if req['type'] == 'Preventive' else "#ffc107" # Red / Yellow
                textColor = "#ffffff" if req['type'] == 'Preventive' else "#000000"
                events.append({
                    "id": req['id'],
                    "title": f"🕒 {req['title']}",
                    "start": req['scheduled_date'].strftime('%Y-%m-%d') if hasattr(req['scheduled_date'], 'strftime') else str(req['scheduled_date']),
                    "color": color,
                    "textColor": textColor,
                    "url": f"/kanban?date={req['scheduled_date'].strftime('%Y-%m-%d') if hasattr(req['scheduled_date'], 'strftime') else str(req['scheduled_date'])}"
                })

    return jsonify(events)
