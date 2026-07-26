"""Text-to-speech: turns the script into a voiceover MP3.

Default provider is Edge-TTS (Microsoft), which is FREE and needs no API key.
Set TTS_PROVIDER=elevenlabs in .env for higher-quality paid voices.
"""
from __future__ import annotations

import asyncio
import requests

import config


def synthesize(text: str, dest_path: str) -> str:
    """Generate a voiceover for `text` and save it to `dest_path` (mp3)."""
    if config.TTS_PROVIDER == "elevenlabs":
        return _elevenlabs(text, dest_path)
    return _edge_tts(text, dest_path)


def _edge_tts(text: str, dest_path: str) -> str:
    import edge_tts  # imported lazily so the dependency is optional at runtime

    async def _run() -> None:
        communicate = edge_tts.Communicate(text, config.EDGE_TTS_VOICE)
        await communicate.save(dest_path)

    asyncio.run(_run())
    return dest_path


def _elevenlabs(text: str, dest_path: str) -> str:
    if not config.ELEVENLABS_API_KEY:
        raise RuntimeError("ELEVENLABS_API_KEY is missing but TTS_PROVIDER=elevenlabs")

    url = (
        "https://api.elevenlabs.io/v1/text-to-speech/"
        f"{config.ELEVENLABS_VOICE_ID}"
    )
    resp = requests.post(
        url,
        headers={
            "xi-api-key": config.ELEVENLABS_API_KEY,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        json={
            "text": text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
        },
        timeout=120,
    )
    resp.raise_for_status()
    with open(dest_path, "wb") as fh:
        fh.write(resp.content)
    return dest_path
