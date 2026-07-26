"""LLM helper: talks to OpenRouter to generate the script, title, description,
tags and a thumbnail concept from a single topic idea."""
from __future__ import annotations

import json
import re
import requests

import config


def _chat(messages: list[dict], temperature: float = 0.7) -> str:
    """Send a chat completion request to OpenRouter and return the text."""
    if not config.OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is missing. Set it in .env")

    resp = requests.post(
        config.OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/End-2-End-Youtube-AI-Agent",
            "X-Title": "YouTube AI Agent",
        },
        json={
            "model": config.OPENROUTER_MODEL,
            "messages": messages,
            "temperature": temperature,
        },
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"].strip()


def generate_script(topic: str, num_lines: int = 6) -> str:
    """Generate a narration script as ONE continuous line (full stops only).

    A single line keeps TTS + video timing predictable and avoids the classic
    Make.com 422 'Extra data' JSON error.
    """
    system = (
        "You are a professional YouTube script writer. Write an engaging, "
        "conversational narration script. Use ONLY full stops (.), NO new lines, "
        "NO bullet points. The entire script must be ONE continuous line of text "
        "made of complete sentences."
    )
    user = (
        f"Write a narration script of about {num_lines} sentences about: {topic}. "
        "Keep it punchy, interesting and suitable for a voiceover. Remember: ONE "
        "single line, sentences separated only by full stops."
    )
    script = _chat([{"role": "system", "content": system},
                    {"role": "user", "content": user}])
    # Collapse any accidental newlines into spaces.
    return re.sub(r"\s+", " ", script).strip()


def generate_metadata(topic: str, script: str) -> dict:
    """Generate title, description, tags and a thumbnail concept as JSON."""
    system = (
        "You are a YouTube SEO and packaging expert. Respond ONLY with a valid "
        "JSON object, no markdown, no commentary."
    )
    user = (
        f"Topic: {topic}\nScript: {script}\n\n"
        "Return JSON with exactly these keys:\n"
        '{"title": "<clickable title under 70 chars>", '
        '"description": "<3-paragraph SEO description with a hook, value and CTA>", '
        '"tags": ["<up to 12 relevant tags>"], '
        '"thumbnail_prompt": "<short vivid visual description for a thumbnail, no text>"}'
    )
    raw = _chat([{"role": "system", "content": system},
                 {"role": "user", "content": user}], temperature=0.8)

    # Strip ```json fences if the model adds them anyway.
    cleaned = re.sub(r"^```(?:json)?", "", raw.strip()).strip("`").strip()
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        raise RuntimeError(f"Could not parse metadata JSON from model output: {raw}")
    data = json.loads(match.group(0))

    return {
        "title": data.get("title", topic)[:100],
        "description": data.get("description", script),
        "tags": [t for t in data.get("tags", []) if isinstance(t, str)][:12],
        "thumbnail_prompt": data.get("thumbnail_prompt", topic),
    }


def generate_thumbnail_text(topic: str) -> str:
    """Short, punchy overlay text for the thumbnail (2-4 words)."""
    try:
        system = (
            "You write ultra-short YouTube thumbnail text. Reply with ONLY the "
            "text, 2 to 4 words, ALL CAPS, high impact, no quotes, no punctuation."
        )
        text = _chat([{"role": "system", "content": system},
                      {"role": "user", "content": f"Thumbnail text for: {topic}"}],
                     temperature=0.9)
        return re.sub(r"[^A-Za-z0-9 !?]", "", text).strip().upper() or topic.upper()
    except Exception:
        return topic.upper()
