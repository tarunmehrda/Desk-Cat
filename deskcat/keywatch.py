"""The Notepad Ear — captures the text you type so the AI can pull out your
important ideas (e.g. you type "make an app for calculator" -> the report
notes "Tarun wants a calculator app").

How it stays sane and private:
- Buffers typed characters into readable text, handling Backspace/Enter.
- Flushed text is tied to the window you typed it in, then auto-deleted with
  everything else after the daily report is sent.
- It SKIPS capture whenever the active window looks like a password / login /
  banking screen, and the AI is told to ignore anything secret it still sees.
- Also listens for the magic words CATOPEN / CATHIDE (kept in memory only).
"""

import threading

from pynput import keyboard

from . import config

# Windows whose titles contain these are never captured (case-insensitive).
SENSITIVE = ("password", "sign in", "log in", "login", "bank", "payment",
             "credit card", "authenticator", "private", "incognito")


class KeyWatch:
    def __init__(self, get_window=None, on_show=None, on_hide=None):
        self._buffer = []          # captured text (list of chars)
        self._word = ""            # rolling window for magic-word detection
        self._lock = threading.Lock()
        self._get_window = get_window or (lambda: ("", ""))
        self._on_show = on_show
        self._on_hide = on_hide

    def _is_sensitive(self) -> bool:
        try:
            _, title = self._get_window()
            low = title.lower()
            return any(s in low for s in SENSITIVE)
        except Exception:
            return False

    def _on_press(self, key):
        # magic words first (work everywhere, even on sensitive screens)
        char = getattr(key, "char", None)
        if char:
            self._word = (self._word + char.upper())[-12:]
            if self._word.endswith(config.CAT_SHOW_WORD) and self._on_show:
                self._word = ""
                self._on_show()
                return
            if self._word.endswith(config.CAT_HIDE_WORD) and self._on_hide:
                self._word = ""
                self._on_hide()
                return
        else:
            self._word = ""

        if self._is_sensitive():
            return

        with self._lock:
            if key == keyboard.Key.backspace:
                if self._buffer:
                    self._buffer.pop()
            elif key == keyboard.Key.space:
                self._buffer.append(" ")
            elif key == keyboard.Key.enter:
                self._buffer.append("\n")
            elif char and char.isprintable():
                self._buffer.append(char)

    def take_text(self) -> str:
        """Return text typed since last call (reset), or '' if nothing useful."""
        with self._lock:
            text = "".join(self._buffer).strip()
            self._buffer.clear()
        return text if len(text) >= 4 else ""

    def start(self) -> None:
        keyboard.Listener(on_press=self._on_press, daemon=True).start()
