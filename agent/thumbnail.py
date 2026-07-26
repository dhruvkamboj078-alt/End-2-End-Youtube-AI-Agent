"""Thumbnail generator.

Creates a 1280x720 YouTube thumbnail by combining an AI-generated background
image with a bold text overlay.

Background image providers:
  - pollinations (FREE, no key)  -> https://pollinations.ai
  - openai (DALL-E, paid key)
If no image can be fetched, a styled gradient fallback is drawn locally.
"""
from __future__ import annotations

import io
import requests
from PIL import Image, ImageDraw, ImageFont

import config

THUMB_SIZE = (1280, 720)


def generate_thumbnail(prompt: str, overlay_text: str, dest_path: str) -> str:
    """Build the thumbnail and save it to `dest_path` (jpg/png)."""
    bg = _fetch_background(prompt)
    if bg is None:
        bg = _gradient_fallback()

    bg = bg.convert("RGB").resize(THUMB_SIZE)
    _draw_overlay(bg, overlay_text)
    bg.save(dest_path, quality=95)
    return dest_path


def _fetch_background(prompt: str) -> Image.Image | None:
    try:
        if config.THUMB_IMAGE_PROVIDER == "openai" and config.OPENAI_API_KEY:
            return _openai_image(prompt)
        return _pollinations_image(prompt)
    except Exception as exc:  # noqa: BLE001 - fall back gracefully
        print(f"[thumbnail] image provider failed ({exc}); using gradient fallback")
        return None


def _pollinations_image(prompt: str) -> Image.Image:
    url = (
        "https://image.pollinations.ai/prompt/"
        f"{requests.utils.quote(prompt)}?width=1280&height=720&nologo=true"
    )
    resp = requests.get(url, timeout=180)
    resp.raise_for_status()
    return Image.open(io.BytesIO(resp.content))


def _openai_image(prompt: str) -> Image.Image:
    resp = requests.post(
        "https://api.openai.com/v1/images/generations",
        headers={"Authorization": f"Bearer {config.OPENAI_API_KEY}"},
        json={
            "model": "dall-e-3",
            "prompt": prompt,
            "n": 1,
            "size": "1792x1024",
        },
        timeout=180,
    )
    resp.raise_for_status()
    image_url = resp.json()["data"][0]["url"]
    img = requests.get(image_url, timeout=180)
    img.raise_for_status()
    return Image.open(io.BytesIO(img.content))


def _gradient_fallback() -> Image.Image:
    img = Image.new("RGB", THUMB_SIZE, (15, 23, 42))
    draw = ImageDraw.Draw(img)
    for y in range(THUMB_SIZE[1]):
        shade = int(30 + 60 * (y / THUMB_SIZE[1]))
        draw.line([(0, y), (THUMB_SIZE[0], y)], fill=(shade, shade + 20, shade + 60))
    return img


def _draw_overlay(img: Image.Image, text: str) -> None:
    draw = ImageDraw.Draw(img)
    font = _load_font(size=110)

    # Word-wrap into up to 3 lines.
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), candidate, font=font)
        if bbox[2] - bbox[0] > THUMB_SIZE[0] - 120 and current:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    lines = lines[:3]

    line_height = 130
    total_height = line_height * len(lines)
    y = (THUMB_SIZE[1] - total_height) // 2

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        width = bbox[2] - bbox[0]
        x = (THUMB_SIZE[0] - width) // 2
        # Black stroke for readability, then bold yellow fill.
        draw.text((x, y), line, font=font, fill=(0, 0, 0),
                  stroke_width=8, stroke_fill=(0, 0, 0))
        draw.text((x, y), line, font=font, fill=(255, 214, 0))
        y += line_height


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()
