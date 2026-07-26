# 📺 End-to-End YouTube Automation AI Agent 🚀

A self-contained **Python** AI agent that turns a single topic into a complete,
upload-ready YouTube video — fully automated from idea to upload:

```
topic ─► script ─► voiceover ─► stock footage ─► edited video
        ─► title / description / tags ─► thumbnail ─► UPLOAD to YouTube
```

Every step is modular, so you can swap providers (LLM, voices, image models)
freely. **See [`API_REQUIREMENTS.md`](API_REQUIREMENTS.md) for the full list of
APIs you need.**

---

## ✨ What it does

Given one topic, the agent will:
1. **Write a script** (OpenRouter LLM) — one clean, voiceover-ready paragraph.
2. **Generate a voiceover** — free **Edge-TTS** by default (no key), or ElevenLabs.
3. **Fetch royalty-free B-roll** from **Pexels** matched to the topic.
4. **Edit the video** — cut clips to the narration, burn-in captions, render MP4 (MoviePy + ffmpeg).
5. **Write SEO metadata** — clickable **title**, **description**, and **tags**.
6. **Design a thumbnail** — AI background image + bold caption overlay (1280×720).
7. **Upload to YouTube** — via YouTube Data API v3 + OAuth, and set the thumbnail.

---

## 🔑 Required APIs (summary)

| Service | Purpose | Free? | Key? |
|---|---|---|---|
| **OpenRouter** | script, title, description, tags | free tier | ✅ |
| **Pexels** | stock footage | ✅ free | ✅ |
| **Edge-TTS** | voiceover | ✅ free | ❌ |
| **Pollinations.ai** | thumbnail art | ✅ free | ❌ |
| **YouTube Data API v3 + Google OAuth** | upload | ✅ free (quota) | ✅ OAuth JSON |
| *(optional)* ElevenLabs / OpenAI DALL-E | premium voice / art | paid | ✅ |

Plus **ffmpeg** installed on your machine. Full details, links and setup steps
in [`API_REQUIREMENTS.md`](API_REQUIREMENTS.md).

---

## 🚀 Quick Start

```bash
# 1. Install system dependency
sudo apt install ffmpeg        # macOS: brew install ffmpeg | win: winget install ffmpeg

# 2. Install Python dependencies
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 3. Configure your keys
cp .env.example .env
# edit .env: add OPENROUTER_API_KEY, PEXELS_API_KEY, and drop in client_secret.json

# 4. Verify configuration
python main.py --check "test"

# 5. Make & upload a video!
python main.py "5 habits of highly successful people"
```

### Useful flags
```bash
# Build the video locally WITHOUT uploading
python main.py "The history of coffee" --no-upload

# Vertical footage for YouTube Shorts, using 6 clips
python main.py "Morning routine tips" --clips 6 --orientation portrait --no-upload
```

Each run creates a timestamped folder under `output/` containing the script,
voiceover, clips, `final_video.mp4`, and `thumbnail.jpg`.

---

## 🗂️ Project structure

```
.
├── main.py                 # CLI entry point
├── config.py               # loads .env + validates required keys
├── requirements.txt
├── .env.example            # copy to .env and fill in
├── API_REQUIREMENTS.md     # full list of required APIs & setup
└── agent/
    ├── pipeline.py         # orchestrates the whole flow
    ├── llm.py              # OpenRouter: script / title / description / tags
    ├── pexels.py           # Pexels: search + download stock footage
    ├── tts.py              # Edge-TTS (free) / ElevenLabs voiceover
    ├── video.py            # MoviePy composition (works on v1.x and v2.x)
    ├── thumbnail.py        # AI image + Pillow text overlay
    └── youtube_upload.py   # YouTube Data API v3 + OAuth upload
```

---

## 🔧 Setup deep-dives

### Google / YouTube OAuth (one-time)
1. https://console.cloud.google.com/ → create a project.
2. Enable **YouTube Data API v3**.
3. Configure the **OAuth consent screen** (External) and add yourself as a test user.
4. **Credentials → Create → OAuth client ID → Desktop app** → download JSON.
5. Save it as `client_secret.json` in this folder.
6. First upload opens a browser to authorize; the token is cached in `token.json`.

> Custom thumbnails need a **phone-verified** YouTube channel; otherwise the
> upload still succeeds and the thumbnail step is skipped with a warning.

### Upgrading quality (optional)
- **Voice:** set `TTS_PROVIDER=elevenlabs` + your key/voice ID.
- **Thumbnail art:** set `THUMB_IMAGE_PROVIDER=openai` + `OPENAI_API_KEY`.
- **Smarter writing:** set `OPENROUTER_MODEL` to a stronger model.

---

## 🧠 How it differs from the Make.com version
This repo originally shipped a **Make.com no-code blueprint**
(`Youtube Video.blueprint.json`) and is kept for reference. The Python agent
above is a **standalone, code-first** implementation of the same idea — no
Make.com subscription required, fully customizable, and runnable locally or on
a server/cron for scheduled uploads.

---

📽️ Original walkthrough video: https://youtu.be/hvD4vOHZkiQ

**If this helps you — Like, Share, and Subscribe!** 💙✨
