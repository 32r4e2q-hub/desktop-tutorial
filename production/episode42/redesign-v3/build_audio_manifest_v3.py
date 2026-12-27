#!/usr/bin/env python3
"""Validate the 30 V3 speech files against the approved script and write integrity receipts."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "audio"
SRT = HERE / "voiceover-v3.srt"
VOICE_ID = "voice-11"


def main() -> None:
    blocks = re.split(r"\r?\n\s*\r?\n", SRT.read_text(encoding="utf-8").strip())
    rows = []
    for i, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) < 3 or lines[0].strip() != str(i) or "-->" not in lines[1]:
            raise SystemExit(f"Malformed V3 subtitle block {i}.")
        path = AUDIO / f"S{i:02d}.mp3"
        if not path.is_file() or path.stat().st_size < 1024:
            raise SystemExit(f"Missing or invalid V3 narration asset {path.name}.")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        rows.append({
            "shot": f"S{i:02d}",
            "text": "\n".join(lines[2:]).strip(),
            "subtitle_start": lines[1].split(" --> ", 1)[0],
            "subtitle_end": lines[1].split(" --> ", 1)[1],
            "file": path.relative_to(HERE).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": digest,
        })
    if len(rows) != 30:
        raise SystemExit(f"Expected 30 V3 narration clips; found {len(rows)}.")
    manifest = {
        "project_id": "episode-42-wu-yitian-redesign-v3",
        "voice_id": VOICE_ID,
        "language": "zh-CN",
        "clip_count": 30,
        "synthesis": "Arena speech generation; individually generated clips",
        "status": "synthesized; timing fit and full listening still pending",
        "clips": rows,
    }
    (AUDIO / "voice-v3.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"V3_AUDIO_MANIFEST_VALID voice={VOICE_ID} clips={len(rows)}")


if __name__ == "__main__":
    main()
