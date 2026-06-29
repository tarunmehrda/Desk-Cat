"""One-time test of the full delivery: PDF -> Gmail -> auto-cleanup."""

import sqlite3
from datetime import datetime, timedelta

from deskcat import actions, config

# seed 1 hour of sample activity so the report has content
now = datetime.now()
fake = []
for i in range(120):
    t = (now - timedelta(minutes=60) + timedelta(seconds=30 * i)).isoformat(timespec="seconds")
    if i < 70:
        fake.append((t, "Code", "desk-cat project - Visual Studio Code"))
    else:
        fake.append((t, "brave", "Gmail App Passwords - Google Account - Brave"))

db = sqlite3.connect(config.DB_PATH)
db.execute("CREATE TABLE IF NOT EXISTS samples (ts TEXT NOT NULL, app TEXT NOT NULL, title TEXT NOT NULL)")
db.executemany("INSERT INTO samples VALUES (?,?,?)", fake)
db.commit()
db.close()

ok, message = actions.deliver_daily_report()
print("success:", ok)
print(message)
