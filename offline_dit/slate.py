"""Slate frames: grab the first seconds of a clip as stills the local model (or OCR) can read."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from .config import Config
from .state import DayState


def extract_slate_frames(clip_id: str, cfg: Config, state: DayState, seconds: float = 4.0, count: int = 4) -> dict:
    c = state.clips.get(clip_id)
    if not c:
        raise ValueError(f"Unknown clip {clip_id}")
    out = cfg.day_dir / "slates" / clip_id.replace("/", "_")
    out.mkdir(parents=True, exist_ok=True)
    fps = count / seconds
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", str(seconds), "-i", c["primary_path"],
                    "-vf", f"fps={fps},scale=1280:-2", "-q:v", "3", str(out / "slate_%02d.jpg")], check=True)
    frames = sorted(str(p) for p in out.glob("slate_*.jpg"))
    text = ""
    if shutil.which("tesseract") and frames:  # optional local OCR fallback
        r = subprocess.run(["tesseract", frames[len(frames) // 2], "-", "--psm", "11"], capture_output=True, text=True)
        text = r.stdout.strip()
    c["slate_frames"] = frames
    state.save()
    return {"clip": clip_id, "frames": frames, "ocr_text": text,
            "hint": "Read roll, scene and take from the slate, then call assign_clips. Rename only copies, never originals."}
