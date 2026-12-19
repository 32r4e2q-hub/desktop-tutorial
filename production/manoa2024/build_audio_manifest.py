#!/usr/bin/env python3
"""Bind all 30 selected-voice MP3s to the shot-locked script.

Duration is measured by summing decoded PyAV audio-frame samples. Speed changes are
not permitted: clips must stay within the 5.30–5.85 s acceptance window for a 6 s
slot. Out-of-window clips must be regenerated from revised narration.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import av

HERE = Path(__file__).resolve().parent
SAFETY_MARGIN_SECONDS = 0.15  # >=0.10 s reserve + 0.05 s decode/timing allowance
MIN_AUDIO_DURATION_SECONDS = 5.30  # minimum acceptable narration duration for a 6 s slot


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def decoded_sample_duration(path: Path) -> float:
    """Duration from decoded frame sample counts, never container duration metadata."""
    total = 0.0
    frames = 0
    with av.open(str(path)) as container:
        streams = container.streams.audio
        if not streams:
            raise ValueError(f"No audio stream: {path}")
        stream = streams[0]
        for frame in container.decode(stream):
            if not frame.sample_rate or frame.samples <= 0:
                raise ValueError(f"Invalid decoded audio frame: {path}")
            total += frame.samples / frame.sample_rate
            frames += 1
    if frames == 0:
        raise ValueError(f"No decoded audio samples: {path}")
    return total


def main() -> None:
    story = json.loads((HERE / "story.json").read_text(encoding="utf-8"))
    voice = story["narration_spec"]["voice_id"]
    if voice == "pending_voice_selection":
        raise SystemExit("Voice has not been selected")

    clips = []
    missing = []
    too_short = []
    too_long = []
    for shot in story["shots"]:
        path = HERE / "audio" / f"{shot['id']}.mp3"
        if not path.is_file():
            missing.append(shot["id"])
            continue
        source = decoded_sample_duration(path)
        target = float(shot["duration"])
        limit = target - SAFETY_MARGIN_SECONDS
        if source < MIN_AUDIO_DURATION_SECONDS:
            too_short.append((shot["id"], source, MIN_AUDIO_DURATION_SECONDS))
            continue
        if source > limit:
            too_long.append((shot["id"], source, limit))
            continue
        clips.append({
            "id": shot["id"], "file": path.name, "text": shot["narration"],
            "sha256": digest(path), "voice_id": voice,
            "voice_description": story["narration_spec"]["description"],
            "narration_id": shot["narration_id"], "target_start": shot["start"],
            "target_duration": shot["duration"], "alignment": "shot-locked",
            "source_duration": round(source, 6), "atempo": 1.0,
            "tail_silence_seconds": round(target - source, 6),
            "duration_measurement": "sum(decoded_frame.samples / decoded_frame.sample_rate) via PyAV",
            "safety_margin_seconds": SAFETY_MARGIN_SECONDS,
        })

    errors = []
    if missing:
        errors.append("Missing narration: " + ", ".join(missing))
    if too_short:
        errors.extend(f"{sid}: {duration:.3f}s < {minimum:.3f}s minimum; rewrite and regenerate, do not slow down"
                      for sid, duration, minimum in too_short)
    if too_long:
        errors.extend(f"{sid}: {duration:.3f}s > {limit:.3f}s safety limit; rewrite and regenerate, do not speed up"
                      for sid, duration, limit in too_long)
    if errors:
        raise SystemExit("\n".join(errors))

    manifest = {
        "language": "zh-CN", "voice": voice,
        "generation": "Arena TTS; one independent clip per shot",
        "alignment": "one-clip-one-shot-one-caption", "max_speedup_factor": 1.0,
        "slowdown_allowed": False, "duration_measurement": "PyAV decoded frame sample sum",
        "minimum_source_duration_seconds": MIN_AUDIO_DURATION_SECONDS,
        "safety_margin_seconds": SAFETY_MARGIN_SECONDS, "clips": clips,
    }
    out = HERE / "audio" / "manifest.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote manifest for {len(clips)} clips; all atempo=1.0000x; min safety margin={SAFETY_MARGIN_SECONDS:.2f}s")


if __name__ == "__main__":
    main()
