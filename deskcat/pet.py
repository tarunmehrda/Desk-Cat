"""The Desktop Pet — a cute animated cat that sits above your taskbar.

- Blinks, flicks its tail, and shows blushing cheeks while you work.
- Falls asleep (closed eyes + Zzz) when you go idle or pause watching.
- CLICK the cat  -> cute menu: pick a time range (1h / 2h / 4h / today),
                    choose "open PDF" or "email it to me", edit settings.
- Drag to move it anywhere. Right-click hides it (tray keeps running).

Runs in its own thread with its own tkinter mainloop so it never blocks
the watcher or the tray.
"""

import threading
import tkinter as tk

from . import actions, config

INDIGO = "#4F46E5"
INDIGO_DARK = "#4338CA"
PINK = "#F9A8D4"
PINK_SOFT = "#FBCFE8"
CREAM = "#FFFFFF"
TRANSPARENT = "#FF00FF"  # magenta is keyed out as transparent

RANGES = [
    ("Last 1 hour", 1),
    ("Last 2 hours", 2),
    ("Last 4 hours", 4),
    ("Today so far", None),
]


class DesktopPet:
    def __init__(self, watcher):
        self.watcher = watcher
        self._frame = 0
        self._menu = None
        self._moved = False
        self._bubble = ""        # speech bubble text ("" = hidden)
        self._bubble_until = 0   # frame number when the bubble disappears

    # ------------------------------------------------------------------ #
    #  Drawing the cat                                                    #
    # ------------------------------------------------------------------ #
    def _say(self, text: str, frames: int = 6):
        self._bubble = text
        self._bubble_until = self._frame + frames

    def _draw(self):
        c = self.canvas
        c.delete("all")
        sleeping = self.watcher.user_is_idle or self.watcher.paused
        blink = (not sleeping) and (self._frame % 9 == 0)
        tail_up = self._frame % 4 in (0, 1)

        # ---- tail (swishes) ----
        if tail_up:
            c.create_line(106, 92, 128, 62, width=8, fill=INDIGO,
                          capstyle="round", smooth=True)
            c.create_line(120, 73, 128, 62, width=8, fill=PINK_SOFT,
                          capstyle="round")  # pink tail tip
        else:
            c.create_line(106, 92, 130, 84, width=8, fill=INDIGO,
                          capstyle="round", smooth=True)
            c.create_line(122, 86, 130, 84, width=8, fill=PINK_SOFT,
                          capstyle="round")

        # ---- body + white tummy ----
        c.create_oval(30, 66, 108, 110, fill=INDIGO, outline="")
        c.create_oval(50, 80, 88, 108, fill=CREAM, outline="")
        # little front paws
        c.create_oval(48, 100, 64, 110, fill=INDIGO, outline="")
        c.create_oval(74, 100, 90, 110, fill=INDIGO, outline="")
        c.create_line(54, 104, 54, 109, fill=INDIGO_DARK)
        c.create_line(58, 104, 58, 109, fill=INDIGO_DARK)
        c.create_line(80, 104, 80, 109, fill=INDIGO_DARK)
        c.create_line(84, 104, 84, 109, fill=INDIGO_DARK)

        # ---- ears with pink inside ----
        c.create_polygon(34, 40, 42, 12, 60, 32, fill=INDIGO)
        c.create_polygon(102, 40, 94, 12, 76, 32, fill=INDIGO)
        c.create_polygon(40, 34, 45, 18, 54, 30, fill=PINK_SOFT)
        c.create_polygon(96, 34, 91, 18, 82, 30, fill=PINK_SOFT)

        # ---- big round head ----
        c.create_oval(28, 24, 108, 86, fill=INDIGO, outline="")

        # ---- eyes (big and shiny = cute) ----
        if sleeping or blink:
            # happy closed eyes: little arcs
            c.create_arc(44, 46, 58, 58, start=200, extent=140,
                         style="arc", outline=CREAM, width=3)
            c.create_arc(78, 46, 92, 58, start=200, extent=140,
                         style="arc", outline=CREAM, width=3)
        else:
            c.create_oval(44, 42, 60, 60, fill=CREAM, outline="")
            c.create_oval(76, 42, 92, 60, fill=CREAM, outline="")
            c.create_oval(49, 47, 57, 57, fill=INDIGO_DARK, outline="")
            c.create_oval(81, 47, 89, 57, fill=INDIGO_DARK, outline="")
            # sparkles in the eyes
            c.create_oval(51, 48, 54, 51, fill=CREAM, outline="")
            c.create_oval(83, 48, 86, 51, fill=CREAM, outline="")

        # ---- blush cheeks ----
        c.create_oval(34, 60, 46, 67, fill=PINK, outline="")
        c.create_oval(90, 60, 102, 67, fill=PINK, outline="")

        # ---- pink nose + "w" mouth ----
        c.create_polygon(64, 62, 72, 62, 68, 67, fill=PINK)
        c.create_arc(61, 64, 68, 72, start=180, extent=180,
                     style="arc", outline=CREAM, width=2)
        c.create_arc(68, 64, 75, 72, start=180, extent=180,
                     style="arc", outline=CREAM, width=2)

        # ---- whiskers ----
        for y in (60, 65):
            c.create_line(18, y, 36, y + 1, fill=CREAM, width=1)
            c.create_line(118, y, 100, y + 1, fill=CREAM, width=1)

        # ---- Zzz when sleeping ----
        if sleeping:
            offset = (self._frame % 3) * 2
            c.create_text(116, 26 - offset, text="z", fill=INDIGO,
                          font=("Segoe UI", 11, "bold"))
            c.create_text(124, 14 - offset, text="Z", fill=INDIGO,
                          font=("Segoe UI", 14, "bold"))

        # ---- speech bubble ----
        if self._bubble and self._frame < self._bubble_until:
            w = max(70, 7 * len(self._bubble) + 16)
            x0 = max(2, 68 - w // 2)
            c.create_oval(x0, 2, x0 + w, 24, fill=CREAM, outline=INDIGO, width=2)
            c.create_polygon(62, 22, 74, 22, 68, 30, fill=CREAM, outline=INDIGO)
            c.create_text(x0 + w // 2, 13, text=self._bubble, fill=INDIGO_DARK,
                          font=("Segoe UI", 8, "bold"))

    def _tick(self):
        self._frame += 1
        self._draw()
        self.root.after(700, self._tick)

    # ------------------------------------------------------------------ #
    #  Click menu                                                         #
    # ------------------------------------------------------------------ #
    def _toggle_menu(self):
        if self._menu is not None and self._menu.winfo_exists():
            self._menu.destroy()
            self._menu = None
            return

        m = tk.Toplevel(self.root)
        m.overrideredirect(True)
        m.attributes("-topmost", True)
        self._menu = m

        border = tk.Frame(m, bg=INDIGO)
        border.pack()
        panel = tk.Frame(border, bg=CREAM)
        panel.pack(padx=2, pady=2)

        tk.Label(panel, text="What should I fetch?", bg=INDIGO, fg=CREAM,
                 font=("Segoe UI", 10, "bold"), pady=5, padx=10
                 ).pack(fill="x")

        self._email_var = tk.BooleanVar(value=False)

        def styled_button(text, command):
            b = tk.Button(panel, text=text, command=command,
                          bg=CREAM, fg=INDIGO_DARK, relief="flat",
                          font=("Segoe UI", 9), anchor="w", padx=12, pady=4,
                          activebackground=PINK_SOFT, activeforeground=INDIGO_DARK,
                          cursor="hand2")
            b.pack(fill="x")
            b.bind("<Enter>", lambda e: b.config(bg=PINK_SOFT))
            b.bind("<Leave>", lambda e: b.config(bg=CREAM))
            return b

        for label, hours in RANGES:
            styled_button(f"  {label}",
                          lambda h=hours: self._make_report(h))

        tk.Checkbutton(panel, text="Email it to me (else: open PDF)",
                       variable=self._email_var, bg=CREAM, fg=INDIGO_DARK,
                       activebackground=CREAM, selectcolor=PINK_SOFT,
                       font=("Segoe UI", 8, "italic"), anchor="w", padx=10
                       ).pack(fill="x", pady=(2, 2))

        tk.Frame(panel, bg=PINK_SOFT, height=1).pack(fill="x", padx=6, pady=2)
        styled_button("  Edit settings", self._edit_settings)
        styled_button("  Close menu", self._toggle_menu)

        # position the menu just above the cat
        m.update_idletasks()
        x = self.root.winfo_x() + 68 - m.winfo_width() // 2
        y = self.root.winfo_y() - m.winfo_height() - 6
        m.geometry(f"+{max(8, x)}+{max(8, y)}")

    def _close_menu(self):
        if self._menu is not None and self._menu.winfo_exists():
            self._menu.destroy()
        self._menu = None

    def _make_report(self, hours):
        email = self._email_var.get()
        self._close_menu()
        self._say("Reading your day...", frames=60)

        def job():
            try:
                message = actions.report_range(hours, email=email)
                self._say("Sent to your inbox!" if email else "Here you go!",
                          frames=8)
            except Exception:
                self._say("Oops, something failed", frames=8)

        threading.Thread(target=job, daemon=True).start()

    def _edit_settings(self):
        self._close_menu()
        self._say("Opening settings...", frames=4)
        try:
            actions.open_settings()
        except Exception:
            self._say("Could not open .env", frames=6)

    # ------------------------------------------------------------------ #
    #  Mouse: drag to move, plain click = menu, right-click = hide        #
    # ------------------------------------------------------------------ #
    def _press(self, e):
        self._drag = (e.x, e.y)
        self._moved = False

    def _motion(self, e):
        if abs(e.x - self._drag[0]) + abs(e.y - self._drag[1]) > 4:
            self._moved = True
            x = self.root.winfo_x() + e.x - self._drag[0]
            y = self.root.winfo_y() + e.y - self._drag[1]
            self.root.geometry(f"+{x}+{y}")
            self._close_menu()

    def _release(self, e):
        if not self._moved:
            self._toggle_menu()

    # ------------------------------------------------------------------ #
    #  Lifecycle                                                          #
    # ------------------------------------------------------------------ #
    def _build_window(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)           # no title bar
        self.root.attributes("-topmost", True)     # always on top
        self.root.attributes("-transparentcolor", TRANSPARENT)
        self.canvas = tk.Canvas(self.root, width=140, height=112,
                                bg=TRANSPARENT, highlightthickness=0)
        self.canvas.pack()
        # bottom-right corner, above the taskbar
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"140x112+{sw - 190}+{sh - 205}")

        self.canvas.bind("<Button-1>", self._press)
        self.canvas.bind("<B1-Motion>", self._motion)
        self.canvas.bind("<ButtonRelease-1>", self._release)
        self.canvas.bind("<Button-3>",
                         lambda e: (self._close_menu(), self.root.withdraw()))

        self._say(f"Hi {config.USER_NAME}!", frames=6)
        self._tick()
        self.root.mainloop()

    def show(self) -> None:
        """Unhide the cat (safe to call from any thread, e.g. magic word)."""
        root = getattr(self, "root", None)
        if root is not None:
            root.after(0, lambda: (root.deiconify(), root.attributes("-topmost", True),
                                   self._say(f"I'm back, {config.USER_NAME}!", 6)))

    def hide(self) -> None:
        """Hide the cat (safe to call from any thread)."""
        root = getattr(self, "root", None)
        if root is not None:
            root.after(0, lambda: (self._close_menu(), root.withdraw()))

    def start_in_background(self) -> None:
        threading.Thread(target=self._build_window, name="pet", daemon=True).start()
