"""High-level actions shared by the tray menu, the scheduler, and the pet.

The key logic lives in deliver_daily_report():
  1. build PDF from EVERYTHING currently stored (so if yesterday's email
     failed, today's report simply covers both days - nothing is ever lost)
  2. email it
  3. only on confirmed success: wipe the logs and delete the local PDF
     (your activity history never sits on disk longer than needed)
"""

import os
from pathlib import Path

from . import config, database, emailer, pdf_report


def report_range(hours: float | None, email: bool = False) -> str:
    """On-demand detailed report for the chosen range.

    hours=None means "today so far". email=True sends it to your inbox
    instead of opening it. On-demand reports never delete logs - only the
    daily delivery cleans up.
    """
    if hours is None:
        since, label, hint = None, "Today so far", 10.0
    else:
        since = database.since_hours(hours)
        unit = "hour" if hours == 1 else "hours"
        label, hint = f"Last {hours:g} {unit} (detailed)", float(hours)

    path = pdf_report.build_report(since=since, range_label=label, hours_hint=hint)
    if email:
        ok, message = emailer.send_report(path, label)
        return message
    os.startfile(path)
    return f"Report opened: {Path(path).name}"


def open_report_last_hour() -> str:
    """Quick shortcut used by the tray menu."""
    return report_range(1)


def open_settings() -> None:
    """Open the settings file in the default editor (the 'edit' feature).

    Changes apply on the next start; the first-run window handles initial setup.
    """
    if not config.ENV_PATH.exists():
        config.ENV_PATH.write_text("# Desk Cat settings\n", encoding="utf-8")
    os.startfile(str(config.ENV_PATH))


def open_report_today() -> str:
    """On-demand report of everything stored so far today; opens locally."""
    return report_range(None)


def deliver_daily_report() -> tuple[bool, str]:
    """Build -> email -> (on success) wipe logs + delete local PDF."""
    stats = database.get_stats(None)
    if stats["samples"] == 0:
        return False, "Nothing recorded today - skipping the daily report."

    path = pdf_report.build_report(
        since=None,
        range_label="Daily Report",
        hours_hint=10,
    )
    ok, message = emailer.send_report(path, "Daily Report")

    if ok:
        deleted = database.clear_all()
        Path(path).unlink(missing_ok=True)
        message += f" - cleaned up {deleted} log entries."
    # On failure: logs AND the PDF stay; tomorrow's report will include today.
    return ok, message
