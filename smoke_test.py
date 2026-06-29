"""Smoke test — proves the watcher, database, AI summary and PDF all work.

Run:  python smoke_test.py
(Email is tested separately once the Gmail App Password is in .env.)
"""

import sqlite3
from datetime import datetime, timedelta

from deskcat import config, database, pdf_report
from deskcat.logger import active_window, idle_seconds

# 1. Watcher works?
print("1) active window now :", active_window())
print("   idle seconds      :", round(idle_seconds(), 1))

# 2. Seed 2 hours of fake activity
now = datetime.now()
fake = []
for i in range(240):
    t = (now - timedelta(minutes=120) + timedelta(seconds=30 * i)).isoformat(timespec="seconds")
    if i < 90:
        fake.append((t, "Code", "main.py - desk-cat - Visual Studio Code"))
    elif i < 140:
        fake.append((t, "chrome", "How to send email with Python smtplib - Google Chrome"))
    elif i < 200:
        fake.append((t, "Code", "pdf_report.py - desk-cat - Visual Studio Code"))
    else:
        fake.append((t, "chrome", "NVIDIA NIM API docs - Google Chrome"))

for app, text in [
    ("Code", "make an app for calculator with history feature"),
    ("chrome", "research best free email api for python"),
    ("Notepad", "todo: add ollama privacy mode, record demo video for portfolio"),
]:
    database.add_note(app, text)

db = sqlite3.connect(config.DB_PATH)
db.execute("CREATE TABLE IF NOT EXISTS samples (ts TEXT NOT NULL, app TEXT NOT NULL, title TEXT NOT NULL)")
db.executemany("INSERT INTO samples VALUES (?,?,?)", fake)
db.commit()
db.close()
print("2) seeded stats      :", database.get_stats(None))

# 3. Full pipeline: AI summary -> PDF
path = pdf_report.build_report(since=None, range_label="Test Report", hours_hint=2)
print("3) PDF created       :", path)

# 4. Auto-cleanup works?
deleted = database.clear_all()
print("4) cleanup deleted   :", deleted, "rows")
print("\nALL GOOD - open the PDF to see your report design.")
