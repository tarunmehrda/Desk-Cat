"""First-run setup window — a friendly form instead of editing .env by hand.

Shown automatically when required settings are missing (fresh install of the
exe, or a fresh clone). Writes .env to config.ENV_PATH and reloads config in
place, so the app can continue starting without a restart.
"""

import re
import tkinter as tk
from tkinter import messagebox

from . import config

INDIGO = "#4F46E5"
PINK_SOFT = "#FBCFE8"
BG = "#FFFFFF"

FIELDS = [
    # (env key, label, hint, hide input?)
    ("USER_NAME", "Your name",
     "How the cat greets you (e.g. Tanvi)", False),
    ("NVIDIA_API_KEY", "NVIDIA API key",
     "Free key from build.nvidia.com (starts with nvapi-)", True),
    ("EMAIL_ADDRESS", "Your Gmail address",
     "Reports are sent FROM this account", False),
    ("EMAIL_APP_PASSWORD", "Gmail app password",
     "NOT your real password! Google Account > Security > 2-Step Verification > App passwords",
     True),
    ("RECIPIENT_EMAIL", "Send reports to",
     "Leave empty to send to yourself", False),
    ("SUMMARY_TIME", "Daily report time",
     "24h clock, e.g. 18:00", False),
]


def _problems(values: dict[str, str]) -> list[str]:
    out = []
    if not values["NVIDIA_API_KEY"] or values["NVIDIA_API_KEY"].startswith("nvapi-your"):
        out.append("NVIDIA API key is missing (get a free one at build.nvidia.com)")
    if "@" not in values["EMAIL_ADDRESS"]:
        out.append("Gmail address doesn't look right")
    if not values["EMAIL_APP_PASSWORD"].replace(" ", ""):
        out.append("Gmail app password is missing")
    if values["RECIPIENT_EMAIL"] and "@" not in values["RECIPIENT_EMAIL"]:
        out.append("'Send reports to' doesn't look like an email address")
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", values["SUMMARY_TIME"]):
        out.append("Daily report time must look like 18:00")
    return out


def _save(values: dict[str, str]) -> None:
    lines = ["# Desk Cat settings — edited via the setup window.", ""]
    lines += [f"{key}={values[key]}" for key, *_ in FIELDS if values[key]]
    extras = {
        "NVIDIA_BASE_URL": config.NVIDIA_BASE_URL,
        "MODEL_NAME": config.MODEL_NAME,
        "SAMPLE_INTERVAL": config.SAMPLE_INTERVAL,
        "IDLE_THRESHOLD": config.IDLE_THRESHOLD,
    }
    lines += [f"{k}={v}" for k, v in extras.items()]
    config.ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    config.reload()


def run() -> bool:
    """Show the form. Returns True once valid settings are saved,
    False if the user closes the window without finishing."""
    root = tk.Tk()
    root.title("Desk Cat — first-time setup")
    root.configure(bg=BG)
    root.resizable(False, False)
    root.attributes("-topmost", True)

    tk.Label(root, text="🐱  Welcome to Desk Cat!", font=("Segoe UI", 15, "bold"),
             fg=INDIGO, bg=BG).grid(row=0, column=0, columnspan=2,
                                    padx=20, pady=(16, 2), sticky="w")
    tk.Label(root, text="Three small things and your cat is ready.",
             font=("Segoe UI", 10), fg="#6B7280", bg=BG
             ).grid(row=1, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="w")

    entries: dict[str, tk.Entry] = {}
    row = 2
    defaults = {
        "USER_NAME": "" if config.USER_NAME == "friend" else config.USER_NAME,
        "NVIDIA_API_KEY": config.NVIDIA_API_KEY,
        "EMAIL_ADDRESS": config.EMAIL_ADDRESS,
        "EMAIL_APP_PASSWORD": config.EMAIL_APP_PASSWORD,
        "RECIPIENT_EMAIL": config.RECIPIENT_EMAIL,
        "SUMMARY_TIME": config.SUMMARY_TIME,
    }
    for key, label, hint, secret in FIELDS:
        tk.Label(root, text=label, font=("Segoe UI", 10, "bold"), bg=BG, anchor="w"
                 ).grid(row=row, column=0, padx=(20, 8), pady=(6, 0), sticky="w")
        entry = tk.Entry(root, width=42, font=("Segoe UI", 10),
                         show="•" if secret else "",
                         relief="solid", bd=1, highlightthickness=1,
                         highlightcolor=INDIGO)
        entry.insert(0, defaults.get(key, ""))
        entry.grid(row=row, column=1, padx=(0, 20), pady=(6, 0), sticky="w")
        entries[key] = entry
        tk.Label(root, text=hint, font=("Segoe UI", 8), fg="#9CA3AF", bg=BG,
                 wraplength=320, justify="left"
                 ).grid(row=row + 1, column=1, padx=(0, 20), sticky="w")
        row += 2

    done = {"saved": False}

    def submit() -> None:
        values = {key: entries[key].get().strip() for key, *_ in FIELDS}
        problems = _problems(values)
        if problems:
            messagebox.showwarning("Almost there!",
                                   "\n".join(f"• {p}" for p in problems), parent=root)
            return
        _save(values)
        done["saved"] = True
        root.destroy()

    tk.Button(root, text="Start Desk Cat  🐾", command=submit,
              font=("Segoe UI", 11, "bold"), fg="white", bg=INDIGO,
              activebackground="#4338CA", activeforeground="white",
              relief="flat", padx=18, pady=6, cursor="hand2"
              ).grid(row=row, column=0, columnspan=2, pady=16)

    root.eval("tk::PlaceWindow . center")
    root.mainloop()
    return done["saved"]
