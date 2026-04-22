from flask import Blueprint, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import mysql

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s", (request.form["email"],))
        user = cur.fetchone()

        if user and check_password_hash(user["password"], request.form["password"]):
            session.clear()
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            return redirect("/dashboard")

        flash("Invalid credentials")
    return render_template("login.html")

@auth_bp.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO users (name,email,password,role)
            VALUES (%s,%s,%s,%s)
        """, (
            request.form["name"],
            request.form["email"],
            generate_password_hash(request.form["password"]),
            request.form["role"]
        ))
        mysql.connection.commit()
        return redirect("/login")
    return render_template("signup.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect("/login")
