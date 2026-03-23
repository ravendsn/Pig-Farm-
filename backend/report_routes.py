# ============================================================
#  backend/report_routes.py — REPORT ROUTES
#
#  WHAT THIS FILE DOES:
#    Handles the /reports page.
#
#    The reports page shows monthly summaries:
#      - Weight growth per pig
#      - Health events count by type
#      - Breeding events summary
#      - List of sold pigs
#
#  HOW THE MONTH FILTER WORKS:
#    The URL looks like: /reports?month=2024-03
#    request.args.get('month') reads the value from the URL.
#    SQLite's strftime('%Y-%m', date_column) formats dates as "YYYY-MM"
#    so we can compare them to the selected month.
# ============================================================

from datetime import date
from flask import Blueprint, render_template, request, session
from database.db import get_db
from backend.auth_routes import login_required

report_bp = Blueprint('reports', __name__)


@report_bp.route('/reports')
@login_required
def reports():
    db    = get_db()
    fid   = session['farmer_id']

    # Default to the current month if none is selected
    month = request.args.get('month', date.today().strftime('%Y-%m'))

    # ── Weight summary for each pig this month ────────────────
    # MIN = lightest recorded, MAX = heaviest, AVG = average, GAIN = max - min
    weight_summary = db.execute(
        '''SELECT p.tag_id, p.name, p.breed, p.id,
                  MIN(wl.weight_kg) as min_w,
                  MAX(wl.weight_kg) as max_w,
                  AVG(wl.weight_kg) as avg_w,
                  COUNT(wl.id)      as logs
           FROM weight_logs wl
           JOIN pigs p ON wl.pig_id = p.id
           WHERE p.farmer_id=?
             AND strftime('%Y-%m', wl.recorded_at) = ?
           GROUP BY p.id
           ORDER BY avg_w DESC''',
        (fid, month)
    ).fetchall()

    # ── Health events grouped by type ────────────────────────
    health_summary = db.execute(
        '''SELECT h.event_type, COUNT(*) as cnt
           FROM health_records h
           JOIN pigs p ON h.pig_id = p.id
           WHERE p.farmer_id=?
             AND strftime('%Y-%m', h.event_date) = ?
           GROUP BY h.event_type''',
        (fid, month)
    ).fetchall()

    # ── Sold pigs (all time) ──────────────────────────────────
    sold = db.execute(
        "SELECT * FROM pigs WHERE farmer_id=? AND status='Sold'",
        (fid,)
    ).fetchall()

    # ── Breeding events grouped by type this month ────────────
    breeding_summary = db.execute(
        '''SELECT br.event_type, COUNT(*) as cnt, SUM(br.litter_size) as total_litter
           FROM breeding_records br
           JOIN pigs p ON br.pig_id = p.id
           WHERE p.farmer_id=?
             AND strftime('%Y-%m', br.event_date) = ?
           GROUP BY br.event_type''',
        (fid, month)
    ).fetchall()

    # ── All available months (for the dropdown selector) ─────
    months = db.execute(
        '''SELECT DISTINCT strftime('%Y-%m', wl.recorded_at) as m
           FROM weight_logs wl
           JOIN pigs p ON wl.pig_id = p.id
           WHERE p.farmer_id=?
           ORDER BY m DESC''',
        (fid,)
    ).fetchall()

    return render_template('reports.html',
        weight_summary   = weight_summary,
        health_summary   = health_summary,
        sold             = sold,
        breeding_summary = breeding_summary,
        month            = month,
        months           = months
    )
