# 🐷 PigTrack — Pig Farm Management System
## (Learning Edition — Components Separated)

---

## 🚀 Quick Start

```bash
pip install flask
python run.py
```
Open → **http://localhost:5000**
Login → username: `demo` / password: `demo123`

---

## 📁 Project Structure & What Each Part Does

```
pigfarm/
│
├── run.py                    ← START HERE — runs the whole app
│
├── 📂 database/              ← DATA LAYER — stores & retrieves data
│   ├── schema.sql            ← defines the database tables (structure)
│   └── db.py                 ← opens/closes DB connection, seeds demo data
│
├── 📂 backend/               ← LOGIC LAYER — handles requests & responses
│   ├── app.py                ← creates Flask app, registers route groups
│   ├── auth_routes.py        ← login, logout, register routes
│   ├── pig_routes.py         ← dashboard + all pig CRUD routes
│   └── report_routes.py      ← monthly reports route
│
└── 📂 frontend/              ← PRESENTATION LAYER — what the user sees
    ├── 📂 templates/         ← HTML pages (Jinja2 templates)
    │   ├── base.html         ← shared layout (sidebar, navbar)
    │   ├── login.html        ← login page
    │   ├── register.html     ← registration page
    │   ├── dashboard.html    ← stats overview with charts
    │   ├── reports.html      ← monthly summary reports
    │   └── 📂 pigs/
    │       ├── list.html     ← pig grid with search/filter
    │       ├── add.html      ← add new pig form
    │       ├── edit.html     ← edit pig form
    │       └── profile.html  ← full pig profile with tabs
    └── 📂 static/            ← files served directly to the browser
        ├── css/style.css     ← all visual styling (colors, layout, fonts)
        └── js/app.js         ← browser-side interactivity (sidebar toggle, etc.)
```

---

## 🧱 The 3 Layers Explained

### 1. 📂 DATABASE — "The Filing Cabinet"

Stores all your data permanently. Even if you restart the app, your data is still there.

**`schema.sql`** — Defines the *shape* of your data:
```
farmers     → who can log in
pigs        → each pig's profile
health_records  → health events per pig
vaccinations    → vaccine schedule per pig
breeding_records → mating, farrowing history
weight_logs     → weight measurements over time
```

**`db.py`** — Python code that:
- Opens a connection to `pigfarm.db` (the actual file on your computer)
- Runs `schema.sql` to create tables on first launch
- Seeds 11 sample pigs for the demo account

---

### 2. 📂 BACKEND — "The Brain"

Handles the logic: reads data from the database, decides what to show, and sends the right HTML page.

**`app.py`** — Creates the Flask app and registers "blueprints" (route groups).

**`auth_routes.py`** — Handles who is logged in:
| URL | Method | What it does |
|-----|--------|-------------|
| `/login` | GET | Shows the login form |
| `/login` | POST | Checks username/password, sets session |
| `/register` | GET | Shows the registration form |
| `/register` | POST | Creates new farmer account |
| `/logout` | GET | Clears session, sends back to login |

**`pig_routes.py`** — Handles everything pig-related:
| URL | Method | What it does |
|-----|--------|-------------|
| `/dashboard` | GET | Shows stats, charts, alerts |
| `/pigs` | GET | Lists all pigs with search |
| `/pigs/add` | GET | Shows add-pig form |
| `/pigs/add` | POST | Saves new pig to database |
| `/pigs/<id>` | GET | Shows pig profile page |
| `/pigs/<id>/edit` | POST | Updates pig info |
| `/pigs/<id>/delete` | POST | Removes pig from database |
| `/pigs/<id>/health/add` | POST | Logs a health event |
| `/pigs/<id>/vaccine/add` | POST | Adds a vaccination |
| `/pigs/<id>/weight/add` | POST | Records a new weight |

**`report_routes.py`** — Handles the reports page with monthly summaries.

---

### 3. 📂 FRONTEND — "The Face"

Everything the user actually sees in their browser.

**`templates/`** — HTML files with special `{{ }}` tags (called Jinja2):
```html
<!-- Regular HTML -->
<h2>My Pigs</h2>

<!-- Jinja2: show data from Python -->
<p>You have {{ total }} pigs.</p>

<!-- Jinja2: loop through a list -->
{% for pig in pigs %}
  <div>{{ pig.name }} — {{ pig.weight_kg }} kg</div>
{% endfor %}

<!-- Jinja2: conditional -->
{% if pig.status == 'Pregnant' %}
  <span>🤰 Expecting!</span>
{% endif %}
```

**`base.html`** — The shared layout that all other pages extend.
Every page inherits the sidebar, topbar, and flash messages from here.

**`static/css/style.css`** — Makes everything look nice:
- Colors (the warm earthy farm theme)
- Fonts
- Card layouts
- Mobile responsiveness (works on phones too)

**`static/js/app.js`** — Small browser-side scripts:
- Opens/closes the sidebar on mobile
- Auto-dismisses flash messages
- Asks for confirmation before deleting

---

## 🔄 How a Page Load Works (Step by Step)

Example: Farmer opens `/pigs`

```
1. BROWSER  →  sends GET /pigs to Flask
2. FLASK    →  matches route in pig_routes.py → calls pigs_list()
3. BACKEND  →  pigs_list() calls get_db() to open database
4. DATABASE →  runs SELECT query, returns list of pigs
5. BACKEND  →  calls render_template('pigs/list.html', pigs=pigs)
6. FRONTEND →  Jinja2 fills in {{ }} slots with pig data
7. BROWSER  ←  receives completed HTML page, displays it
```

---

## 💡 Technologies Used

| Technology | What it is | Used for |
|-----------|-----------|---------|
| **Python** | Programming language | All backend logic |
| **Flask** | Python web framework | Handling HTTP requests |
| **SQLite** | Lightweight database | Storing all data in a file |
| **Jinja2** | Template engine | Dynamic HTML generation |
| **Bootstrap 5** | CSS framework | Mobile-friendly layout grid |
| **Chart.js** | JS charting library | Dashboard charts |
| **Bootstrap Icons** | Icon library | UI icons |
