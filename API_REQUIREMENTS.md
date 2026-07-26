# 🔑 APIs Required by the YouTube AI Agent

This agent turns a single topic into a finished YouTube video (script →
voiceover → footage → edit → title/description/tags → thumbnail → upload).
Below is **every API/service it uses**, what it's for, whether it's free, and
where to get the key.

| # | Service / API | Purpose in the pipeline | Free? | Key needed? | Where to get it |
|---|---------------|-------------------------|-------|-------------|-----------------|
| 1 | **OpenRouter API** | LLM that writes the script, title, description, tags & thumbnail idea | Free tier available | ✅ Yes | https://openrouter.ai/keys |
| 2 | **Pexels API** | Free HD stock video clips used as B-roll | ✅ Free | ✅ Yes | https://www.pexels.com/api/ |
| 3 | **Text-to-Speech** | Turns the script into a voiceover | ✅ Free (Edge-TTS) | ❌ No (Edge) | Built-in (Microsoft Edge voices) |
| 3b | **ElevenLabs API** *(optional)* | Higher-quality premium voices | Paid | ✅ Yes | https://elevenlabs.io/ |
| 4 | **Pollinations.ai** *(default thumbnail art)* | Generates the thumbnail background image | ✅ Free | ❌ No | https://pollinations.ai |
| 4b | **OpenAI DALL-E** *(optional)* | Higher-quality thumbnail art | Paid | ✅ Yes | https://platform.openai.com/ |
| 5 | **YouTube Data API v3** + **Google OAuth2** | Uploads the video & thumbnail to your channel | ✅ Free (quota-limited) | ✅ OAuth client JSON | https://console.cloud.google.com/ |

> **Minimum to run end-to-end:** OpenRouter (#1) + Pexels (#2) + Google/YouTube
> OAuth (#5). Voiceover (#3) and thumbnail art (#4) work out-of-the-box with
> **free, key-less** defaults.

---

## 1️⃣ OpenRouter (LLM) — `OPENROUTER_API_KEY`
Powers all the "thinking": the narration script, the clickable title, the SEO
description, tags, and the thumbnail concept. Any chat model works.
- Free model default: `meta-llama/llama-3.1-8b-instruct:free`
- Set `OPENROUTER_MODEL` in `.env` to use a stronger model.

## 2️⃣ Pexels (Stock Footage) — `PEXELS_API_KEY`
Provides royalty-free video clips matched to your topic. The agent downloads
HD clips and cuts them to the voiceover length. Completely free with a key.

## 3️⃣ Text-to-Speech (Voiceover)
- **Default = Edge-TTS** (`TTS_PROVIDER=edge`): free, **no API key**, many
  natural Microsoft voices. Change voice with `EDGE_TTS_VOICE`
  (e.g. `en-US-ChristopherNeural`, `en-GB-SoniaNeural`).
- **Optional = ElevenLabs** (`TTS_PROVIDER=elevenlabs`): premium voices, needs
  `ELEVENLABS_API_KEY` + `ELEVENLABS_VOICE_ID`.

## 4️⃣ Thumbnail Art
- **Default = Pollinations.ai** (`THUMB_IMAGE_PROVIDER=pollinations`): free,
  **no key**. The agent overlays bold caption text with Pillow.
- **Optional = OpenAI DALL-E 3** (`THUMB_IMAGE_PROVIDER=openai`): needs
  `OPENAI_API_KEY`.
- If image generation fails, a styled local gradient is used automatically.

## 5️⃣ YouTube Data API v3 + Google OAuth2 (Upload)
This is the only multi-step setup. One-time:
1. Go to https://console.cloud.google.com/ → create (or pick) a project.
2. **APIs & Services → Library** → enable **"YouTube Data API v3"**.
3. **APIs & Services → OAuth consent screen** → configure (External is fine);
   add your Google account as a **test user**.
4. **APIs & Services → Credentials → Create credentials → OAuth client ID** →
   choose **Desktop app** → download the JSON.
5. Save it in the repo as **`client_secret.json`** (see `.env.example`).
6. First run opens a browser to authorize; the token is cached in `token.json`
   so future uploads are automatic.

> ⚠️ **Custom thumbnails** require your YouTube channel to be
> **phone-verified**; otherwise the upload still works but the thumbnail step
> is skipped with a warning.

---

## 🧩 One more thing (not an API): `ffmpeg`
MoviePy renders the MP4 using **ffmpeg**, which must be installed on the
machine:
- **Ubuntu/Debian:** `sudo apt install ffmpeg`
- **macOS:** `brew install ffmpeg`
- **Windows:** `winget install ffmpeg` (or download from ffmpeg.org)

---

## ✅ Quick checklist
- [ ] `OPENROUTER_API_KEY` set
- [ ] `PEXELS_API_KEY` set
- [ ] `ffmpeg` installed
- [ ] `client_secret.json` downloaded (YouTube upload)
- [ ] (optional) ElevenLabs / OpenAI keys for premium voice & art
- [ ] Run `python main.py --check "test"` → should print "All required configuration looks good."
