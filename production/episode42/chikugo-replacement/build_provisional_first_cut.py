#!/usr/bin/env python3
"""Assemble a review-only first cut using 28 recovered clips and two disclosed placeholders."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys

import generate_chikugo as api

HERE = Path(__file__).resolve().parent
PLAN = HERE / "shots-v1.json"
RECOVERY = HERE / "recovery-report-v1.json"
WORK = Path("work/episode42-chikugo-provisional-first-cut")
CLIPS = WORK / "clips"
VISUAL = WORK / "episode42-chikugo-visual-180s.mp4"
FINAL = WORK / "episode42-chikugo-replacement-v1-first-cut-provisional.mp4"
MISSING = ["S24", "S28"]


def run(args: list[str]) -> None:
    proc = subprocess.run(args, capture_output=True, text=True, check=False)
    if proc.returncode:
        raise RuntimeError(f"Command failed ({args[0]}): {(proc.stderr or proc.stdout)[-4000:]}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--audio-dir", type=Path, default=HERE / "audio")
    parser.add_argument("--subtitle", type=Path, default=HERE / "voiceover-v1.srt")
    parser.add_argument("--manifest", type=Path, default=HERE / "audio/voice-v1.json")
    parser.add_argument("--voice-id", default="voice-11")
    parser.add_argument("--output-name", default=FINAL.name)
    args = parser.parse_args()
    output = WORK / args.output_name
    recovery = json.loads(RECOVERY.read_text(encoding="utf-8"))
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    if recovery.get("recovered_clip_count") != 28 or recovery.get("missing_shots") != MISSING:
        raise RuntimeError("Recovery receipt no longer matches exactly 28 clips plus S24/S28 missing.")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("ffmpeg/ffprobe not installed.")

    WORK.mkdir(parents=True, exist_ok=True)
    CLIPS.mkdir(parents=True, exist_ok=True)
    for i in range(1, 31):
        sid = f"S{i:02d}"
        if sid in MISSING:
            continue
        row = recovery.get("shots", {}).get(sid, {})
        if row.get("status") not in {"recovered_from_artifact", "recovered"}:
            raise RuntimeError(f"{sid} is not a verified recovered source clip.")
        choices = [p for p in args.source_root.rglob(f"{sid}.mp4") if p.is_file()]
        if not choices or choices[0].stat().st_size != row.get("bytes"):
            raise RuntimeError(f"{sid} is missing or fails the recorded byte-size check.")
        shutil.copy2(choices[0], CLIPS / f"{sid}.mp4")

    # S24 is a temporary same-case visual stand-in: S23's empty-court judgment-folder shot.
    shutil.copy2(CLIPS / "S23.mp4", CLIPS / "S24.mp4")

    # S28 is an editorial diagram, not generated footage or case evidence: three markers inside
    # a plain court-file outline and one separate marker, matching the narration's four-versus-three distinction.
    infographic = (
        "drawbox=x=760:y=270:w=930:h=540:color=0xc3ae82:t=8,"
        "drawbox=x=300:y=470:w=118:h=118:color=0xc3ae82:t=fill,"
        "drawbox=x=900:y=470:w=118:h=118:color=0x91b8c2:t=fill,"
        "drawbox=x=1160:y=470:w=118:h=118:color=0x91b8c2:t=fill,"
        "drawbox=x=1420:y=470:w=118:h=118:color=0x91b8c2:t=fill"
    )
    run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "lavfi", "-i", "color=c=0x111a25:s=1920x1080:r=24:d=6",
        "-vf", infographic, "-an", "-t", "6", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(CLIPS / "S28.mp4")
    ])

    shots = json.loads(PLAN.read_text(encoding="utf-8"))["shots"]
    assembly_shots = [dict(shot) for shot in shots]
    for shot in assembly_shots:
        if shot["id"] == "S28":
            shot["visual_label"] = "示意图·非案件证据"
    api.WORK, api.CLIPS, api.SILENT = WORK, CLIPS, VISUAL
    api.assemble_visual(assembly_shots)

    render = subprocess.run([
        sys.executable, str(HERE / "render_chikugo.py"),
        "--visual-artifact", str(WORK), "--audio-dir", str(args.audio_dir),
        "--subtitle", str(args.subtitle),
        "--manifest", str(args.manifest), "--expected-voice-id", args.voice_id,
        "--output", str(output),
    ], capture_output=True, text=True, check=False)
    if render.returncode:
        raise RuntimeError(f"First-cut render failed: {(render.stderr or render.stdout)[-6000:]}")
    tech = json.loads(output.with_suffix(".technical-report.json").read_text(encoding="utf-8"))
    tech["status"] = "PASS_WITH_PROVISIONAL_VISUAL_PLACEHOLDERS"
    tech["temporary_visual_substitutions"] = {
        "S24": "Reuses S23's same-case, empty-court judgment-folder visual temporarily; not a new generated shot.",
        "S28": "Simple FFmpeg editorial diagram for the four-reported-versus-three-tried distinction; explicitly labelled 示意图·非案件证据, not generated footage or case evidence."
    }
    tech["human_review"] = "continuous playback, manual listening, visual review, placeholder replacement, and legal-language review pending"
    tech["publication_status"] = "not approved for public release"
    output.with_suffix(".technical-report.json").write_text(json.dumps(tech, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    report = {
        "status": "PROVISIONAL_FIRST_CUT_READY",
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "final_file": output.name,
        "narration_voice_id": args.voice_id,
        "duration_seconds": 180,
        "recovered_generated_clips": 28,
        "temporary_placeholders": tech["temporary_visual_substitutions"],
        "new_video_generation_requests": 0,
        "human_review_required": True,
        "publication_authorized": False,
        "render_log": (render.stdout + "\n" + render.stderr)[-8000:],
    }
    (WORK / "first-cut-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PROVISIONAL_FIRST_CUT_READY {output} duration=180 voice={args.voice_id} placeholders=S24,S28", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"SAFE_STOP: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(2)
