from flask import session, redirect, abort

def require_login():
    if "user_id" not in session:
        return redirect("/login")

def require_role(*roles):
    if session.get("role") not in roles:
        abort(403)
