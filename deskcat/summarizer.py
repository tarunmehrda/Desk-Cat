"""The Brain — turns activity + typed notes into a short, point-based summary.

The summary is capped at 10-15 key bullet points. It blends two things:
  - what you DID (from window-title activity), and
  - what you WROTE (important ideas/tasks pulled from your typed notes,
    e.g. "make an app for calculator" -> "Wants a calculator app").
"""

from datetime import datetime

from openai import OpenAI

from . import config, database

def _client() -> OpenAI:
    """Created on first use, not import — the key may be entered in the
    setup window after this module is already loaded."""
    return OpenAI(base_url=config.NVIDIA_BASE_URL, api_key=config.NVIDIA_API_KEY)

MAX_POINTS = 15


def _compact_log(rows: list[tuple[str, str, str]]) -> str:
    """Merge consecutive identical activities into single lines with durations.

    300 raw samples become ~30 readable lines, which keeps the prompt small
    and the AI focused.
    """
    blocks: list[dict] = []
    for ts, app, title in rows:
        if blocks and blocks[-1]["app"] == app and blocks[-1]["title"] == title:
            blocks[-1]["mins"] += config.SAMPLE_INTERVAL / 60
            continue
        blocks.append({"start": ts[11:16], "app": app, "title": title,
                       "mins": config.SAMPLE_INTERVAL / 60})
    return "\n".join(
        f"{b['start']} | {b['app']} | {b['title']} | ~{max(1, round(b['mins']))} min"
        for b in blocks
    )


def _compact_notes(rows: list[tuple[str, str, str]]) -> str:
    """Typed-text snippets, newest-trimmed, ready for idea extraction."""
    out = []
    for ts, app, text in rows:
        clean = " ".join(text.split())
        if clean:
            out.append(f"{ts[11:16]} | {app} | {clean[:300]}")
    return "\n".join(out)


FALLBACK_TIPS = [
    "Try grouping similar tasks together so you switch apps less often.",
    "Pick your most productive hour and protect it - no browser, one task.",
    "Take a 5-minute break every hour; rested focus beats long tired stretches.",
]


def summarize(since: datetime | None, range_label: str, hours_hint: float) -> dict:
    """Return {"summary": str, "tips": [str, str, str]}."""
    rows = database.get_samples(since)
    if not rows:
        return {"summary": ("No activity was recorded in this period. "
                            "Either the watcher was paused or you were away "
                            "from the PC."),
                "tips": FALLBACK_TIPS}

    notes = database.get_notes(since)
    notes_block = _compact_notes(notes) or "(nothing typed was captured)"

    prompt = f"""You are Desk Cat, a friendly assistant that summarizes a work session.
You are given two things for the period "{range_label}":

ACTIVITY LOG (start time | app | window title | duration) - what they did:
{_compact_log(rows)}

TYPED NOTES (time | app | text the user actually typed) - what they wrote:
{notes_block}

Write a summary as a SHORT BULLET LIST: between 10 and {MAX_POINTS} points MAXIMUM.
Each point is ONE short line starting with "- ".

The points must cover BOTH:
1. The main things they DID (group related activity, mention rough time spent).
2. The important IDEAS, TASKS, or REQUESTS found in the typed notes. Turn a
   typed phrase into a clear point. Example: if they typed "make an app for
   calculator", write a point like "- Wants to build a calculator app".
   Capture goals, to-dos, decisions, and questions they wrote.

Strict rules:
- {MAX_POINTS} points maximum. Pick only the MOST important. Do not exceed it.
- Use ONLY what is in the data. Never invent anything.
- IGNORE and never repeat anything that looks like a password, secret key,
  card number, or other private credential.
- Plain text, second person ("You..."). No markdown symbols like # or *.
- Optionally end with ONE short warm cat closing line (a single cat pun is fine)."""

    try:
        response = _client().chat.completions.create(
            model=config.MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4,
            max_tokens=900,
        )
        summary = _cap_points(response.choices[0].message.content.strip())
    except Exception as exc:
        # The report must still be generated even if the AI is unreachable.
        return {"summary": (f"(AI summary unavailable: {exc})\n\n"
                            f"Raw activity log:\n{_compact_log(rows)}"),
                "tips": FALLBACK_TIPS}

    return {"summary": summary, "tips": _coach_tips(since)}


def _cap_points(text: str) -> str:
    """Keep at most MAX_POINTS bullet lines; preserve any closing line."""
    lines = text.splitlines()
    bullets, closing, kept = [], [], 0
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(("-", "*", "•")):
            if kept < MAX_POINTS:
                bullets.append("- " + stripped.lstrip("-*• ").strip())
                kept += 1
        elif stripped and kept and not stripped.startswith(("-", "*", "•")):
            closing.append(stripped)  # warm closing sentence after bullets
    result = "\n".join(bullets)
    if closing:
        result += "\n\n" + " ".join(closing[:1])
    return result or text


def _coach_tips(since: datetime | None) -> list[str]:
    """Small second AI call: 3 tips grounded in the measured numbers."""
    a = database.get_analysis(since)
    stats = database.get_stats(since)
    top = ", ".join(f"{app} {round(m)}min" for app, m in stats["top_apps"][:3])
    facts = (f"focus score {a['focus_score']}/100, "
             f"{a['switches']} app switches ({a['switches_per_hour']} per hour), "
             f"longest unbroken focus {a['longest_mins']} min on {a['longest_app']}, "
             f"most active hour {a['peak_hour']}:00, "
             f"time per app: {top}")
    prompt = (f"You are a friendly productivity coach (who is a cat). "
              f"Measured facts about the user's PC session today: {facts}. "
              f"Give EXACTLY 3 short, specific tips to improve tomorrow, each "
              f"referring to these numbers. One line each, start with '- ', "
              f"max 18 words per tip, plain text, no markdown.")
    try:
        response = _client().chat.completions.create(
            model=config.MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=220,
        )
        tips = [line.lstrip("- ").strip()
                for line in response.choices[0].message.content.splitlines()
                if line.strip().startswith("-")]
        return tips[:3] or FALLBACK_TIPS
    except Exception:
        return FALLBACK_TIPS
