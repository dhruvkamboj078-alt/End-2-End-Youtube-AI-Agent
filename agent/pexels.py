"""Pexels stock-footage client. Downloads free HD video clips for a query."""
from __future__ import annotations

import requests

import config


def search_videos(query: str, num_clips: int = 3, orientation: str = "landscape") -> list[str]:
    """Return direct download URLs for stock videos matching `query`."""
    if not config.PEXELS_API_KEY:
        raise RuntimeError("PEXELS_API_KEY is missing. Set it in .env")

    params = {
        "query": query,
        "per_page": max(num_clips, 3),
        "orientation": orientation,   # landscape | portrait | square
        "size": "medium",
    }
    resp = requests.get(
        config.PEXELS_VIDEO_URL,
        headers={"Authorization": config.PEXELS_API_KEY},
        params=params,
        timeout=60,
    )
    resp.raise_for_status()
    videos = resp.json().get("videos", [])

    urls: list[str] = []
    for video in videos:
        files = video.get("video_files", [])
        # Prefer an HD mp4 around 1280x720, fall back to whatever is available.
        chosen = None
        for f in files:
            if f.get("file_type") == "video/mp4" and 600 <= (f.get("height") or 0) <= 720:
                chosen = f
                break
        if chosen is None and files:
            chosen = files[0]
        if chosen and chosen.get("link"):
            urls.append(chosen["link"])
        if len(urls) >= num_clips:
            break
    return urls


def download_video(url: str, dest_path: str) -> str:
    """Stream-download a video file to `dest_path` and return the path."""
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(dest_path, "wb") as fh:
            for chunk in r.iter_content(chunk_size=1024 * 256):
                if chunk:
                    fh.write(chunk)
    return dest_path
