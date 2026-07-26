"""Video composition: stitches stock clips under the voiceover and renders
the final MP4. Uses MoviePy (which shells out to ffmpeg).

Compatible with BOTH MoviePy 1.x (``moviepy.editor``, ``set_*`` methods) and
MoviePy 2.x (top-level imports, ``with_*`` methods) so it works regardless of
which major version is installed.
"""
from __future__ import annotations

import config

# ---------------------------------------------------------------------------
# Version-agnostic imports
# ---------------------------------------------------------------------------
try:  # MoviePy 2.x
    from moviepy import (  # type: ignore
        AudioFileClip,
        ColorClip,
        CompositeVideoClip,
        TextClip,
        VideoFileClip,
        concatenate_videoclips,
    )
    _MOVIEPY2 = True
except Exception:  # MoviePy 1.x
    from moviepy.editor import (  # type: ignore
        AudioFileClip,
        ColorClip,
        CompositeVideoClip,
        TextClip,
        VideoFileClip,
        concatenate_videoclips,
    )
    _MOVIEPY2 = False


TARGET_W, TARGET_H, FPS = 1280, 720, 30


# ---------------------------------------------------------------------------
# Small compatibility shims for the renamed methods in MoviePy 2.x
# ---------------------------------------------------------------------------
def _set_audio(clip, audio):
    return clip.with_audio(audio) if _MOVIEPY2 else clip.set_audio(audio)


def _set_duration(clip, duration):
    return clip.with_duration(duration) if _MOVIEPY2 else clip.set_duration(duration)


def _set_fps(clip, fps):
    return clip.with_fps(fps) if _MOVIEPY2 else clip.set_fps(fps)


def _set_position(clip, pos):
    return clip.with_position(pos) if _MOVIEPY2 else clip.set_position(pos)


def _set_start(clip, start):
    return clip.with_start(start) if _MOVIEPY2 else clip.set_start(start)


def _subclip(clip, start, end):
    return clip.subclipped(start, end) if _MOVIEPY2 else clip.subclip(start, end)


def _resize(clip, **kwargs):
    return clip.resized(**kwargs) if _MOVIEPY2 else clip.resize(**kwargs)


def _crop(clip, **kwargs):
    return clip.cropped(**kwargs) if _MOVIEPY2 else clip.crop(**kwargs)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def compose_video(
    clip_paths: list[str],
    voiceover_path: str,
    caption_lines: list[str],
    dest_path: str,
) -> str:
    """Compose final video from footage clips + voiceover + optional captions."""
    audio = AudioFileClip(voiceover_path)
    total_duration = audio.duration

    if not clip_paths:
        base = ColorClip(size=(TARGET_W, TARGET_H), color=(15, 23, 42))
        base = _set_fps(_set_duration(base, total_duration), FPS)
        video = base
    else:
        per_clip = total_duration / len(clip_paths)
        segments = []
        for path in clip_paths:
            try:
                clip = VideoFileClip(path)
                # Drop any source audio.
                clip = clip.without_audio()
                segments.append(_fit(clip, per_clip))
            except Exception as exc:  # noqa: BLE001 - skip bad clips
                print(f"[video] skipping unusable clip {path}: {exc}")

        if not segments:
            base = ColorClip(size=(TARGET_W, TARGET_H), color=(15, 23, 42))
            video = _set_fps(_set_duration(base, total_duration), FPS)
        else:
            video = concatenate_videoclips(segments, method="compose")
            video = _set_duration(video, total_duration)

    video = _set_audio(video, audio)

    # Optional burned-in captions (evenly spaced across the timeline).
    if caption_lines:
        captions = _make_captions(caption_lines, total_duration)
        if captions:
            video = CompositeVideoClip([video, *captions], size=(TARGET_W, TARGET_H))

    video.write_videofile(
        dest_path,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        threads=4,
        preset="medium",
        logger=None,
    )
    return dest_path


def _fit(clip, duration: float):
    """Resize/crop a clip to 1280x720 and trim/loop it to `duration`."""
    clip = _resize(clip, height=TARGET_H)
    if clip.w < TARGET_W:
        clip = _resize(clip, width=TARGET_W)
    # Center-crop to exact target dimensions.
    clip = _crop(
        clip,
        width=TARGET_W,
        height=TARGET_H,
        x_center=clip.w / 2,
        y_center=clip.h / 2,
    )
    if clip.duration and clip.duration < duration:
        repeats = int(duration // clip.duration) + 1
        clip = concatenate_videoclips([clip] * repeats)
    return _subclip(clip, 0, duration)


def _make_captions(lines: list[str], total_duration: float) -> list:
    clips = []
    each = total_duration / len(lines)
    for i, line in enumerate(lines):
        try:
            txt = _build_text(line)
            txt = _set_position(txt, ("center", TARGET_H - 140))
            txt = _set_duration(_set_start(txt, i * each), each)
            clips.append(txt)
        except Exception as exc:  # noqa: BLE001 - captions are optional
            print(f"[video] caption skipped ({exc})")
    return clips


def _build_text(line: str):
    """Create a TextClip handling the differing signatures across versions."""
    common = dict(color="white", stroke_color="black", stroke_width=2,
                  method="caption", size=(TARGET_W - 160, None))
    if _MOVIEPY2:
        return TextClip(text=line, font_size=42, font=_font_path(), **common)
    return TextClip(line, fontsize=42, font="DejaVu-Sans-Bold", **common)


def _font_path() -> str:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf",
    ]
    import os
    for path in candidates:
        if os.path.exists(path):
            return path
    return candidates[0]
