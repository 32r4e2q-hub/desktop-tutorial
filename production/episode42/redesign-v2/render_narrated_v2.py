#!/usr/bin/env python3
"""Fit approved V2 Mandarin narration to 30 six-second shots and mux the approved visual cut."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import wave

HERE = Path(__file__).resolve().parent
AUDIO_DIR = HERE / "audio"
SRT = HERE / "voiceover-v2.srt"
VISUAL_NAME = "episode42-wu-yitian-redesign-v2_visual-cut_180s.mp4"
TARGET_SECONDS = 180.0
SHOT_SECONDS = 6.0
SPEECH_LIMIT = 5.7
MAX_ATEMPO = 1.25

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

def probe(path: Path) -> dict:
    result = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])
    return json.loads(result.stdout)

def duration(path: Path) -> float:
    return float(probe(path).get("format", {}).get("duration", 0))

def locate_visual(root: Path) -> Path:
    found = list(root.rglob(VISUAL_NAME))
    if len(found) != 1:
        raise RenderError(f"Expected one V2 visual cut named {VISUAL_NAME}; found {len(found)}.")
    return found[0]

def build_narration(work: Path) -> tuple[Path, list[dict]]:
    temp = work / "audio-segments"
    temp.mkdir(parents=True, exist_ok=True)
    sources = [AUDIO_DIR / f"S{i:02d}.mp3" for i in range(1, 31)]
    missing = [p.name for p in sources if not p.is_file()]
    if missing:
        raise RenderError("Missing approved narration clips: " + ", ".join(missing))
    reports: list[dict] = []
    wavs: list[Path] = []
    report_path = work / "voiceover-fit-preflight.json"
    for i, source in enumerate(sources, 1):
        source_seconds = duration(source)
        trimmed = temp / f"S{i:02d}-trimmed.wav"
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
             "-af", "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-50dB:stop_periods=-1:stop_duration=0.10:stop_threshold=-50dB,aresample=48000",
             "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(trimmed)])
        speech_seconds = duration(trimmed)
        speed = max(1.0, speech_seconds / SPEECH_LIMIT) if speech_seconds > 0 else 0.0
        row = {"shot": f"S{i:02d}", "source_seconds": round(source_seconds, 3),
               "trimmed_seconds": round(speech_seconds, 3), "fit_speed": round(speed, 4),
               "padded_to_seconds": SHOT_SECONDS}
        reports.append(row)
        report_path.write_text(json.dumps({"clips_checked": len(reports), "clips": reports}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"VO_PREFLIGHT {source.name} source={source_seconds:.3f}s trimmed={speech_seconds:.3f}s speed={speed:.3f}x", flush=True)
        if speech_seconds <= 0 or source_seconds > 15.0:
            raise RenderError(f"{source.name}: unexpected source or trimmed duration.")
        if speed > MAX_ATEMPO:
            raise RenderError(f"{source.name}: {speed:.2f}x exceeds the approved {MAX_ATEMPO:.2f}x fit limit.")
        segment = temp / f"S{i:02d}.wav"
        filters = ["aresample=48000"]
        if speed > 1.001:
            filters.append(f"atempo={speed:.5f}")
        filters.extend(["apad=pad_len=288000", "atrim=duration=6", "asetpts=PTS-STARTPTS"])
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
             "-af", ",".join(filters), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", "-t", "6", str(segment)])
        wavs.append(segment)
    narration = work / "narration_180s.wav"
    with wave.open(str(wavs[0]), "rb") as first:
        params = first.getparams()
        frames = [first.readframes(first.getnframes())]
    for wav in wavs[1:]:
        with wave.open(str(wav), "rb") as stream:
            if stream.getparams()[:4] != params[:4]:
                raise RenderError(f"Inconsistent PCM format in {wav.name}.")
            frames.append(stream.readframes(stream.getnframes()))
    with wave.open(str(narration), "wb") as out:
        out.setparams(params)
        for chunk in frames:
            out.writeframes(chunk)
    total = duration(narration)
    if abs(total - TARGET_SECONDS) > 0.05:
        raise RenderError(f"Narration is {total:.3f}s, expected 180s.")
    return narration, reports

def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RenderError("ffmpeg and ffprobe are required.")
    visual = locate_visual(args.artifact_root)
    visual_probe = probe(visual)
    visual_duration = float(visual_probe.get("format", {}).get("duration", 0))
    if abs(visual_duration - TARGET_SECONDS) > 0.2:
        raise RenderError(f"Visual cut duration {visual_duration:.3f}s differs from 180s.")
    if not any(s.get("codec_type") == "video" for s in visual_probe.get("streams", [])):
        raise RenderError("Approved artifact contains no video stream.")
    if not SRT.is_file():
        raise RenderError("V2 30-cue subtitle file is missing.")
    work = args.output.parent / "work"
    work.mkdir(parents=True, exist_ok=True)
    narration, fit = build_narration(work)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(visual), "-i", str(narration), "-i", str(SRT),
         "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=7",
         "-c:a", "aac", "-b:a", "160k", "-c:s", "mov_text", "-metadata:s:s:0", "language=zho",
         "-t", "180", "-movflags", "+faststart", str(args.output)])
    final_probe = probe(args.output)
    final_duration = float(final_probe.get("format", {}).get("duration", 0))
    types = {s.get("codec_type") for s in final_probe.get("streams", [])}
    if abs(final_duration - TARGET_SECONDS) > 0.2 or not {"video", "audio", "subtitle"}.issubset(types):
        raise RenderError(f"Final QC failed: duration={final_duration:.3f}s streams={sorted(types)}")
    report = {
        "project_id": "episode-42-wu-yitian-redesign-v2",
        "source_visual": {"file": visual.name, "sha256": digest(visual), "duration_seconds": round(visual_duration, 3)},
        "narration_voice_id": "voice-09", "narration_fit": fit,
        "final": {"file": args.output.name, "sha256": digest(args.output), "bytes": args.output.stat().st_size,
                   "duration_seconds": round(final_duration, 3),
                   "streams": {x: next(s.get("codec_name") for s in final_probe["streams"] if s.get("codec_type") == x) for x in sorted(types)},
                   "subtitle_file": SRT.name},
        "visual_review": "pending human review; technical QC is not editorial sign-off",
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    args.output.with_suffix(".technical-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    shutil.copy2(SRT, args.output.with_suffix(".srt"))
    print(f"NARRATED_FILM_READY {args.output} duration={final_duration:.3f}s", flush=True)
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RenderError, subprocess.CalledProcessError, OSError, ValueError) as exc:
        print(f"SAFE_STOP: {exc}", file=__import__('sys').stderr, flush=True)
        raise SystemExit(2)
