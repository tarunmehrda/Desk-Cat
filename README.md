<div align="center">

<img src="assets/hero.svg" alt="Desk Cat — a cute desktop cat that remembers your workday" width="880" />

<br/>

<img src="assets/typing.svg" alt="watching your active window… writing your AI daily summary… emailing it, then wiping the logs." width="680" />

<br/><br/>

<!-- Badges -->
<p>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11+-4F46E5?style=for-the-badge&logo=python&logoColor=white" />
  <img alt="Platform" src="https://img.shields.io/badge/Windows-10%20%7C%2011-4338CA?style=for-the-badge&logo=windows11&logoColor=white" />
  <img alt="AI" src="https://img.shields.io/badge/AI-NVIDIA%20NIM-76B900?style=for-the-badge&logo=nvidia&logoColor=white" />
  <img alt="UI" src="https://img.shields.io/badge/UI-tkinter%20%2B%20pystray-DB2777?style=for-the-badge" />
</p>
<p>
  <img alt="No assets" src="https://img.shields.io/badge/Art-drawn%20in%20code-F472B6?style=flat-square" />
  <img alt="Privacy" src="https://img.shields.io/badge/Logs-self--deleting-4F46E5?style=flat-square" />
  <img alt="PRs welcome" src="https://img.shields.io/badge/PRs-welcome-22C55E?style=flat-square" />
  <img alt="Made with love" src="https://img.shields.io/badge/Made%20with-%E2%99%A5%20%26%20%F0%9F%90%BE-DB2777?style=flat-square" />
</p>

<h3>🐾 &nbsp;<i>Watches quietly · writes an AI summary · emails it to you · then deletes every log it kept.</i>&nbsp; 🐾</h3>

<p><b>Your workday history lives in your inbox — not on your disk.</b></p>

<a href="#-quick-start"><b>Quick Start</b></a> &nbsp;•&nbsp;
<a href="#-see-it-in-action"><b>Demo</b></a> &nbsp;•&nbsp;
<a href="#-what-it-does"><b>Features</b></a> &nbsp;•&nbsp;
<a href="#-what-lands-in-your-inbox"><b>The Report</b></a> &nbsp;•&nbsp;
<a href="#-privacy-by-design"><b>Privacy</b></a> &nbsp;•&nbsp;
<a href="#-tech-stack"><b>Tech</b></a>

</div>

<br/>

---

## 💡 The idea

Time-trackers feel like surveillance and end up as another dashboard you never open. **Desk Cat** flips that around: it's a tiny, blushing cat that lives above your taskbar, quietly notices what you worked on, and every evening mails you a beautiful one-page PDF of your day — *then wipes its own memory clean.* No dashboards, no data hoarding, no guilt.

<div align="center">

> **"It's a productivity tracker that you'll actually find adorable."**

</div>

<br/>

## 👀 See it in action

<div align="center">

<img src="assets/pet-demo.svg" alt="Animated preview: the Desk Cat pet sitting above the Windows taskbar, blinking and flicking its tail" width="720" />

<sub><i>The desktop pet sits above your taskbar — blinking, flicking its tail, and greeting you by name. Click it for the report menu; it dozes off (Zzz…) when you step away.</i></sub>

</div>

<br/>

<table>
<tr>
<td width="50%" valign="top" align="center">

**🟣 Watching** &nbsp;·&nbsp; **⚪ Paused**

<img src="assets/tray-icon.png" alt="Desk Cat tray icon — watching" width="96" />
&nbsp;&nbsp;&nbsp;
<img src="assets/tray-icon-paused.png" alt="Desk Cat tray icon — paused" width="96" />

<sub><i>The real tray icon, <b>drawn in code</b> (no image files). Indigo while watching, gray and asleep when paused.</i></sub>

</td>
<td width="50%" valign="top" align="center">

**🐱 The mascot, in 3D**

<img src="assets/character-3d.svg" alt="3D-style portrait of the Desk Cat mascot" width="190" />

<sub><i>Same cat, every pixel a vector — gradients, rim light & blinking eyes.</i></sub>

</td>
</tr>
</table>

<br/>

## ✨ What it does

<table>
<tr>
<td width="50%" valign="top">

### 🐱 An animated desktop pet
A hand-drawn cat sits above your taskbar. It **blinks**, **flicks its tail**, and shows **blushing cheeks** while you work — then curls up and snoozes (`Zzz…`) the moment you go idle.

</td>
<td width="50%" valign="top">

### 📊 A daily report, emailed at 18:00
A clean PDF with your **active time**, **where your time went** (per-app bars), an **hourly timeline**, a **focus score**, and a friendly **AI-written summary** of what you got done.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 💡 It surfaces your ideas
It reads the notes you type and turns them into to-dos. Type *"make an app for calculator"* → your report notes *"Wants to build a calculator app."*

</td>
<td width="50%" valign="top">

### 🧹 It cleans up after itself
Once the email is **confirmed sent**, every activity log and the local PDF are **deleted automatically**. If the email fails, nothing is lost — tomorrow's report just covers both days.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### ⏱️ Reports on demand
**Click the cat** for a cute menu — pick *1h / 2h / 4h / today*, then **open the PDF** or **email it to yourself**. The tray menu has the same shortcuts.

</td>
<td width="50%" valign="top">

### ⏸️ Pause & hide anytime
One click in the tray pauses watching (the cat turns gray). Type <kbd>CATHIDE</kbd> to hide the pet, <kbd>CATOPEN</kbd> to bring it back — works from any window.

</td>
</tr>
</table>

<br/>

## 📨 What lands in your inbox

Every report is generated locally with `fpdf2` — **no image assets, every pixel drawn in code** — then emailed as a PDF. Here's a real one (demo data):

<div align="center">

<img src="assets/report-preview.png" alt="A real Desk Cat daily PDF report: header with focus ring, stat cards, hourly graph, donut chart, AI summary and coaching tips" width="640" />

</div>

| Section | What's inside |
|---|---|
| 🗂️ **Header band** | Active minutes, focus ring, date & your name |
| 📇 **Stat cards** | Active time · focus score · app switches · apps used |
| 📈 **Hourly timeline** | Minutes of activity per hour (peak hour in pink) |
| 🍩 **Where your time went** | Donut chart + ranked per-app bars |
| 🧠 **AI summary** | 10–15 bullets blending *what you did* + *what you wrote* |
| 🐾 **3 coaching tips** | Specific, grounded in your real numbers — from your Cat Coach |

<br/>

## 🔒 Privacy by design

<div align="center">

| ✅ Desk Cat **does** | ❌ Desk Cat **never** |
|---|---|
| Reads window **titles** + notes you type | Stores raw keystrokes |
| Keeps everything **on your own PC** | Sends data anywhere but **your** inbox |
| **Skips** password / login / banking screens | Captures on sensitive windows |
| Records **nothing** while you're idle | Watches when you're away |
| **Auto-deletes** all logs after each email | Lets your history pile up on disk |

</div>

> The AI is also explicitly instructed to ignore anything that looks like a password, key, or card number — even if one slips through. Sensitive windows are matched on titles like `password`, `sign in`, `bank`, `payment`, `authenticator`, and more.

<br/>

## 🏗️ How it works

```text
        ┌──────────────┐   every 30s    ┌────────────┐
        │   Watcher    │ ─────────────► │            │
        │ window titles│                │            │
        ├──────────────┤   on the fly   │   SQLite   │
        │  KeyWatch    │ ─────────────► │  (local)   │
        │ typed notes  │                │            │
        └──────────────┘                └─────┬──────┘
                                              │  at 18:00
                                              ▼
   ┌────────┐   on success    ┌────────────┐   ┌────────────┐
   │ 🧹 wipe │ ◄────────────── │  PDF build │ ◄ │ AI summary │
   │  logs  │                 │  (fpdf2)   │   │ (NVIDIA)   │
   └────────┘                 └─────┬──────┘   └────────────┘
                                    │  Gmail SSL
                                    ▼
                              ┌──────────────┐
                              │ 📬 Your inbox │
                              └──────────────┘
```

Three daemon threads + the tray on the main thread: **Watcher** (samples the active window), **Scheduler** (fires the daily job), **Desktop Pet** (its own tkinter loop so it never blocks anything), and **KeyWatch** (a `pynput` listener for notes + magic words).

<br/>

## 🚀 Quick Start

### Option A — just download the app *(no Python needed)*

1. Grab **`DeskCat.exe`** from the [latest release](../../releases/latest) and double-click it.
2. A friendly setup window asks for three things:
   - a free **NVIDIA API key** → [build.nvidia.com](https://build.nvidia.com)
   - your **Gmail address**
   - a Gmail **App Password** ([how to make one](https://myaccount.google.com/apppasswords)) — *not* your normal password
3. 🎉 The cat appears above your taskbar. Your first report lands this evening.

> ⚠️ Windows SmartScreen may flag the unsigned exe — click **More info → Run anyway**. All settings and data live in `%APPDATA%\Desk Cat`.

### Option B — run from source

```bash
# 1. Install (Python 3.11+)
pip install -r requirements.txt

# 2. Configure  (or just run it — the same setup window appears)
cp .env.example .env        # then fill in your keys

# 3. Run
python main.py
```

<details>
<summary><b>🔨 Build the .exe yourself</b></summary>

```bash
pip install pyinstaller
python build_exe.py     # → dist/DeskCat.exe   (single file, no console)
```
</details>

<br/>

## ⚙️ Configuration

All settings live in a `.env` file (copy from [`.env.example`](.env.example)):

| Key | What it does | Default |
|---|---|---|
| `NVIDIA_API_KEY` | Free key from [build.nvidia.com](https://build.nvidia.com) | — *(required)* |
| `MODEL_NAME` | Which NIM model writes your summary | `meta/llama-3.1-8b-instruct` |
| `EMAIL_ADDRESS` | Gmail you send **from** | — *(required)* |
| `EMAIL_APP_PASSWORD` | Gmail **App Password** (16 letters) | — *(required)* |
| `RECIPIENT_EMAIL` | Who gets the report | same as sender |
| `SUMMARY_TIME` | When the daily report fires | `18:00` |
| `SAMPLE_INTERVAL` | Seconds between window samples | `30` |
| `IDLE_THRESHOLD` | Seconds of no input before "asleep" | `180` |

<br/>

## 🎮 Cheat sheet

| Do this | And… |
|---|---|
| **Click** the cat | Open the report menu |
| **Drag** the cat | Move it anywhere |
| **Right-click** the cat | Hide it (tray keeps running) |
| Type <kbd>CATHIDE</kbd> | Hide the pet from any window |
| Type <kbd>CATOPEN</kbd> | Bring the cat back |
| Tray → **Pause** | Stop recording (cat turns gray) |

<br/>

## 🧰 Tech stack

| Layer | Built with |
|---|---|
| 👀 Activity watching | `pywin32` + `psutil` + Win32 idle detection |
| ⌨️ Note capture | `pynput` keyboard listener (sensitive-screen aware) |
| 🗄️ Storage | `sqlite3` (standard library) |
| 🧠 AI summaries | **NVIDIA NIM** API via the `openai` client |
| 📄 PDF design | `fpdf2` — header, stat cards & bars all drawn in code |
| 📧 Email | `smtplib` (stdlib) over Gmail SSL |
| 🔔 Tray icon | `pystray` + Pillow — **icon drawn at runtime, zero image files** |
| 🐱 Desktop pet | `tkinter` transparent, always-on-top canvas |
| ⏰ Scheduling | `schedule` |

<br/>

## 🗺️ Roadmap

- [ ] 🦙 Local "privacy mode" via Ollama (no cloud at all)
- [ ] 📅 Weekly roll-up report (themes & progress across days)
- [ ] 🔧 Git-aware summaries (what you actually committed)
- [ ] 🎨 Cat skins & color themes

<br/>

---

<div align="center">

<img src="assets/tray-icon.png" alt="Desk Cat" width="60" />

**Built with 🐍 Python, a lot of `tkinter` love, and one very sleepy cat.**

<sub>Made by <a href="https://github.com/tarunmehrda">@tarunmehrda</a> · If Desk Cat made your day a little cuter, drop it a ⭐</sub>

<br/><br/>

<i>🐾 meow 🐾</i>

</div>
