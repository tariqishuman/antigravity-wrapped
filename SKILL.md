---
name: antigravity-wrapped
description: >-
  Generate a personalized, Spotify Wrapped & Instagram Story style 9:16 interactive
  summary ("Antigravity Wrapped") from the user's local Antigravity history
  (~/.gemini/antigravity). Features Swiss-Kinetic typography, smooth mesh gradients,
  Gen Z roasting commentary, Antigravity watermark, and built-in 1080x1920 HD PNG
  photo & WebM video reel export. Use whenever the user asks for their Antigravity
  Wrapped, Spotify Wrapped for Antigravity, coding stats recap, or year-in-review.
---

# Antigravity Wrapped Skill

Generate a 100% local, privacy-first **9:16 Instagram Story × Swiss-Kinetic Motion UI** recap of the user's Antigravity usage—complete with animated mesh gradients, real stats from their local transcripts & database, playful Gen Z roasting commentary, an Antigravity Wrapped watermark, and built-in **1080×1920 HD PNG & Video Reel export**.

## Privacy Rules

- **100% Local**: Only read the user's local Antigravity data directory (`~/.gemini/antigravity` or `<appDataDir>`). Never send transcripts or stats to external servers.
- **No Secrets**: Never include API keys, tokens, passwords, or private credentials in the generated Wrapped or fun prompts list.

## Workflow

### Step 1: Run the Local Analytics & Generator Script

Run `scripts/generate_wrapped.py` (pure Python 3 stdlib, zero pip installs required) against the user's Antigravity data directory:

```bash
python "<skill_dir>/scripts/generate_wrapped.py" \
  --user "<User Display Name>" \
  --exclude-conv "<current_conversation_id>" \
  --stats-json "<artifact_dir>/scratch/wrapped_stats.json" \
  --output "<artifact_dir>/scratch/wrapped_generated.html"
```

- On Windows, `<appDataDir>` defaults to `C:\Users\<USER>\.gemini\antigravity`.
- On macOS/Linux, it defaults to `~/.gemini/antigravity`.
- You can override it with `--data-dir <path>` if needed.

### Step 2: Personalize the Roasts & Fun Prompts (Recommended!)

Read `<artifact_dir>/scratch/wrapped_stats.json` to inspect the user's real numbers, top projects, peak hours, and funniest real prompts.

Optionally customize `mantra`, `mantraSub`, `funPrompts`, and `archetype` inside the generated HTML's `window.WRAPPED_DATA` payload so the humor feels razor-sharp, personal, and matches the user's language (Indonesian Gen Z or English Gen Z).

### Step 3: Present as a User-Facing Artifact

Save the final self-contained HTML file directly into the conversation's artifact directory (e.g. `<artifact_dir>/antigravity_wrapped.html`) using your native file-creation tool (`write_file`) with:

- `UserFacing: true`
- `RequestFeedback: false`

Point the user to the clickable artifact link in your response and mention:
- **IG Story Controls**: Auto-advancing 10-slide deck, tap left/right to navigate, hold to pause, swipe or use `←` / `→` / `Space`.
- **HD Export**: Built-in **📷 Foto (1080×1920 PNG)** for any slide and **🎬 Video (1080×1920 WebM Reel)** for all 10 slides, complete with the **Antigravity • Wrapped** watermark.
- **Share Text**: One-click copyable text summary.
