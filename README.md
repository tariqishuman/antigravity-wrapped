# 🚀 Antigravity Wrapped

> **Spotify Wrapped × Instagram Story (9:16) × Gen Z Swiss-Kinetic Motion UI** — specifically built for **Google Antigravity** users.

Turn your local Antigravity history (`~/.gemini/antigravity`) into a 10-slide interactive vertical story packed with real stats, playful roasting commentary, smooth mesh gradients, kinetic typography, an **Antigravity Wrapped watermark**, and one-click **1080×1920 HD Photo (PNG)** & **Video Reel (WebM)** export.

---

## ✨ Features

- **📱 True 9:16 Instagram Story Experience**: Auto-advancing progress bars, tap left/right, **hold-to-pause** (dims chrome just like IG), swipe gestures, and keyboard (`←` `→` `Space`) navigation.
- **🎨 Swiss-Kinetic Motion UI**: High-contrast condensed display + editorial serif italic + monospace typography, marquee tickers, procedural SVG geometric shapes, Swiss grid, film grain, and animated mesh gradients across 10 unique color worlds.
- **📷 HD Photo Export (`1080×1920 PNG`)**: Export any slide directly from the browser via pure HTML5 Canvas 2D with the **Antigravity • Wrapped** watermark baked in.
- **🎬 HD Video Reel Export (`1080×1920 @ 30fps WebM`)**: Record all 10 animated slides sequentially right in the browser with `MediaRecorder`—no server, no FFmpeg required.
- **🔒 100% Local & Privacy-First**: Pure Python 3 stdlib script (`zero pip dependencies`) that reads only your local `~/.gemini/antigravity` directory. Nothing ever leaves your machine.
- **🔥 Real Metrics Mined**:
  - Total tokens processed (input + cache + output) & novel equivalent
  - Total agent steps, tool calls, subagents spawned & *Mandor-Kuli* ratio
  - Top 5 Projects & Marathon Record sessions
  - 24-hour biological clock chart & sleep-health check (`01:00–06:00`)
  - Day-of-week productivity rhythm
  - Top Tools & AI Model Squad breakdown
  - Vibe Check (`wkwk/lol` count, politeness score, randomest prompts)
  - Personalized **2026 AI Archetype** & shareable Swiss Receipt Card

---

## 📦 Installation as an Antigravity Skill

### Option 1: Clone directly into your global Antigravity skills folder

**Windows (PowerShell):**
```powershell
git clone https://github.com/tariqishuman/antigravity-wrapped.git "$env:USERPROFILE\.gemini\config\skills\antigravity-wrapped"
```

**macOS / Linux:**
```bash
git clone https://github.com/tariqishuman/antigravity-wrapped.git ~/.gemini/config/skills/antigravity-wrapped
```

### Option 2: Run Standalone via Python CLI

```bash
git clone https://github.com/tariqishuman/antigravity-wrapped.git
cd antigravity-wrapped
python scripts/generate_wrapped.py --user "YourName" --output my_wrapped.html
```

Then open `my_wrapped.html` in any modern browser!

---

## 💬 Usage in Antigravity

Once installed as a skill, just ask Antigravity in any chat:

- *"Buatin aku Antigravity Wrapped dong!"*
- *"Make my Antigravity Wrapped 2026"*
- *"Generate my Spotify Wrapped for Antigravity"*

Your agent will automatically crunch your local stats and open your interactive 9:16 Story Wrapped.

---

## 🗂️ Repository Structure

```text
antigravity-wrapped/
├── SKILL.md                      # Antigravity Skill definition & workflow
├── scripts/
│   └── generate_wrapped.py       # Pure Python 3 stdlib local stats miner & HTML builder
├── templates/
│   └── wrapped_template.html     # 9:16 Swiss-Kinetic IG Story UI + 1080x1920 PNG/Video Exporter
├── README.md
└── LICENSE
```

---

## 📄 License

MIT License — feel free to fork, remix, and share your Wrapped!
