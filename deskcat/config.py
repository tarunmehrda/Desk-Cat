"""Central configuration — loads .env once, everything else imports from here.

Always read values as config.X (attribute access), never `from config import X`,
so that reload() after the first-run setup window is picked up everywhere.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

APP_NAME = "Desk Cat"

# Frozen exe (PyInstaller) unpacks itself to a temp folder, so anything stored
# "next to the code" would vanish on every run — use %APPDATA%\Desk Cat instead.
if getattr(sys, "frozen", False):
    BASE_DIR = Path(os.environ.get("APPDATA", Path.home())) / APP_NAME
    BASE_DIR.mkdir(parents=True, exist_ok=True)
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

ENV_PATH = BASE_DIR / ".env"


def reload() -> None:
    """(Re)read .env and refresh every module-level value in place."""
    g = globals()
    load_dotenv(ENV_PATH, override=True)

    # --- AI ---
    g["NVIDIA_API_KEY"] = os.getenv("NVIDIA_API_KEY", "")
    g["NVIDIA_BASE_URL"] = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
    g["MODEL_NAME"] = os.getenv("MODEL_NAME", "meta/llama-3.1-8b-instruct")

    # --- User & Email ---
    g["USER_NAME"] = os.getenv("USER_NAME", "friend")
    g["EMAIL_ADDRESS"] = os.getenv("EMAIL_ADDRESS", "")
    g["EMAIL_APP_PASSWORD"] = os.getenv("EMAIL_APP_PASSWORD", "").replace(" ", "")
    g["RECIPIENT_EMAIL"] = os.getenv("RECIPIENT_EMAIL", "") or g["EMAIL_ADDRESS"]

    # --- Behavior ---
    g["SUMMARY_TIME"] = os.getenv("SUMMARY_TIME", "18:00")
    g["CAT_SHOW_WORD"] = os.getenv("CAT_SHOW_WORD", "CATOPEN").upper()
    g["CAT_HIDE_WORD"] = os.getenv("CAT_HIDE_WORD", "CATHIDE").upper()
    g["SAMPLE_INTERVAL"] = int(os.getenv("SAMPLE_INTERVAL", "30"))
    g["IDLE_THRESHOLD"] = int(os.getenv("IDLE_THRESHOLD", "180"))


reload()

# --- Paths ---
DB_PATH = BASE_DIR / "activity.db"
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(exist_ok=True)


def validate() -> list[str]:
    """Return a list of human-readable setup problems (empty list = all good)."""
    problems = []
    if not NVIDIA_API_KEY or NVIDIA_API_KEY.startswith("nvapi-your"):
        problems.append("NVIDIA_API_KEY is missing in .env (get one at build.nvidia.com)")
    if not EMAIL_ADDRESS or "@" not in EMAIL_ADDRESS:
        problems.append("EMAIL_ADDRESS is missing in .env")
    if not EMAIL_APP_PASSWORD or "PASTE" in EMAIL_APP_PASSWORD.upper():
        problems.append(
            "EMAIL_APP_PASSWORD is missing in .env "
            "(myaccount.google.com -> Security -> App passwords)"
        )
    return problems
