#!/usr/bin/env python3
"""Mix approved shot-locked Mandarin VO with the completed silent visual cut."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import wave

ROOT = Path(__file__).resolve().parents[2]
EP = Path(__file__).resolve().parent
AUDIO_DIR = EP / "audio"
SRT = EP / "voiceover.srt"
VISUAL_NAME = "episode42-wu-yitian_visual-cut_180s.mp4"
SPEECH_LIMIT = 4.7
MAX_ATEMPO = 1.25
TARGET_SECONDS = 180.0


class RenderError(RuntimeError):
    pass


def run(args: list[str]) -> subprocess.CompletedProcess:
    result = subprocess.run(args, check=False, capture_output=True, text=True)
    if result.returncode:
        detail = (result.stderr or result.stdout or "").strip()[-4000:]
        raise RenderError(f"Command failed ({result.returncode}): {args[0]}\n{detail}")
    return result


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def duration(path: Path) -> float:
    result = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)])
    return float(result.stdout.strip())


def ffprobe(path: Path) -> dict:
    result = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])
    return json.loads(result.stdout)


def locate_visual(root: Path) -> Path:
    matches = list(root.rglob(VISUAL_NAME))
    if len(matches) != 1:
        raise RenderError(f"Expected one prior visual cut named {VISUAL_NAME}; found {len(matches)} under {root}.")
    return matches[0]


def audio_segments(work: Path) -> tuple[Path, list[dict]]:
    temp = work / "audio-segments"
    temp.mkdir(parents=True, exist_ok=True)
    files = [AUDIO_DIR / f"S{i:02d}.mp3" for i in range(1, 37)]
    missing = [p.name for p in files if not p.is_file()]
    if missing:
        raise RenderError("Missing approved VO clips: " + ", ".join(missing))

    reports = []
    wavs = []
    fit_report = work / "voiceover-fit-preflight.json"
    for i, source in enumerate(files, 1):
        source_seconds = duration(source)
        trimmed = temp / f"S{i:02d}-trimmed.wav"
        silence_filter = (
            "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-50dB:"
            "stop_periods=-1:stop_duration=0.10:stop_threshold=-50dB,aresample=48000"
        )
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
             "-af", silence_filter, "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(trimmed)])
        seconds = duration(trimmed)
        speed = max(1.0, seconds / SPEECH_LIMIT) if seconds > 0 else 0.0
        item = {"shot": f"S{i:02d}", "source_seconds": round(source_seconds, 3),
                "trimmed_seconds": round(seconds, 3), "fit_speed": round(speed, 4), "padded_to_seconds": 5}
        reports.append(item)
        fit_report.write_text(json.dumps({"clips_checked": len(reports), "clips": reports}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"VO_PREFLIGHT {source.name} source={source_seconds:.3f}s trimmed={seconds:.3f}s speed={speed:.3f}x", flush=True)
        if seconds <= 0 or source_seconds > 8.0:
            raise RenderError(f"{source.name}: unexpected narration duration source={source_seconds:.3f}s trimmed={seconds:.3f}s.")
        if speed > MAX_ATEMPO:
            raise RenderError(f"{source.name}: would need {speed:.2f}x speed-up after silence trim to fit its five-second shot.")
        segment = temp / f"S{i:02d}.wav"
        filters = ["aresample=48000"]
        if speed > 1.001:
            filters.append(f"atempo={speed:.5f}")
        filters.extend(["apad=pad_len=240000", "atrim=duration=5", "asetpts=PTS-STARTPTS"])
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
             "-af", ",".join(filters), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", "-t", "5", str(segment)])
        wavs.append(segment)

    narration = work / "narration_180s.wav"
    with wave.open(str(wavs[0]), "rb") as first:
        params = first.getparams()
        frames = [first.readframes(first.getnframes())]
    for path in wavs[1:]:
        with wave.open(str(path), "rb") as f:
            if f.getparams()[:4] != params[:4]:
                raise RenderError(f"Inconsistent PCM format in {path.name}.")
            frames.append(f.readframes(f.getnframes()))
    with wave.open(str(narration), "wb") as out:
        out.setparams(params)
        for chunk in frames:
            out.writeframes(chunk)
    total = duration(narration)
    if abs(total - TARGET_SECONDS) > 0.05:
        raise RenderError(f"Narration track is {total:.3f}s, expected 180s.")
    return narration, reports


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RenderError("ffmpeg and ffprobe are required.")
    visual = locate_visual(args.artifact_root)
    visual_probe = ffprobe(visual)
    visual_duration = float(visual_probe.get("format", {}).get("duration", 0))
    if abs(visual_duration - TARGET_SECONDS) > 0.2:
        raise RenderError(f"Visual cut duration is {visual_duration:.3f}s, not 180s.")
    if not any(s.get("codec_type") == "video" for s in visual_probe.get("streams", [])):
        raise RenderError("Prior artifact has no video stream.")

    work = args.output.parent / "work"
    work.mkdir(parents=True, exist_ok=True)
    narration, fit = audio_segments(work)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(visual), "-i", str(narration),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=7",
         "-c:a", "aac", "-b:a", "160k", "-t", "180", "-movflags", "+faststart", str(args.output)])

    final_probe = ffprobe(args.output)
    final_duration = float(final_probe.get("format", {}).get("duration", 0))
    types = {s.get("codec_type") for s in final_probe.get("streams", [])}
    if abs(final_duration - TARGET_SECONDS) > 0.2 or not {"video", "audio"}.issubset(types):
        raise RenderError(f"Final mux QC failed: duration={final_duration:.3f}s streams={sorted(types)}")
    if not SRT.is_file():
        raise RenderError("Approved 36-cue subtitle file is missing.")

    report = {
        "project_id": "episode-42-wu-yitian",
        "source_visual": {"file": visual.name, "sha256": digest(visual), "duration_seconds": round(visual_duration, 3)},
        "narration_voice_id": "voice-09",
        "narration_fit": fit,
        "final": {"file": args.output.name, "sha256": digest(args.output), "bytes": args.output.stat().st_size,
                   "duration_seconds": round(final_duration, 3), "video_codec": next(s.get("codec_name") for s in final_probe["streams"] if s.get("codec_type") == "video"),
                   "audio_codec": next(s.get("codec_name") for s in final_probe["streams"] if s.get("codec_type") == "audio"),
                   "subtitle_file": SRT.name},
        "visual_review": "pending human review; technical QC is not an editorial sign-off",
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    report_path = args.output.with_suffix(".technical-report.json")
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    shutil.copy2(SRT, args.output.with_suffix(".srt"))
    print(f"NARRATED_FILM_READY {args.output} duration={final_duration:.3f}s")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RenderError, subprocess.CalledProcessError, OSError, ValueError) as exc:
        print(f"SAFE_STOP: {exc}", file=__import__('sys').stderr)
        raise SystemExit(2)
