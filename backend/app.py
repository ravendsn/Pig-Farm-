# ============================================================
#  backend/app.py — APP FACTORY
#
#  WHAT THIS FILE DOES:
#    - Creates and configures the Flask application
#    - Registers all the route "blueprints" (grouped URL handlers)
#    - Tells Flask where to find the frontend templates & static files
#
#  WHAT IS FLASK?
#    Flask is a Python web framework. It listens for browser requests
#    (like "GET /dashboard") and returns the right HTML page.
#
#  WHAT IS A BLUEPRINT?
#    A Blueprint is just a way to group related routes together.
#    Instead of one giant file, we split routes into:
#      - auth_routes.py   → /login, /logout, /register
#      - pig_routes.py    → /pigs, /pigs/add, /pigs/<id>, etc.
#      - report_routes.py → /reports
# ============================================================

import os
from flask import Flask
from database.db import close_db

def create_app():
    """
    App Factory Function — creates and returns the configured Flask app.
    Using a factory function (instead of a global `app`) makes the code
    easier to test and organize.
    """

    app = Flask(
        __name__,
        # Tell Flask where the frontend HTML templates live
        template_folder=os.path.join('..', 'frontend', 'templates'),
        # Tell Flask where CSS, JS, and images live
        static_folder=os.path.join('..', 'frontend', 'static'),
    )

    # Secret key: Flask uses this to sign session cookies (login state).
    # In a real production app, use a long random string kept in an env variable.
    app.secret_key = 'pigtrack_secret_key_change_in_production'

    # Tell Flask to close the DB connection after every request
    app.teardown_appcontext(close_db)

    # ── Register Blueprints (route groups) ──────────────────────
    from backend.auth_routes   import auth_bp
    from backend.pig_routes    import pig_bp
    from backend.report_routes import report_bp

    app.register_blueprint(auth_bp)    # handles /login, /logout, /register
    app.register_blueprint(pig_bp)     # handles /pigs, /pigs/add, /pigs/<id> ...
    app.register_blueprint(report_bp)  # handles /reports

    return app
