"""The Watcher — samples the active window every SAMPLE_INTERVAL seconds.

What it records: app name + window title. Nothing else.
When you step away (no mouse/keyboard for IDLE_THRESHOLD seconds) it records nothing.
"""

import ctypes
import threading
import time

import psutil
import win32gui
import win32process

from . import config, database


class _LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]


def idle_seconds() -> float:
    """Seconds since the user last touched mouse or keyboard."""
    info = _LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(_LASTINPUTINFO)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info))
    return (ctypes.windll.kernel32.GetTickCount() - info.dwTime) / 1000


def active_window() -> tuple[str, str] | None:
    """Return (app_name, window_title) of the foreground window, or None."""
    try:
        hwnd = win32gui.GetForegroundWindow()
        title = win32gui.GetWindowText(hwnd).strip()
        if not title:
            return None
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        app = psutil.Process(pid).name().removesuffix(".exe")
        return app, title[:200]
    except Exception:
        return None


class Watcher:
    """Background sampler with pause/resume support."""

    def __init__(self, keywatch=None):
        self._paused = threading.Event()
        self._stop = threading.Event()
        self.user_is_idle = False  # read by the desktop pet for sleep animation
        self.keywatch = keywatch   # optional KeyWatch for typed-idea capture
        self._last_app = "unknown"

    @property
    def paused(self) -> bool:
        return self._paused.is_set()

    def toggle_pause(self) -> bool:
        if self.paused:
            self._paused.clear()
        else:
            self._paused.set()
        return self.paused

    def stop(self) -> None:
        self._stop.set()

    def run(self) -> None:
        while not self._stop.is_set():
            self.user_is_idle = idle_seconds() > config.IDLE_THRESHOLD
            if not self.paused:
                snap = active_window()
                if snap and not self.user_is_idle:
                    self._last_app = snap[0]
                    database.add_sample(*snap)
                # flush any text typed since the last tick into "notes"
                if self.keywatch is not None:
                    typed = self.keywatch.take_text()
                    if typed:
                        database.add_note(self._last_app, typed)
            self._stop.wait(config.SAMPLE_INTERVAL)

    def start_in_background(self) -> threading.Thread:
        t = threading.Thread(target=self.run, name="watcher", daemon=True)
        t.start()
        return t
