#!/usr/bin/env python3
"""Assemble V3 scenes, add a persistent AI reenactment label, fit narration, and mux subtitles.

This is an offline renderer: it makes no Agnes/video-generation requests. All generated
scene inputs must be completed clips already present in the two supplied artifacts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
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

REUSE = {"S02", "S03", "S04", "S08", "S11", "S16", "S24"}
SHOT_IDS = [f"S{i:02d}" for i in range(1, 31)]
SHOT_SECONDS = 6
TOTAL_SECONDS = 180
MODEL = "agnes-video-2.5-flash"
LABEL = "AI动画情景重现·非真实影像"


class RenderError(RuntimeError):
    pass


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(args, check=False, capture_output=True, text=True)
    if result.returncode:
        detail = (result.stderr or result.stdout or "").strip()[-5000:]
        raise RenderError(f"Command failed ({args[0]}):\n{detail}")
    return result


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def probe(path: Path) -> dict:
    out = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])
    return json.loads(out.stdout)


def duration(path: Path) -> float:
    return float(probe(path).get("format", {}).get("duration", 0))


def find_clip(root: Path, shot_id: str) -> Path:
    found = [p for p in root.rglob(f"{shot_id}.mp4") if p.is_file()]
    if len(found) != 1:
        raise RenderError(f"Expected exactly one {shot_id}.mp4 below {root}; found {len(found)}.")
    return found[0]


def extract_reused(v2_video: Path, work: Path) -> dict[str, Path]:
    info = probe(v2_video)
    if abs(float(info.get("format", {}).get("duration", 0)) - TOTAL_SECONDS) > 0.25:
        raise RenderError("The V2 reuse source must be a complete 180-second film.")
    if not any(s.get("codec_type") == "video" for s in info.get("streams", [])):
        raise RenderError("V2 reuse source contains no video stream.")
    dest = work / "reused-v2-scenes"
    dest.mkdir(parents=True, exist_ok=True)
    reused: dict[str, Path] = {}
    for sid in sorted(REUSE):
        start = (int(sid[1:]) - 1) * SHOT_SECONDS
        output = dest / f"{sid}.mp4"
        run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-ss", str(start), "-i", str(v2_video), "-map", "0:v:0", "-an",
            "-t", str(SHOT_SECONDS), "-vf", "fps=24,format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-movflags", "+faststart", str(output),
        ])
        if abs(duration(output) - SHOT_SECONDS) > 0.15:
            raise RenderError(f"Reused V2 scene {sid} is not six seconds long.")
        reused[sid] = output
    return reused


def assemble_silent(clips: list[Path], output: Path, font: Path, label_file: Path) -> None:
    if len(clips) != 30:
        raise RenderError(f"Expected 30 ordered picture clips; received {len(clips)}.")
    inputs: list[str] = []
    filters: list[str] = []
    font_arg = str(font)
    text_arg = str(label_file)
    for i, clip in enumerate(clips):
        info = probe(clip)
        if not any(s.get("codec_type") == "video" for s in info.get("streams", [])):
            raise RenderError(f"{clip.name}: no video stream.")
        if float(info.get("format", {}).get("duration", 0)) < 5.5:
            raise RenderError(f"{clip.name}: source clip is shorter than the 6-second shot slot.")
        inputs += ["-i", str(clip)]
        label_filter = ""
        if SHOT_IDS[i] not in REUSE:
            label_filter = (
                "drawbox=x=16:y=14:w=520:h=44:color=black@0.56:t=fill,"
                f"drawtext=fontfile='{font_arg}':textfile='{text_arg}':"
                "fontcolor=white:fontsize=26:x=28:y=20:shadowcolor=black@0.75:shadowx=1:shadowy=1,"
            )
        base_filter = (
            f"[{i}:v:0]trim=duration=6,setpts=PTS-STARTPTS,fps=24,"
            "scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p"
        )
        # Reused shots intentionally have no AI reenactment label; avoid leaving
        # an empty filter segment (`,[vN]`) in their filtergraph.
        suffix = f",{label_filter[:-1]}" if label_filter else ""
        filters.append(f"{base_filter}{suffix}[v{i}]")
    joined = "".join(f"[v{i}]" for i in range(len(clips)))
    filters.append(f"{joined}concat=n=30:v=1:a=0[outv]")
    output.parent.mkdir(parents=True, exist_ok=True)
    run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-filter_complex_threads", "1", *inputs,
        "-filter_complex", ";".join(filters), "-map", "[outv]", "-an",
        "-t", str(TOTAL_SECONDS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output),
    ])
    if abs(duration(output) - TOTAL_SECONDS) > 0.25:
        raise RenderError("Silent V3 visual sequence did not render to exactly 180 seconds.")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v3-artifact", type=Path, required=True, help="Original Agnes run artifact with the 22 clips")
    parser.add_argument("--s30-artifact", type=Path, required=True, help="Read-only status run artifact containing S30.mp4")
    parser.add_argument("--v2-video", type=Path, required=True, help="Existing V2 release MP4 used only for seven approved reuse shots")
    parser.add_argument("--audio-dir", type=Path, required=True, help="Directory with all 30 newly synthesized V3 narration MP3s")
    parser.add_argument("--subtitle", type=Path, required=True, help="V3 30-line SRT source")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RenderError("ffmpeg and ffprobe are required.")

    expected_new = [sid for sid in SHOT_IDS if sid not in REUSE]
    new_clips = {sid: find_clip(args.v3_artifact, sid) for sid in expected_new if sid != "S30"}
    new_clips["S30"] = find_clip(args.s30_artifact, "S30")
    if set(new_clips) != set(expected_new):
        raise RenderError("V3 generated clip set does not match the approved 23-shot plan.")

    output_dir = args.output.parent
    work = output_dir / "work"
    work.mkdir(parents=True, exist_ok=True)
    reused = extract_reused(args.v2_video, work)
    ordered: list[Path] = [reused[sid] if sid in REUSE else new_clips[sid] for sid in SHOT_IDS]
    label_file = work / "ai-reenactment-label.txt"
    label_file.write_text(LABEL, encoding="utf-8")
    font = ROOT / "production/mystery-cover-template/NotoSerifCJKsc-Common.otf"
    if not font.is_file():
        raise RenderError(f"Approved CJK font missing: {font}")

    silent = work / "episode42-v3-visual-180s.mp4"
    assemble_silent(ordered, silent, font, label_file)

    audio_sync.AUDIO_DIR = args.audio_dir
    audio_sync.SOURCE_SRT = args.subtitle
    narration, fit = audio_sync.build_narration(work)
    audio_master = work / "narration-v3-180s.m4a"
    run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(narration),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=7", "-c:a", "aac", "-b:a", "160k",
        "-t", str(TOTAL_SECONDS), "-movflags", "+faststart", str(audio_master),
    ])
    fit = audio_sync.measure_encoded_audio(audio_master, work, fit)
    texts = audio_sync.read_srt_text(args.subtitle)
    synced_srt = work / "voiceover-v3-synced.srt"
    cues = audio_sync.build_synced_srt(texts, fit, synced_srt)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(silent), "-i", str(audio_master), "-i", str(synced_srt),
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
        "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text",
        "-metadata:s:s:0", "language=zho", "-metadata", "title=Episode 42 V3",
        "-t", str(TOTAL_SECONDS), "-movflags", "+faststart", str(args.output),
    ])

    final = probe(args.output)
    total = float(final.get("format", {}).get("duration", 0))
    streams = {s.get("codec_type") for s in final.get("streams", [])}
    if abs(total - TOTAL_SECONDS) > 0.25 or not {"video", "audio", "subtitle"}.issubset(streams):
        raise RenderError(f"Final V3 QC failed: duration={total:.3f}s streams={sorted(streams)}")
    if any(s.get("codec_type") == "audio" and s.get("channels", 0) > 2 for s in final.get("streams", [])):
        raise RenderError("Final narration audio channel layout is unexpected.")

    fit_report = {
        "status": "PASS",
        "project_id": "episode-42-wu-yitian-redesign-v3",
        "model": MODEL,
        "generation_create_calls_during_render": 0,
        "source_agnes_run_id": "50060306769",
        "generated_clips": len(expected_new),
        "reused_v2_clips": sorted(REUSE),
        "duration_seconds": round(total, 3),
        "video_size": [1920, 1080],
        "fps": 24,
        "ai_reenactment_label_burned_in": LABEL,
        "narration_voice_id": "voice-11",
        "narration_voice_clips": len(fit),
        "maximum_fit_speed": max(row["fit_speed"] for row in fit),
        "minimum_voice_gap_before_cut": round(min(row["seconds_before_cut"] for row in fit), 3),
        "subtitle_cues": len(cues),
        "audio_policy": "V3 voiceover only; source clip audio removed; no dramatic music added",
        "human_review": "full-motion visual review, full listening, legal-language review, and lip/performance review still required",
        "final_file": args.output.name,
        "final_bytes": args.output.stat().st_size,
        "final_sha256": file_sha(args.output),
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    args.output.with_suffix(".technical-report.json").write_text(
        json.dumps(fit_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output.with_suffix(".srt").write_text(synced_srt.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"V3_RENDER_PASS {args.output} duration={total:.3f}s clips=30 audio=voice-11 subtitles={len(cues)}", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RenderError, audio_sync.RenderError, OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"SAFE_STOP: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(2)
