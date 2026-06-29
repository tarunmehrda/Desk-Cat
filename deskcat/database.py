"""SQLite storage for activity samples.

Privacy by design:
- Only window titles and app names are stored. Never keystrokes.
- The whole table is wiped automatically after the daily report is emailed.
"""

import sqlite3
from datetime import datetime, timedelta

from . import config


def _connect() -> sqlite3.Connection:
    db = sqlite3.connect(config.DB_PATH)
    db.execute(
        """CREATE TABLE IF NOT EXISTS samples (
               ts    TEXT NOT NULL,
               app   TEXT NOT NULL,
               title TEXT NOT NULL
           )"""
    )
    db.execute(
        """CREATE TABLE IF NOT EXISTS notes (
               ts   TEXT NOT NULL,
               app  TEXT NOT NULL,
               text TEXT NOT NULL
           )"""
    )
    return db


def add_note(app: str, text: str) -> None:
    with _connect() as db:
        db.execute(
            "INSERT INTO notes VALUES (?, ?, ?)",
            (datetime.now().isoformat(timespec="seconds"), app, text[:2000]),
        )


def get_notes(since: datetime | None = None) -> list[tuple[str, str, str]]:
    """Return (ts, app, text) rows of captured typing."""
    with _connect() as db:
        if since is None:
            return db.execute("SELECT ts, app, text FROM notes ORDER BY ts").fetchall()
        return db.execute(
            "SELECT ts, app, text FROM notes WHERE ts >= ? ORDER BY ts",
            (since.isoformat(timespec="seconds"),),
        ).fetchall()


def add_sample(app: str, title: str) -> None:
    with _connect() as db:
        db.execute(
            "INSERT INTO samples VALUES (?, ?, ?)",
            (datetime.now().isoformat(timespec="seconds"), app, title),
        )


def get_samples(since: datetime | None = None) -> list[tuple[str, str, str]]:
    """Return (ts, app, title) rows; all rows when since is None."""
    with _connect() as db:
        if since is None:
            return db.execute("SELECT ts, app, title FROM samples ORDER BY ts").fetchall()
        return db.execute(
            "SELECT ts, app, title FROM samples WHERE ts >= ? ORDER BY ts",
            (since.isoformat(timespec="seconds"),),
        ).fetchall()


def get_stats(since: datetime | None = None) -> dict:
    """Aggregate numbers for the report header."""
    rows = get_samples(since)
    active_minutes = len(rows) * config.SAMPLE_INTERVAL / 60

    per_app: dict[str, float] = {}
    for _, app, _ in rows:
        per_app[app] = per_app.get(app, 0) + config.SAMPLE_INTERVAL / 60
    top_apps = sorted(per_app.items(), key=lambda kv: kv[1], reverse=True)

    first = rows[0][0][11:16] if rows else "--:--"
    last = rows[-1][0][11:16] if rows else "--:--"
    return {
        "samples": len(rows),
        "active_minutes": round(active_minutes),
        "top_apps": top_apps[:5],
        "apps_used": len(per_app),
        "first_seen": first,
        "last_seen": last,
    }


def get_analysis(since: datetime | None = None) -> dict:
    """Deeper numbers for the report's graphs and the improvement tips.

    - minutes of activity for each hour of the day (the timeline graph)
    - context switches: how often you jumped between different apps
    - longest unbroken streak on a single app (deep-focus indicator)
    - focus score 0-100: punished by frequent app switching
    """
    rows = get_samples(since)
    step = config.SAMPLE_INTERVAL / 60  # minutes per sample

    per_hour: dict[int, float] = {}
    switches = 0
    longest = {"app": "-", "mins": 0.0}
    streak = {"app": None, "mins": 0.0}

    for i, (ts, app, _) in enumerate(rows):
        per_hour[int(ts[11:13])] = per_hour.get(int(ts[11:13]), 0) + step
        if i and app != rows[i - 1][1]:
            switches += 1
        if app == streak["app"]:
            streak["mins"] += step
        else:
            streak = {"app": app, "mins": step}
        if streak["mins"] > longest["mins"]:
            longest = dict(streak)

    total_mins = len(rows) * step
    hours_active = max(total_mins / 60, 0.25)
    switches_per_hour = switches / hours_active
    focus_score = int(max(5, min(100, 100 - switches_per_hour * 4)))
    peak_hour = max(per_hour, key=per_hour.get) if per_hour else None

    return {
        "per_hour": per_hour,
        "switches": switches,
        "switches_per_hour": round(switches_per_hour, 1),
        "longest_app": longest["app"],
        "longest_mins": round(longest["mins"]),
        "focus_score": focus_score,
        "peak_hour": peak_hour,
    }


def clear_all() -> int:
    """Wipe all stored samples AND notes. Returns rows deleted from samples."""
    with _connect() as db:
        n = db.execute("SELECT COUNT(*) FROM samples").fetchone()[0]
        db.execute("DELETE FROM samples")
        db.execute("DELETE FROM notes")
    return n


def since_hours(hours: float) -> datetime:
    return datetime.now() - timedelta(hours=hours)
