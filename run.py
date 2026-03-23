# ============================================================
#  run.py — ENTRY POINT
#  This is the ONLY file you run to start the whole app.
#
#  HOW TO START:
#    python run.py
#
#  Then open your browser at:  http://localhost:5000
# ============================================================

from backend.app import create_app
from database.db import init_db

# 1. Create the Flask application
app = create_app()

if __name__ == '__main__':
    # 2. Set up the database (creates tables + demo data if not yet done)
    with app.app_context():
        init_db()

    # 3. Start the web server
    print("\n🐷 PigTrack is running!")
    print("   Open your browser and go to:  http://localhost:5000")
    print("   Demo login  →  username: demo | password: demo123")
    print("   Press CTRL+C to stop.\n")

    app.run(debug=True, port=5000)
    # TIP: To access from your phone on the same Wi-Fi, change to:
    # app.run(debug=True, host='0.0.0.0', port=5000)
