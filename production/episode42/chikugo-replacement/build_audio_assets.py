#!/usr/bin/env python3
"""Build the draft 30-cue subtitle file and SHA-256 receipt for available narration."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN = HERE / "shots-v1.json"
AUDIO = HERE / "audio"
SRT = HERE / "voiceover-v1.srt"
MANIFEST = AUDIO / "voice-v1.json"


def stamp(seconds: float) -> str:
    whole = int(seconds)
    millis = round((seconds - whole) * 1000)
    if millis == 1000:
        whole += 1
        millis = 0
    hours, rem = divmod(whole, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def main() -> None:
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    shots = plan["shots"]
    SRT.write_text("\n\n".join(
        f"{i}\n{stamp((i-1)*6)} --> {stamp(i*6)}\n{shot['narration']}"
        for i, shot in enumerate(shots, 1)
    ) + "\n", encoding="utf-8")
    clips = []
    for shot in shots:
        path = AUDIO / f"{shot['id']}.mp3"
        if path.is_file():
            clips.append({"shot": shot["id"], "file": path.name,
                          "bytes": path.stat().st_size,
                          "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                          "text": shot["narration"]})
    manifest = {
        "project_id": plan["project_id"],
        "voice_id": "voice-11",
        "language": "zh-CN",
        "expected_clip_count": 30,
        "completed_clip_count": len(clips),
        "status": "complete" if len(clips) == 30 else "partial",
        "clips": clips,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"voice-11 audio receipts: {len(clips)}/30; subtitles: {len(shots)} cues")
    if len(clips) == 30:
        print("VOICEOVER_ASSETS_COMPLETE")


if __name__ == "__main__":
    main()
