"""End-to-end pipeline: topic -> finished, uploaded YouTube video."""
from __future__ import annotations

import re
import time
from pathlib import Path

import config
from agent import llm, pexels, thumbnail, tts, video, youtube_upload


def _slug(text: str, max_len: int = 40) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:max_len] or "video"


def run(topic: str, num_clips: int = 4, orientation: str = "landscape",
        upload: bool = True) -> dict:
    """Run the full pipeline for a `topic`. Returns a result summary dict."""
    stamp = time.strftime("%Y%m%d-%H%M%S")
    job_dir = config.OUTPUT_DIR / f"{stamp}-{_slug(topic)}"
    job_dir.mkdir(parents=True, exist_ok=True)
    print(f"[pipeline] working dir: {job_dir}")

    # 1. Script -----------------------------------------------------------
    print("[pipeline] 1/6 generating script...")
    script = llm.generate_script(topic)
    (job_dir / "script.txt").write_text(script, encoding="utf-8")
    print(f"          script: {script[:120]}...")

    # 2. Metadata (title / description / tags / thumbnail concept) --------
    print("[pipeline] 2/6 generating metadata (title, description, tags)...")
    meta = llm.generate_metadata(topic, script)
    thumb_text = llm.generate_thumbnail_text(topic)
    print(f"          title: {meta['title']}")

    # 3. Voiceover --------------------------------------------------------
    print("[pipeline] 3/6 generating voiceover...")
    voiceover_path = str(job_dir / "voiceover.mp3")
    tts.synthesize(script, voiceover_path)

    # 4. Stock footage ----------------------------------------------------
    print("[pipeline] 4/6 fetching stock footage from Pexels...")
    urls = pexels.search_videos(topic, num_clips=num_clips, orientation=orientation)
    clip_paths: list[str] = []
    for i, url in enumerate(urls):
        dest = str(job_dir / f"clip_{i}.mp4")
        try:
            pexels.download_video(url, dest)
            clip_paths.append(dest)
        except Exception as exc:  # noqa: BLE001
            print(f"          clip {i} failed: {exc}")
    print(f"          downloaded {len(clip_paths)} clips")

    # 5. Compose video + thumbnail ---------------------------------------
    print("[pipeline] 5/6 composing final video...")
    caption_lines = [s.strip() for s in script.split(".") if s.strip()]
    video_path = str(job_dir / "final_video.mp4")
    video.compose_video(clip_paths, voiceover_path, caption_lines, video_path)

    print("[pipeline]       generating thumbnail...")
    thumb_path = str(job_dir / "thumbnail.jpg")
    thumbnail.generate_thumbnail(meta["thumbnail_prompt"], thumb_text, thumb_path)

    # 6. Upload -----------------------------------------------------------
    result = {
        "topic": topic,
        "title": meta["title"],
        "description": meta["description"],
        "tags": meta["tags"],
        "video_path": video_path,
        "thumbnail_path": thumb_path,
        "job_dir": str(job_dir),
    }

    if upload:
        print("[pipeline] 6/6 uploading to YouTube...")
        video_id = youtube_upload.upload_video(
            video_path=video_path,
            title=meta["title"],
            description=meta["description"],
            tags=meta["tags"],
            thumbnail_path=thumb_path,
        )
        result["video_id"] = video_id
        result["url"] = f"https://youtu.be/{video_id}"
    else:
        print("[pipeline] 6/6 upload skipped (--no-upload)")

    print("[pipeline] DONE ✅")
    return result
