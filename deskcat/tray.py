"""The Tray Cat — a cute cat icon next to the clock with the app menu.

The icon is drawn with Pillow at runtime, so the project needs no image files.
"""

import threading

import pystray
from PIL import Image, ImageDraw

from . import actions, config

INDIGO = (79, 70, 229, 255)
GRAY = (148, 163, 184, 255)
PINK = (249, 168, 212, 255)
PINK_DEEP = (244, 114, 182, 255)


def draw_cat_icon(paused: bool = False, size: int = 64) -> Image.Image:
    """A cute round cat face. Gray when paused, indigo when watching."""
    color = GRAY if paused else INDIGO
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = size / 64  # scale helper

    # ears
    d.polygon([(8 * s, 26 * s), (14 * s, 4 * s), (28 * s, 18 * s)], fill=color)
    d.polygon([(56 * s, 26 * s), (50 * s, 4 * s), (36 * s, 18 * s)], fill=color)
    # pink inner ears
    d.polygon([(13 * s, 22 * s), (16 * s, 10 * s), (24 * s, 17 * s)], fill=PINK)
    d.polygon([(51 * s, 22 * s), (48 * s, 10 * s), (40 * s, 17 * s)], fill=PINK)
    # head
    d.ellipse([6 * s, 14 * s, 58 * s, 60 * s], fill=color)
    # eyes (happy closed arcs when paused, big sparkly when active)
    if paused:
        d.arc([19 * s, 32 * s, 29 * s, 41 * s], start=200, end=340,
              fill="white", width=max(2, int(3 * s)))
        d.arc([35 * s, 32 * s, 45 * s, 41 * s], start=200, end=340,
              fill="white", width=max(2, int(3 * s)))
    else:
        d.ellipse([19 * s, 30 * s, 29 * s, 42 * s], fill="white")
        d.ellipse([35 * s, 30 * s, 45 * s, 42 * s], fill="white")
        d.ellipse([22 * s, 33.5 * s, 27 * s, 40 * s], fill=color)
        d.ellipse([38 * s, 33.5 * s, 43 * s, 40 * s], fill=color)
        # eye sparkles
        d.ellipse([23 * s, 34.5 * s, 25 * s, 36.5 * s], fill="white")
        d.ellipse([39 * s, 34.5 * s, 41 * s, 36.5 * s], fill="white")
    # blush cheeks
    d.ellipse([10 * s, 44 * s, 18 * s, 49 * s], fill=PINK)
    d.ellipse([46 * s, 44 * s, 54 * s, 49 * s], fill=PINK)
    # pink nose + tiny smile
    d.polygon([(29 * s, 46 * s), (35 * s, 46 * s), (32 * s, 50 * s)], fill=PINK_DEEP)
    d.arc([27 * s, 47 * s, 32 * s, 53 * s], start=0, end=160,
          fill="white", width=max(1, int(2 * s)))
    d.arc([32 * s, 47 * s, 37 * s, 53 * s], start=20, end=180,
          fill="white", width=max(1, int(2 * s)))
    # whiskers
    for y in (45, 49):
        d.line([2 * s, y * s, 14 * s, (y + 1) * s], fill="white", width=max(1, int(2 * s)))
        d.line([62 * s, y * s, 50 * s, (y + 1) * s], fill="white", width=max(1, int(2 * s)))
    return img


class TrayApp:
    def __init__(self, watcher, on_quit):
        self.watcher = watcher
        self.on_quit = on_quit
        self.icon = pystray.Icon(
            "deskcat",
            draw_cat_icon(),
            f"{config.APP_NAME} - watching",
            menu=pystray.Menu(
                pystray.MenuItem("Report: last 1 hour (open PDF)",
                                 self._wrap(actions.open_report_last_hour,
                                            "Making your detailed 1-hour report...")),
                pystray.MenuItem("Report: today so far (open PDF)",
                                 self._wrap(actions.open_report_today,
                                            "Making today's report...")),
                pystray.MenuItem("Email today's report now", self._email_now),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Edit settings",
                                 lambda icon, item: actions.open_settings()),
                pystray.MenuItem("Pause / resume watching", self._toggle_pause),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Quit Desk Cat", self._quit),
            ),
        )

    def notify(self, message: str) -> None:
        try:
            self.icon.notify(message, config.APP_NAME)
        except Exception:
            pass  # notifications are nice-to-have, never fatal

    def _wrap(self, action, busy_message):
        """Run a slow action (AI call) off the menu thread so the UI stays snappy."""
        def handler(icon, item):
            self.notify(busy_message)
            threading.Thread(target=self._run_safely, args=(action,), daemon=True).start()
        return handler

    def _run_safely(self, action):
        try:
            action()
        except Exception as exc:
            self.notify(f"Oops: {exc}")

    def _email_now(self, icon, item):
        self.notify("Building and emailing today's report...")

        def job():
            try:
                ok, message = actions.deliver_daily_report()
                self.notify(message)
            except Exception as exc:
                self.notify(f"Oops: {exc}")

        threading.Thread(target=job, daemon=True).start()

    def _toggle_pause(self, icon, item):
        paused = self.watcher.toggle_pause()
        self.icon.icon = draw_cat_icon(paused)
        self.icon.title = f"{config.APP_NAME} - {'paused' if paused else 'watching'}"
        self.notify("Paused - not recording anything." if paused
                    else "Back to watching your day!")

    def _quit(self, icon, item):
        self.watcher.stop()
        self.icon.stop()
        self.on_quit()

    def run(self) -> None:
        """Blocks; call from the main thread."""
        self.icon.run()
