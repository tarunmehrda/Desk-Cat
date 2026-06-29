"""The Messenger — emails the PDF report via Gmail.

Returns True only when Gmail accepted the message; the caller wipes the
activity logs ONLY on success, so a failed send never loses your day.
"""

import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

from . import config


def send_report(pdf_path: str, range_label: str) -> tuple[bool, str]:
    """Send the PDF. Returns (success, human_readable_message)."""
    msg = EmailMessage()
    msg["From"] = f"Desk Cat <{config.EMAIL_ADDRESS}>"
    msg["To"] = config.RECIPIENT_EMAIL
    msg["Subject"] = f"Your Desk Cat report - {range_label} - {datetime.now():%d %b %Y}"
    msg.set_content(
        f"Meow, {config.USER_NAME}!\n\n"
        f"Your {range_label.lower()} report is attached as a PDF.\n\n"
        "Privacy note: Desk Cat reads your app activity and the notes you "
        "type to pull out your key points and ideas. It skips password and "
        "login screens, keeps everything on your own PC, and deletes all logs "
        "automatically after this email is sent.\n\n"
        "- Desk Cat"
    )

    pdf = Path(pdf_path)
    msg.add_attachment(
        pdf.read_bytes(),
        maintype="application",
        subtype="pdf",
        filename=pdf.name,
    )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as server:
            server.login(config.EMAIL_ADDRESS, config.EMAIL_APP_PASSWORD)
            server.send_message(msg)
        return True, f"Report emailed to {config.RECIPIENT_EMAIL}"
    except smtplib.SMTPAuthenticationError:
        return False, ("Gmail rejected the login. Check EMAIL_APP_PASSWORD in .env "
                       "(it must be an App Password, not your normal password).")
    except Exception as exc:
        return False, f"Email failed: {exc}"
