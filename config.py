"""Central configuration loader for the YouTube AI Agent."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# --- Paths ----------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", str(BASE_DIR / "output")))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# --- LLM (OpenRouter) -----------------------------------------------------
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.1-8b-instruct:free")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# --- Pexels ---------------------------------------------------------------
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "")
PEXELS_VIDEO_URL = "https://api.pexels.com/videos/search"

# --- Text to Speech -------------------------------------------------------
TTS_PROVIDER = os.getenv("TTS_PROVIDER", "edge").lower()
EDGE_TTS_VOICE = os.getenv("EDGE_TTS_VOICE", "en-US-ChristopherNeural")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "pFZP5JQG7iQjIQuC4Bku")

# --- Thumbnail ------------------------------------------------------------
THUMB_IMAGE_PROVIDER = os.getenv("THUMB_IMAGE_PROVIDER", "pollinations").lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# --- YouTube --------------------------------------------------------------
GOOGLE_CLIENT_SECRETS_FILE = os.getenv(
    "GOOGLE_CLIENT_SECRETS_FILE", str(BASE_DIR / "client_secret.json")
)
YOUTUBE_TOKEN_FILE = os.getenv("YOUTUBE_TOKEN_FILE", str(BASE_DIR / "token.json"))
YOUTUBE_PRIVACY = os.getenv("YOUTUBE_PRIVACY", "private")

YOUTUBE_SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def missing_required() -> list[str]:
    """Return a list of human-readable messages for missing required config."""
    issues: list[str] = []
    if not OPENROUTER_API_KEY:
        issues.append("OPENROUTER_API_KEY is not set (needed for script/title/description).")
    if not PEXELS_API_KEY:
        issues.append("PEXELS_API_KEY is not set (needed for stock footage).")
    if TTS_PROVIDER == "elevenlabs" and not ELEVENLABS_API_KEY:
        issues.append("ELEVENLABS_API_KEY is not set but TTS_PROVIDER=elevenlabs.")
    if THUMB_IMAGE_PROVIDER == "openai" and not OPENAI_API_KEY:
        issues.append("OPENAI_API_KEY is not set but THUMB_IMAGE_PROVIDER=openai.")
    if not Path(GOOGLE_CLIENT_SECRETS_FILE).exists():
        issues.append(
            f"Google OAuth client file not found: {GOOGLE_CLIENT_SECRETS_FILE} "
            "(needed for YouTube upload)."
        )
    return issues
