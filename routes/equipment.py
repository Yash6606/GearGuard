from flask import Blueprint, render_template, request, redirect, session, abort
from extensions import mysql

equipment_bp = Blueprint("equipment", __name__)

@equipment_bp.route("/equipment", methods=["GET","POST"])
def equipment():
    if "user_id" not in session:
        return redirect("/login")

    cur = mysql.connection.cursor()

    if request.method == "POST":
        if session["role"] not in ("Manager","Admin"):
            abort(403)

        cur.execute("""
            INSERT INTO equipment (name,serial_no,department,location,team_id)
            VALUES (%s,%s,%s,%s,%s)
        """, (
            request.form["name"],
            request.form["serial_no"],
            request.form["department"],
            request.form["location"],
            request.form["team_id"]
        ))
        mysql.connection.commit()
        return redirect("/equipment")

    cur.execute("""
        SELECT e.*, t.name team
        FROM equipment e
        LEFT JOIN teams t ON e.team_id=t.id
    """)
    equipment = cur.fetchall()

    cur.execute("SELECT id,name FROM teams")
    teams = cur.fetchall()

    return render_template("equipment.html", equipment=equipment, teams=teams)


@equipment_bp.route("/equipment/delete/<int:id>", methods=["POST"])
def delete_equipment(id):
    if session["role"] not in ("Manager","Admin"):
        abort(403)

    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM maintenance_requests WHERE equipment_id=%s", (id,))
    cur.execute("DELETE FROM equipment WHERE id=%s", (id,))
    mysql.connection.commit()
    return redirect("/equipment")


@equipment_bp.route("/equipment/<int:id>/maintenance")
def equipment_maintenance(id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM maintenance_requests WHERE equipment_id=%s", (id,))
    requests = cur.fetchall()

    cur.execute("SELECT name FROM equipment WHERE id=%s", (id,))
    equipment = cur.fetchone()

    return render_template("equipment_maintenance.html", equipment=equipment, requests=requests)
