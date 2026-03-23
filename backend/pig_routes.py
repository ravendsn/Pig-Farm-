# ============================================================
#  backend/pig_routes.py — PIG & DASHBOARD ROUTES
#
#  WHAT THIS FILE DOES:
#    Handles all pages related to pigs and the dashboard:
#
#    GET  /dashboard              → main stats overview
#    GET  /pigs                   → list all pigs (with search/filter)
#    GET  /pigs/add               → show add-pig form
#    POST /pigs/add               → save new pig to DB
#    GET  /pigs/<id>              → show pig profile (details + tabs)
#    GET  /pigs/<id>/edit         → show edit form
#    POST /pigs/<id>/edit         → save updated pig data
#    POST /pigs/<id>/delete       → delete pig from DB
#    POST /pigs/<id>/health/add   → add health record
#    POST /health/delete/<id>     → delete health record
#    POST /pigs/<id>/vaccine/add  → add vaccination
#    POST /vaccine/done/<id>      → mark vaccine as done
#    POST /pigs/<id>/breeding/add → add breeding event
#    POST /pigs/<id>/weight/add   → log a new weight measurement
#
#  KEY CONCEPT — URL parameters:
#    /pigs/<int:pig_id>  means the URL contains a number.
#    Flask extracts it and passes it as the pig_id argument.
#    Example: visiting /pigs/5 → pig_id = 5
# ============================================================

from datetime import datetime, date
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash
)
from database.db import get_db
from backend.auth_routes import login_required

pig_bp = Blueprint('pigs', __name__)


# ── Dashboard ─────────────────────────────────────────────────
@pig_bp.route('/dashboard')
@login_required
def dashboard():
    db  = get_db()
    fid = session['farmer_id']

    # COUNT queries — how many pigs of each type?
    total = db.execute('SELECT COUNT(*) FROM pigs WHERE farmer_id=?', (fid,)).fetchone()[0]
    boars = db.execute("SELECT COUNT(*) FROM pigs WHERE farmer_id=? AND gender='Male'",   (fid,)).fetchone()[0]
    sows  = db.execute("SELECT COUNT(*) FROM pigs WHERE farmer_id=? AND gender='Female'", (fid,)).fetchone()[0]
    avg_w = db.execute('SELECT AVG(weight_kg) FROM pigs WHERE farmer_id=?', (fid,)).fetchone()[0]

    # Upcoming vaccinations in the next 30 days (status = Pending)
    today    = date.today().isoformat()
    upcoming = db.execute(
        '''SELECT p.tag_id, p.name, v.vaccine_name, v.due_date
           FROM vaccinations v
           JOIN pigs p ON v.pig_id = p.id
           WHERE p.farmer_id=? AND v.due_date >= ? AND v.status="Pending"
           ORDER BY v.due_date
           LIMIT 5''',
        (fid, today)
    ).fetchall()

    # 5 most recent health events across all pigs
    recent_health = db.execute(
        '''SELECT p.tag_id, p.name, h.event_type, h.event_date
           FROM health_records h
           JOIN pigs p ON h.pig_id = p.id
           WHERE p.farmer_id=?
           ORDER BY h.event_date DESC
           LIMIT 5''',
        (fid,)
    ).fetchall()

    # How many pigs per breed? (for the pie chart)
    breeds = db.execute(
        'SELECT breed, COUNT(*) as cnt FROM pigs WHERE farmer_id=? GROUP BY breed',
        (fid,)
    ).fetchall()

    # Average weight per month for the last 6 months (for the line chart)
    monthly = db.execute(
        '''SELECT strftime('%Y-%m', wl.recorded_at) as month, AVG(wl.weight_kg) as avg_w
           FROM weight_logs wl
           JOIN pigs p ON wl.pig_id = p.id
           WHERE p.farmer_id=?
           GROUP BY month
           ORDER BY month DESC
           LIMIT 6''',
        (fid,)
    ).fetchall()

    # Pass all data to the template (frontend/templates/dashboard.html)
    return render_template('dashboard.html',
        total=total, boars=boars, sows=sows,
        avg_w=round(avg_w, 1) if avg_w else 0,
        upcoming=upcoming, recent_health=recent_health,
        breeds=breeds, monthly=monthly
    )


# ── Pig List ──────────────────────────────────────────────────
@pig_bp.route('/pigs')
@login_required
def pigs_list():
    db  = get_db()
    fid = session['farmer_id']

    # Read search/filter values from the URL query string
    # e.g.  /pigs?q=babe&breed=Duroc&status=Active
    q             = request.args.get('q', '')
    breed_filter  = request.args.get('breed', '')
    status_filter = request.args.get('status', '')

    # Build query dynamically based on active filters
    query  = 'SELECT * FROM pigs WHERE farmer_id=?'
    params = [fid]

    if q:
        query  += ' AND (name LIKE ? OR tag_id LIKE ? OR breed LIKE ?)'
        params += [f'%{q}%', f'%{q}%', f'%{q}%']
    if breed_filter:
        query  += ' AND breed=?'
        params.append(breed_filter)
    if status_filter:
        query  += ' AND status=?'
        params.append(status_filter)

    query += ' ORDER BY name'
    pigs   = db.execute(query, params).fetchall()

    # Get distinct breeds for the filter dropdown
    breeds = db.execute(
        'SELECT DISTINCT breed FROM pigs WHERE farmer_id=?', (fid,)
    ).fetchall()

    return render_template('pigs/list.html',
        pigs=pigs, breeds=breeds,
        q=q, breed_filter=breed_filter, status_filter=status_filter
    )


# ── Add Pig ───────────────────────────────────────────────────
@pig_bp.route('/pigs/add', methods=['GET', 'POST'])
@login_required
def pig_add():
    if request.method == 'POST':
        db     = get_db()
        fid    = session['farmer_id']
        weight = float(request.form['weight_kg'] or 0)

        # INSERT a new row into the pigs table
        db.execute(
            '''INSERT INTO pigs
               (farmer_id, tag_id, name, breed, gender, dob, weight_kg, status, notes)
               VALUES (?,?,?,?,?,?,?,?,?)''',
            (fid,
             request.form['tag_id'],
             request.form['name'],
             request.form['breed'],
             request.form['gender'],
             request.form['dob'],
             weight,
             request.form['status'],
             request.form.get('notes', ''))
        )
        pig_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]

        # Also log the starting weight in weight_logs
        db.execute(
            'INSERT INTO weight_logs (pig_id, weight_kg) VALUES (?,?)',
            (pig_id, weight)
        )
        db.commit()
        flash('Pig added successfully! 🐷', 'success')
        return redirect(url_for('pigs.pig_profile', pig_id=pig_id))

    return render_template('pigs/add.html')


# ── Pig Profile ───────────────────────────────────────────────
@pig_bp.route('/pigs/<int:pig_id>')
@login_required
def pig_profile(pig_id):
    db  = get_db()
    fid = session['farmer_id']

    # Fetch the pig — only if it belongs to this farmer
    pig = db.execute(
        'SELECT * FROM pigs WHERE id=? AND farmer_id=?', (pig_id, fid)
    ).fetchone()

    if not pig:
        flash('Pig not found.', 'danger')
        return redirect(url_for('pigs.pigs_list'))

    # Fetch related records from other tables (all linked by pig_id)
    health   = db.execute('SELECT * FROM health_records  WHERE pig_id=? ORDER BY event_date DESC', (pig_id,)).fetchall()
    vaccines = db.execute('SELECT * FROM vaccinations     WHERE pig_id=? ORDER BY due_date',       (pig_id,)).fetchall()
    breeding = db.execute('SELECT * FROM breeding_records WHERE pig_id=? ORDER BY event_date DESC',(pig_id,)).fetchall()
    weights  = db.execute('SELECT * FROM weight_logs      WHERE pig_id=? ORDER BY recorded_at DESC LIMIT 12', (pig_id,)).fetchall()

    # Calculate pig's age from date of birth
    dob      = datetime.strptime(pig['dob'], '%Y-%m-%d').date()
    delta    = date.today() - dob
    age_days = delta.days
    age_str  = f"{age_days // 30}m {age_days % 30}d" if age_days >= 30 else f"{age_days}d"

    return render_template('pigs/profile.html',
        pig=pig, health=health, vaccines=vaccines,
        breeding=breeding, weights=weights, age_str=age_str
    )


# ── Edit Pig ──────────────────────────────────────────────────
@pig_bp.route('/pigs/<int:pig_id>/edit', methods=['GET', 'POST'])
@login_required
def pig_edit(pig_id):
    db  = get_db()
    fid = session['farmer_id']
    pig = db.execute('SELECT * FROM pigs WHERE id=? AND farmer_id=?', (pig_id, fid)).fetchone()

    if not pig:
        flash('Pig not found.', 'danger')
        return redirect(url_for('pigs.pigs_list'))

    if request.method == 'POST':
        new_weight = float(request.form['weight_kg'] or 0)

        # UPDATE the existing row in the pigs table
        db.execute(
            '''UPDATE pigs
               SET tag_id=?, name=?, breed=?, gender=?, dob=?,
                   weight_kg=?, status=?, notes=?
               WHERE id=?''',
            (request.form['tag_id'], request.form['name'],
             request.form['breed'],  request.form['gender'],
             request.form['dob'],    new_weight,
             request.form['status'], request.form.get('notes', ''),
             pig_id)
        )

        # If weight changed, log it for tracking history
        if new_weight != pig['weight_kg']:
            db.execute(
                'INSERT INTO weight_logs (pig_id, weight_kg) VALUES (?,?)',
                (pig_id, new_weight)
            )

        db.commit()
        flash('Pig profile updated!', 'success')
        return redirect(url_for('pigs.pig_profile', pig_id=pig_id))

    return render_template('pigs/edit.html', pig=pig)


# ── Delete Pig ────────────────────────────────────────────────
@pig_bp.route('/pigs/<int:pig_id>/delete', methods=['POST'])
@login_required
def pig_delete(pig_id):
    db  = get_db()
    fid = session['farmer_id']
    pig = db.execute('SELECT * FROM pigs WHERE id=? AND farmer_id=?', (pig_id, fid)).fetchone()

    if pig:
        # DELETE the pig row — CASCADE in schema.sql will also delete
        # all its health records, vaccines, breeding records, and weight logs
        db.execute('DELETE FROM pigs WHERE id=?', (pig_id,))
        db.commit()
        flash(f"Pig #{pig['tag_id']} has been removed.", 'info')

    return redirect(url_for('pigs.pigs_list'))


# ── Add Health Record ─────────────────────────────────────────
@pig_bp.route('/pigs/<int:pig_id>/health/add', methods=['POST'])
@login_required
def health_add(pig_id):
    db = get_db()
    db.execute(
        '''INSERT INTO health_records
           (pig_id, event_type, event_date, description, treatment, vet_name, notes)
           VALUES (?,?,?,?,?,?,?)''',
        (pig_id,
         request.form['event_type'],
         request.form['event_date'],
         request.form['description'],
         request.form.get('treatment', ''),
         request.form.get('vet_name', ''),
         request.form.get('notes', ''))
    )
    db.commit()
    flash('Health record added!', 'success')
    return redirect(url_for('pigs.pig_profile', pig_id=pig_id))


# ── Delete Health Record ──────────────────────────────────────
@pig_bp.route('/health/delete/<int:record_id>', methods=['POST'])
@login_required
def health_delete(record_id):
    db  = get_db()
    rec = db.execute('SELECT pig_id FROM health_records WHERE id=?', (record_id,)).fetchone()
    if rec:
        db.execute('DELETE FROM health_records WHERE id=?', (record_id,))
        db.commit()
        flash('Record deleted.', 'info')
        return redirect(url_for('pigs.pig_profile', pig_id=rec['pig_id']))
    return redirect(url_for('pigs.pigs_list'))


# ── Add Vaccination ───────────────────────────────────────────
@pig_bp.route('/pigs/<int:pig_id>/vaccine/add', methods=['POST'])
@login_required
def vaccine_add(pig_id):
    db = get_db()
    db.execute(
        'INSERT INTO vaccinations (pig_id, vaccine_name, due_date, administered_date, status, notes) VALUES (?,?,?,?,?,?)',
        (pig_id,
         request.form['vaccine_name'],
         request.form['due_date'],
         request.form.get('administered_date') or None,
         request.form['status'],
         request.form.get('notes', ''))
    )
    db.commit()
    flash('Vaccination record added!', 'success')
    return redirect(url_for('pigs.pig_profile', pig_id=pig_id))


# ── Mark Vaccination Done ─────────────────────────────────────
@pig_bp.route('/vaccine/done/<int:vac_id>', methods=['POST'])
@login_required
def vaccine_done(vac_id):
    db  = get_db()
    rec = db.execute('SELECT pig_id FROM vaccinations WHERE id=?', (vac_id,)).fetchone()
    if rec:
        db.execute(
            "UPDATE vaccinations SET status='Done', administered_date=? WHERE id=?",
            (date.today().isoformat(), vac_id)
        )
        db.commit()
        flash('Vaccination marked as done! ✅', 'success')
        return redirect(url_for('pigs.pig_profile', pig_id=rec['pig_id']))
    return redirect(url_for('pigs.dashboard'))


# ── Add Breeding Record ───────────────────────────────────────
@pig_bp.route('/pigs/<int:pig_id>/breeding/add', methods=['POST'])
@login_required
def breeding_add(pig_id):
    db = get_db()
    db.execute(
        'INSERT INTO breeding_records (pig_id, event_date, event_type, partner_tag, litter_size, notes) VALUES (?,?,?,?,?,?)',
        (pig_id,
         request.form['event_date'],
         request.form['event_type'],
         request.form.get('partner_tag', ''),
         int(request.form.get('litter_size') or 0),
         request.form.get('notes', ''))
    )
    db.commit()
    flash('Breeding record added!', 'success')
    return redirect(url_for('pigs.pig_profile', pig_id=pig_id))


# ── Log Weight ────────────────────────────────────────────────
@pig_bp.route('/pigs/<int:pig_id>/weight/add', methods=['POST'])
@login_required
def weight_add(pig_id):
    db     = get_db()
    weight = float(request.form['weight_kg'])

    # Add a row to weight_logs
    db.execute('INSERT INTO weight_logs (pig_id, weight_kg) VALUES (?,?)', (pig_id, weight))
    # Also update the "current weight" on the pig itself
    db.execute('UPDATE pigs SET weight_kg=? WHERE id=?', (weight, pig_id))
    db.commit()
    flash('Weight logged! ⚖️', 'success')
    return redirect(url_for('pigs.pig_profile', pig_id=pig_id))
