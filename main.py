"""Desk Cat — start everything.

    python main.py

What runs:
  1. Watcher thread   — samples your active window (titles only, no keystrokes)
  2. Scheduler thread — at SUMMARY_TIME, builds the PDF, emails it,
                        then wipes the logs (only if the email succeeded)
  3. Desktop pet      — the animated cat above your taskbar
  4. Tray icon        — menu: reports on demand, pause, quit (main thread)
"""

import sys
import threading
import time

import schedule

from deskcat import actions, config
from deskcat.keywatch import KeyWatch
from deskcat.logger import Watcher, active_window
from deskcat.pet import DesktopPet
from deskcat.tray import TrayApp


def main() -> None:
    if config.validate():
        # Missing settings -> friendly setup window instead of a crash.
        # (The exe has no console, so printing wouldn't be seen anyway.)
        from deskcat import setup_wizard

        if not setup_wizard.run():
            sys.exit(0)  # user closed the window — try again next launch

    pet = DesktopPet(None)  # watcher attached just below

    # KeyWatch captures typed ideas + listens for CATOPEN / CATHIDE magic words
    keywatch = KeyWatch(
        get_window=active_window,
        on_show=lambda: pet.show(),
        on_hide=lambda: pet.hide(),
    )

    watcher = Watcher(keywatch=keywatch)
    pet.watcher = watcher
    keywatch.start()
    watcher.start_in_background()

    stop_flag = threading.Event()
    tray = TrayApp(watcher, on_quit=stop_flag.set)

    def daily_job():
        ok, message = actions.deliver_daily_report()
        tray.notify(message)

    schedule.every().day.at(config.SUMMARY_TIME).do(daily_job)

    def scheduler_loop():
        while not stop_flag.is_set():
            schedule.run_pending()
            time.sleep(20)

    threading.Thread(target=scheduler_loop, name="scheduler", daemon=True).start()

    pet.start_in_background()

    print(f"{config.APP_NAME} is running - look for the cat in your system tray "
          f"and above the taskbar. Daily report at {config.SUMMARY_TIME}.\n"
          f"Tip: type {config.CAT_SHOW_WORD} to show the cat, "
          f"{config.CAT_HIDE_WORD} to hide it.")
    tray.run()  # blocks until Quit


if __name__ == "__main__":
    main()
