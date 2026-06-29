"""Build DeskCat.exe — a single file non-programmers can just double-click.

    pip install pyinstaller
    python build_exe.py

Output lands in dist/DeskCat.exe. The exe stores its settings and data in
%APPDATA%\\Desk Cat (see deskcat/config.py), never next to itself.
"""

import subprocess
import sys
from pathlib import Path

from deskcat.tray import draw_cat_icon

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
BUILD.mkdir(exist_ok=True)

# The tray cat doubles as the exe icon — no image files in the repo.
icon_path = BUILD / "deskcat.ico"
draw_cat_icon(size=256).save(
    icon_path, sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)]
)
print(f"icon: {icon_path}")

# Optional imports inside openai/fpdf2 that Desk Cat never touches —
# excluding them takes the exe from ~93 MB down to a sane size.
EXCLUDES = [
    "numpy", "pandas", "scipy", "sqlalchemy", "lxml", "openpyxl",
    "jinja2", "pytz", "websockets", "rich", "pygments", "cryptography",
    "fsspec", "matplotlib", "IPython",
]

cmd = [
    sys.executable, "-m", "PyInstaller",
    "--noconfirm",
    "--onefile",
    "--noconsole",          # GUI app: no black console window
    "--name", "DeskCat",
    "--icon", str(icon_path),
    # Backends these libraries pick at runtime, which PyInstaller can't see:
    "--hidden-import", "pystray._win32",
    "--hidden-import", "pynput.keyboard._win32",
    "--hidden-import", "pynput.mouse._win32",
]
for mod in EXCLUDES:
    cmd += ["--exclude-module", mod]
cmd.append(str(ROOT / "main.py"))
print(" ".join(cmd))
raise SystemExit(subprocess.call(cmd))
