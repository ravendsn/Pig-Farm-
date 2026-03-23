# ============================================================
#  backend/auth_routes.py — AUTHENTICATION ROUTES
#
#  WHAT THIS FILE DOES:
#    Handles everything related to who is logged in:
#      GET  /login     → show the login page (HTML form)
#      POST /login     → process the form, check password, set session
#      GET  /register  → show registration form
#      POST /register  → save new farmer account to database
#      GET  /logout    → clear session, redirect to login
#      GET  /          → redirect to dashboard or login
#
#  KEY CONCEPTS:
#
#  request.method == 'GET'
#    The browser is just visiting the page (like typing a URL).
#    We return the HTML form.
#
#  request.method == 'POST'
#    The browser is SUBMITTING a form (clicked the "Login" button).
#    We read the form data, validate it, and respond.
#
#  session
#    A session is like a name tag the server gives the browser after login.
#    It stores farmer_id so we know who's logged in on each request.
#    It's stored as a secure cookie in the browser.
#
#  flash()
#    Shows a one-time message on the next page
#    (e.g. "Wrong password" or "Welcome back!")
# ============================================================

import hashlib
from functools import wraps
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash
)
from database.db import get_db

# Create a Blueprint named 'auth'
auth_bp = Blueprint('auth', __name__)


# ── Helper: hash a password ──────────────────────────────────
def hash_password(password: str) -> str:
    """
    Convert a plain-text password into a SHA-256 hash.
    We NEVER store plain passwords — only the hash.
    When the user logs in, we hash what they typed and compare hashes.
    """
    return hashlib.sha256(password.encode()).hexdigest()


# ── Helper: login_required decorator ─────────────────────────
def login_required(f):
    """
    A decorator that protects routes.
    If you add @login_required above a route function,
    Flask will redirect to /login if the user is not logged in.

    USAGE:
        @pig_bp.route('/pigs')
        @login_required
        def pigs_list():
            ...
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'farmer_id' not in session:
            flash('Please log in first.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


# ── Route: / (root) ──────────────────────────────────────────
@auth_bp.route('/')
def index():
    """Redirect the root URL to dashboard or login."""
    if 'farmer_id' in session:
        return redirect(url_for('pigs.dashboard'))
    return redirect(url_for('auth.login'))


# ── Route: /login ─────────────────────────────────────────────
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Read the username and password from the submitted form
        username = request.form['username']
        password = request.form['password']

        # Look up the farmer in the database
        db = get_db()
        farmer = db.execute(
            'SELECT * FROM farmers WHERE username=? AND password=?',
            (username, hash_password(password))
        ).fetchone()

        if farmer:
            # Save farmer info in the session (this is how login "persists")
            session['farmer_id']   = farmer['id']
            session['farmer_name'] = farmer['full_name']
            session['farm_name']   = farmer['farm_name']
            flash(f"Welcome back, {farmer['full_name']}! 👋", 'success')
            return redirect(url_for('pigs.dashboard'))
        else:
            flash('Invalid username or password. Please try again.', 'danger')

    # GET request: just show the login form
    return render_template('login.html')


# ── Route: /register ──────────────────────────────────────────
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username  = request.form['username']
        password  = request.form['password']
        full_name = request.form['full_name']
        farm_name = request.form['farm_name']

        db = get_db()

        # Check if username is already taken
        existing = db.execute(
            'SELECT id FROM farmers WHERE username=?', (username,)
        ).fetchone()

        if existing:
            flash('That username is already taken. Try another.', 'danger')
        else:
            # Insert new farmer into the database
            db.execute(
                'INSERT INTO farmers (username, password, full_name, farm_name) VALUES (?,?,?,?)',
                (username, hash_password(password), full_name, farm_name)
            )
            db.commit()
            flash('Account created! You can now log in.', 'success')
            return redirect(url_for('auth.login'))

    return render_template('register.html')


# ── Route: /logout ────────────────────────────────────────────
@auth_bp.route('/logout')
def logout():
    """Clear the session (removes the login "name tag")."""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))
