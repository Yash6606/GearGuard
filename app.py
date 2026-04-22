from flask import Flask, redirect, session
from extensions import mysql

def create_app():
    app = Flask(__name__)
    app.config.from_pyfile("config.py")
    app.secret_key = "gearguard_secret_key_123"

    mysql.init_app(app)

    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.equipment import equipment_bp
    from routes.requests import request_bp
    from routes.teams import team_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(equipment_bp)
    app.register_blueprint(request_bp)
    app.register_blueprint(team_bp)

    @app.route("/")
    def home():
        return redirect("/login") if "user_id" not in session else redirect("/dashboard")

    return app
#run server
create_app().run(debug=True)
