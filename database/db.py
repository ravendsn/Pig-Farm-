# ============================================================
#  database/db.py — DATABASE CONNECTION LAYER
#
#  WHAT THIS FILE DOES:
#    - Connects Python to the SQLite database file (pigfarm.db)
#    - Creates the tables from schema.sql the first time
#    - Seeds demo data so you can log in and test right away
#
#  ANALOGY:
#    If the database is a filing cabinet,
#    this file is the key that opens the cabinet drawer.
# ============================================================

import sqlite3
import hashlib
import os
from flask import g

# Path to the SQLite database file (created automatically)
DATABASE = os.path.join(os.path.dirname(__file__), '..', 'pigfarm.db')

# Path to the SQL schema file
SCHEMA   = os.path.join(os.path.dirname(__file__), 'schema.sql')


def get_db():
    """
    Get (or open) a database connection for the current request.

    Flask stores one connection per request in 'g' (a request-local object).
    This means we don't open a new connection for every query — just one per page load.
    """
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        # row_factory = sqlite3.Row lets us access columns by name:
        #   row['breed']  instead of  row[3]
    return g.db


def close_db(e=None):
    """Close the database connection at the end of the request."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    """
    Create all tables (from schema.sql) and insert demo data.
    Called once when the app starts.
    """
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row

    # Read and run the schema SQL file
    with open(SCHEMA, 'r') as f:
        db.executescript(f.read())

    _seed_demo_data(db)
    db.close()


def _seed_demo_data(db):
    """Insert a demo farmer + sample pigs if the database is empty."""
    existing = db.execute("SELECT id FROM farmers WHERE username='demo'").fetchone()
    if existing:
        return  # already seeded, skip

    import random
    from datetime import date, timedelta

    # Create demo farmer (password = "demo123")
    pw = hashlib.sha256('demo123'.encode()).hexdigest()
    db.execute(
        "INSERT INTO farmers (username, password, full_name, farm_name) VALUES (?,?,?,?)",
        ('demo', pw, 'Juan dela Cruz', 'Dela Cruz Pig Farm')
    )
    farmer_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]

    breeds   = ['Landrace', 'Large White', 'Duroc', 'Berkshire', 'Hampshire']
    statuses = ['Active', 'Active', 'Active', 'Pregnant', 'Sold']

    for i in range(1, 12):
        dob    = date.today() - timedelta(days=random.randint(90, 500))
        weight = round(random.uniform(15, 120), 1)
        breed  = random.choice(breeds)
        gender = random.choice(['Male', 'Female'])
        status = random.choice(statuses)
        tag    = f'PIG-{100 + i}'
        name   = f'Pig {chr(64 + i)}'

        db.execute(
            'INSERT INTO pigs (farmer_id, tag_id, name, breed, gender, dob, weight_kg, status) VALUES (?,?,?,?,?,?,?,?)',
            (farmer_id, tag, name, breed, gender, dob.isoformat(), weight, status)
        )
        pig_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]

        # Seed weight logs (last 4 months)
        for j in range(4):
            log_date   = date.today() - timedelta(days=j * 30)
            log_weight = round(max(weight - j * random.uniform(3, 8), 5), 1)
            db.execute(
                "INSERT INTO weight_logs (pig_id, weight_kg, recorded_at) VALUES (?,?,?)",
                (pig_id, log_weight, log_date.isoformat())
            )

        # Seed one health record
        db.execute(
            "INSERT INTO health_records (pig_id, event_type, event_date, description) VALUES (?,?,?,?)",
            (pig_id,
             random.choice(['Checkup', 'Illness', 'Injury']),
             (date.today() - timedelta(days=random.randint(1, 60))).isoformat(),
             'Routine inspection')
        )

        # Seed one vaccination
        db.execute(
            "INSERT INTO vaccinations (pig_id, vaccine_name, due_date, status) VALUES (?,?,?,?)",
            (pig_id,
             random.choice(['FMD Vaccine', 'CSF Vaccine', 'PRRS Vaccine']),
             (date.today() + timedelta(days=random.randint(-10, 30))).isoformat(),
             random.choice(['Pending', 'Done']))
        )

    db.commit()
