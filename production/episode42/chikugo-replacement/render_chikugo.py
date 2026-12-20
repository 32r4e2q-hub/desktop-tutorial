#!/usr/bin/env python3
"""Mix a selected narration voice, sync 30 cues, and QC the Chikugo visual cut."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
V2 = HERE.parent / "redesign-v2"
sys.path.insert(0, str(V2))
import render_narrated_v2 as audio_sync  # noqa: E402

TARGET = 180.0
LABEL = "AI情景重现·非真实影像"
VISUAL_NAME = "episode42-chikugo-visual-180s.mp4"


class RenderError(RuntimeError):
    pass


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(args, check=False, capture_output=True, text=True)
    if result.returncode:
        detail = (result.stderr or result.stdout or "").strip()[-4000:]
        raise RenderError(f"Command failed ({args[0]}):\n{detail}")
    return result


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def find_visual(root: Path) -> Path:
    matches = [path for path in root.rglob(VISUAL_NAME) if path.is_file()]
    if len(matches) != 1:
        raise RenderError(f"Expected exactly one {VISUAL_NAME}; found {len(matches)}")
    return matches[0]


def validate_audio(audio_dir: Path, manifest_path: Path, expected_voice_id: str = "voice-11") -> dict:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if (manifest.get("voice_id") != expected_voice_id
            or manifest.get("status") != "complete"
            or manifest.get("completed_clip_count") != 30
            or len(manifest.get("clips", [])) != 30):
        raise RenderError(f"Voice manifest is incomplete or does not match selected {expected_voice_id}.")
    by_shot = {row.get("shot"): row for row in manifest["clips"]}
    if set(by_shot) != {f"S{i:02d}" for i in range(1, 31)}:
        raise RenderError("Voice manifest must contain exactly S01–S30.")
    for sid, row in by_shot.items():
        path = audio_dir / f"{sid}.mp3"
        if not path.is_file() or path.stat().st_size != row.get("bytes") or sha(path) != row.get("sha256"):
            raise RenderError(f"{sid}: voice file is missing or differs from its approved SHA-256 receipt.")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--visual-artifact", type=Path, required=True)
    parser.add_argument("--audio-dir", type=Path, required=True)
    parser.add_argument("--subtitle", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--expected-voice-id", default="voice-11")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RenderError("ffmpeg and ffprobe are required.")
    voice_manifest = validate_audio(args.audio_dir, args.manifest, args.expected_voice_id)
    visual = find_visual(args.visual_artifact)
    visual_probe = audio_sync.probe(visual)
    visual_duration = float(visual_probe.get("format", {}).get("duration", 0))
    video_streams = [s for s in visual_probe.get("streams", []) if s.get("codec_type") == "video"]
    if abs(visual_duration - TARGET) > 0.25 or len(video_streams) != 1:
        raise RenderError(f"Labelled source picture QC failed: duration={visual_duration:.3f}s streams={len(video_streams)}")
    if video_streams[0].get("width") != 1920 or video_streams[0].get("height") != 1080:
        raise RenderError("Source visual is not 1920x1080.")
    if video_streams[0].get("avg_frame_rate") not in {"24/1", "24000/1000"}:
        raise RenderError(f"Source visual is not 24 fps: {video_streams[0].get('avg_frame_rate')}")

    work = args.output.parent / "work"
    work.mkdir(parents=True, exist_ok=True)
    audio_sync.AUDIO_DIR = args.audio_dir
    audio_sync.SOURCE_SRT = args.subtitle
    narration, fit = audio_sync.build_narration(work)
    audio_master = work / "narration-chikugo-v1-180s.m4a"
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(narration),
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=7", "-c:a", "aac", "-b:a", "160k",
         "-t", "180", "-movflags", "+faststart", str(audio_master)])
    fit = audio_sync.measure_encoded_audio(audio_master, work, fit)
    texts = audio_sync.read_srt_text(args.subtitle)
    synced_srt = work / "voiceover-chikugo-v1-synced.srt"
    cues = audio_sync.build_synced_srt(texts, fit, synced_srt)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
         "-i", str(visual), "-i", str(audio_master), "-i", str(synced_srt),
         "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
         "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text",
         "-metadata:s:s:0", "language=zho", "-metadata", "title=Episode 42 — Chikugo case replacement",
         "-t", "180", "-movflags", "+faststart", str(args.output)])

    final = audio_sync.probe(args.output)
    duration = float(final.get("format", {}).get("duration", 0))
    streams = {s.get("codec_type") for s in final.get("streams", [])}
    if abs(duration - TARGET) > 0.25 or not {"video", "audio", "subtitle"}.issubset(streams):
        raise RenderError(f"Final file QC failed: duration={duration:.3f}s streams={sorted(streams)}")
    if sum(s.get("codec_type") == "subtitle" for s in final.get("streams", [])) != 1:
        raise RenderError("Expected exactly one soft-subtitle stream.")
    if any(s.get("codec_type") == "audio" and s.get("channels", 0) > 2 for s in final.get("streams", [])):
        raise RenderError("Narration channel layout is unexpected.")
    if len(cues) != 30 or min(row["seconds_before_cut"] for row in fit) < audio_sync.MIN_CUT_GAP:
        raise RenderError("Subtitle count or narration-to-cut gap QC failed.")

    report = {
        "status": "PASS",
        "project_id": "episode42-chikugo-recycling-shop-replacement",
        "duration_seconds": round(duration, 3),
        "video_size": [1920, 1080],
        "fps": 24,
        "generated_shots": 30,
        "generation_seconds": 180,
        "narration_voice_id": voice_manifest["voice_id"],
        "narration_clips": 30,
        "subtitle_cues": len(cues),
        "ai_reenactment_label_burned_in": LABEL,
        "maximum_fit_speed": max(row["fit_speed"] for row in fit),
        "minimum_voice_gap_before_cut": round(min(row["seconds_before_cut"] for row in fit), 3),
        "audio_policy": "voiceover only; generated/source clip audio removed; no dramatic music",
        "source_video_sha256": sha(visual),
        "final_file": args.output.name,
        "final_bytes": args.output.stat().st_size,
        "final_sha256": sha(args.output),
        "human_review": "continuous playback, manual listening, visual review, and legal-language review pending",
        "publication_status": "not approved for public release until human review",
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    args.output.with_suffix(".technical-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    shutil.copy2(synced_srt, args.output.with_suffix(".srt"))
    print(f"CHIKUGO_RENDER_PASS {args.output} duration={duration:.3f}s voice={voice_manifest['voice_id']} captions={len(cues)}", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RenderError, audio_sync.RenderError, OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"SAFE_STOP: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(2)
