#!/usr/bin/env python3
"""Re-mux the approved V2 picture with shot-locked, verified narration and subtitles.

The picture is stream-copied from the reviewed repaired candidate. No Agnes calls or
visual clip edits occur here. Each existing voice clip is trimmed only at its outer
silence (not between phrases), tempo-fitted to end before its six-second shot cut,
then padded to the exact shot boundary. Subtitle cues are derived from the resulting
voice activity windows rather than being left up for a full six seconds.
"""
from __future__ import annotations

import array
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import time
import wave

HERE = Path(__file__).resolve().parent
AUDIO_DIR = HERE / "audio"
SOURCE_FILM_NAME = "episode42-wu-yitian-redesign-v2_180s_普通话旁白版.mp4"
SOURCE_SRT = HERE / "voiceover-v2.srt"
TARGET_SECONDS = 180.0
SHOT_SECONDS = 6.0
VOICE_LIMIT = 5.45
VOICE_LEAD = 0.12
SUBTITLE_LEAD = 0.02
SUBTITLE_TAIL = 0.08
MIN_CUT_GAP = 0.25
MAX_ATEMPO = 1.60
ACTIVITY_THRESHOLD_DB = -48.0


class RenderError(RuntimeError):
    pass


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(args, check=False, capture_output=True, text=True)
    if result.returncode:
        detail = (result.stderr or result.stdout or "").strip()[-4000:]
        raise RenderError(f"Command failed ({args[0]}):\n{detail}")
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


def locate_source_film(root: Path) -> Path:
    found = list(root.rglob(SOURCE_FILM_NAME))
    if len(found) != 1:
        raise RenderError(f"Expected one reviewed V2 source film named {SOURCE_FILM_NAME}; found {len(found)}.")
    return found[0]


def edge_trim_filter() -> str:
    # Trim the leading and trailing silence separately. Reversing around the second
    # start-silence pass preserves natural pauses inside the narration.
    return (
        "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-50dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_duration=0.10:start_threshold=-50dB,"
        "areverse,asetpts=PTS-STARTPTS,aresample=48000"
    )


def segment_pad_filter() -> str:
    # Mono output: the legacy Actions ffmpeg (N-47683) supports adelay without `all=`.
    return (f"adelay={round(VOICE_LEAD * 1000)},apad=pad_len=288000,"
            "atrim=duration=6,asetpts=PTS-STARTPTS")


def voice_bounds(samples: array.array, rate: int, label: str,
                 threshold_db: float = ACTIVITY_THRESHOLD_DB) -> tuple[float, float]:
    """Return first/last active 10 ms windows from mono signed-16 PCM samples."""
    if not samples or rate <= 0:
        raise RenderError(f"Empty audio samples: {label}")
    window = max(1, rate // 100)
    threshold = 32768.0 * (10.0 ** (threshold_db / 20.0))
    first = None
    last = None
    for offset in range(0, len(samples), window):
        part = samples[offset:offset + window]
        if not part:
            continue
        rms = math.sqrt(sum(int(x) * int(x) for x in part) / len(part))
        if rms >= threshold:
            if first is None:
                first = offset
            last = min(offset + len(part), len(samples))
    if first is None or last is None:
        raise RenderError(f"No narration activity above {threshold_db:g} dBFS in {label}")
    return first / rate, last / rate


def pcm_voice_bounds(path: Path, threshold_db: float = ACTIVITY_THRESHOLD_DB) -> tuple[float, float]:
    """Return first/last active windows from a mono signed-16 PCM WAV."""
    with wave.open(str(path), "rb") as stream:
        if stream.getnchannels() != 1 or stream.getsampwidth() != 2:
            raise RenderError(f"Expected mono 16-bit PCM for activity check: {path}")
        rate = stream.getframerate()
        samples = array.array("h")
        samples.frombytes(stream.readframes(stream.getnframes()))
    if __import__("sys").byteorder != "little":
        samples.byteswap()
    return voice_bounds(samples, rate, path.name, threshold_db)


def measure_encoded_audio(audio: Path, work: Path, fit: list[dict]) -> list[dict]:
    """Decode the final AAC master and measure every six-second voice window."""
    decoded = work / "narration-encoded-decoded.wav"
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(audio),
         "-map", "0:a:0", "-vn", "-sn", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(decoded)])
    with wave.open(str(decoded), "rb") as stream:
        if stream.getnchannels() != 1 or stream.getsampwidth() != 2 or stream.getframerate() != 48000:
            raise RenderError("Encoded narration decode is not mono 48 kHz PCM.")
        samples_per_shot = int(SHOT_SECONDS * stream.getframerate())
        if stream.getnframes() != samples_per_shot * len(fit):
            raise RenderError(f"Encoded narration is {stream.getnframes()/stream.getframerate():.3f}s, not 180s.")
        for index, row in enumerate(fit):
            samples = array.array("h")
            samples.frombytes(stream.readframes(samples_per_shot))
            if __import__("sys").byteorder != "little":
                samples.byteswap()
            if len(samples) != samples_per_shot:
                raise RenderError(f"Encoded narration is short at {row['shot']}.")
            start, end = voice_bounds(samples, stream.getframerate(), row["shot"] + " AAC decode")
            gap = SHOT_SECONDS - end
            if start < VOICE_LEAD - 0.04 or gap < MIN_CUT_GAP:
                raise RenderError(
                    f"{row['shot']}: AAC-decoded voice window {start:.3f}-{end:.3f}s "
                    f"leaves only {gap:.3f}s before the shot cut."
                )
            row["voice_start_seconds"] = round(start, 3)
            row["voice_end_seconds"] = round(end, 3)
            row["seconds_before_cut"] = round(gap, 3)
            row["voice_activity_source"] = "post-loudnorm AAC decode at -48 dBFS"
    return fit


def read_srt_text(path: Path) -> list[str]:
    blocks = re.split(r"\r?\n\s*\r?\n", path.read_text(encoding="utf-8").strip())
    texts = []
    for block in blocks:
        lines = block.splitlines()
        if len(lines) < 3 or not re.fullmatch(r"\d+", lines[0].strip()):
            raise RenderError(f"Malformed subtitle block in {path}: {block[:120]!r}")
        if "-->" not in lines[1]:
            raise RenderError(f"Missing subtitle timing in {path}: {block[:120]!r}")
        texts.append("\n".join(lines[2:]).strip())
    if len(texts) != 30 or any(not x for x in texts):
        raise RenderError(f"Expected 30 non-empty subtitle texts; found {len(texts)}")
    return texts


def srt_stamp(seconds: float) -> str:
    ms = max(0, int(round(seconds * 1000)))
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    whole, ms = divmod(ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole:02d},{ms:03d}"


def build_synced_srt(texts: list[str], fit: list[dict], output: Path) -> list[dict]:
    cues = []
    blocks = []
    for i, (text, row) in enumerate(zip(texts, fit), 1):
        shot_start = (i - 1) * SHOT_SECONDS
        voice_start = float(row["voice_start_seconds"])
        voice_end = float(row["voice_end_seconds"])
        cue_start = shot_start + max(0.0, voice_start - SUBTITLE_LEAD)
        cue_end = shot_start + voice_end + SUBTITLE_TAIL
        shot_end = shot_start + SHOT_SECONDS
        if cue_end >= shot_end - (MIN_CUT_GAP / 2):
            raise RenderError(f"S{i:02d}: subtitle would approach the next shot cut too closely.")
        cue = {
            "shot": f"S{i:02d}",
            "start_seconds": round(cue_start, 3),
            "end_seconds": round(cue_end, 3),
            "voice_start_seconds": round(shot_start + voice_start, 3),
            "voice_end_seconds": round(shot_start + voice_end, 3),
            "shot_cut_seconds": round(shot_end, 3),
            "seconds_before_cut": round(shot_end - (shot_start + voice_end), 3),
            "text": text,
        }
        cues.append(cue)
        blocks.append(f"{i}\n{srt_stamp(cue_start)} --> {srt_stamp(cue_end)}\n{text}\n")
    output.write_text("\n".join(blocks), encoding="utf-8")
    return cues


def build_narration(work: Path) -> tuple[Path, list[dict]]:
    temp = work / "audio-segments"
    temp.mkdir(parents=True, exist_ok=True)
    sources = [AUDIO_DIR / f"S{i:02d}.mp3" for i in range(1, 31)]
    missing = [p.name for p in sources if not p.is_file()]
    if missing:
        raise RenderError("Missing approved narration clips: " + ", ".join(missing))

    reports: list[dict] = []
    wavs: list[Path] = []
    for i, source in enumerate(sources, 1):
        source_seconds = duration(source)
        clean = temp / f"S{i:02d}-edge-trimmed.wav"
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
             "-af", edge_trim_filter(), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(clean)])
        speech_seconds = duration(clean)
        if speech_seconds <= 0 or source_seconds > 15.0:
            raise RenderError(f"{source.name}: unexpected source or edge-trimmed duration.")
        speed = max(1.0, speech_seconds / VOICE_LIMIT)
        if speed > MAX_ATEMPO:
            raise RenderError(
                f"{source.name}: needs {speed:.3f}x to fit {VOICE_LIMIT:.2f}s; "
                f"exceeds the safe {MAX_ATEMPO:.2f}x ceiling. Rewrite or resynthesize this line."
            )
        tempo_file = temp / f"S{i:02d}-tempo.wav"
        tempo_filters = []
        if speed > 1.001:
            tempo_filters.append(f"atempo={speed:.6f}")
        tempo_filters.append("asetpts=PTS-STARTPTS")
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(clean),
             "-af", ",".join(tempo_filters), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
             str(tempo_file)])
        segment = temp / f"S{i:02d}.wav"
        # Delay in a second pass. atempo may emit negative initial PTS; normalizing
        # inside a single filter graph can otherwise shorten or erase the lead-in.
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(tempo_file),
             "-af", segment_pad_filter(),
             "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", "-t", "6", str(segment)])
        voice_start, voice_end = pcm_voice_bounds(segment)
        end_gap = SHOT_SECONDS - voice_end
        if voice_start < VOICE_LEAD - 0.04 or end_gap < MIN_CUT_GAP:
            raise RenderError(
                f"{source.name}: measured voice window {voice_start:.3f}-{voice_end:.3f}s "
                f"leaves only {end_gap:.3f}s before the shot cut."
            )
        row = {
            "shot": f"S{i:02d}",
            "source_seconds": round(source_seconds, 3),
            "edge_trimmed_speech_seconds": round(speech_seconds, 3),
            "fit_speed": round(speed, 4),
            "voice_start_seconds": round(voice_start, 3),
            "voice_end_seconds": round(voice_end, 3),
            "shot_cut_seconds": SHOT_SECONDS,
            "silence_handling": "trim leading/trailing silence only; preserve internal phrase pauses",
            "seconds_before_cut": round(end_gap, 3),
            "padded_segment_seconds": round(duration(segment), 3),
        }
        reports.append(row)
        print(f"SYNC_PREFLIGHT {row['shot']} source={source_seconds:.3f}s trimmed={speech_seconds:.3f}s "
              f"tempo={speed:.3f}x voice={voice_start:.3f}-{voice_end:.3f}s "
              f"gap={end_gap:.3f}s", flush=True)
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


def video_packet_hash(path: Path) -> str:
    result = run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path),
                  "-map", "0:v:0", "-c:v", "copy", "-f", "hash", "-hash", "sha256", "-"])
    match = re.search(r"SHA256=([0-9a-fA-F]{64})", result.stdout)
    if not match:
        raise RenderError(f"Could not compute video packet hash for {path}")
    return match.group(1).lower()


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-root", type=Path, required=True,
                        help="Root containing the reviewed repaired candidate MP4")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RenderError("ffmpeg and ffprobe are required.")

    source_video = locate_source_film(args.artifact_root)
    source_probe = probe(source_video)
    source_duration = float(source_probe.get("format", {}).get("duration", 0))
    if abs(source_duration - TARGET_SECONDS) > 0.2:
        raise RenderError(f"Reviewed source film is {source_duration:.3f}s, expected 180s.")
    if not any(s.get("codec_type") == "video" for s in source_probe.get("streams", [])):
        raise RenderError("Reviewed candidate contains no video stream.")
    source_video_hash = video_packet_hash(source_video)

    work = args.output.parent / "work"
    work.mkdir(parents=True, exist_ok=True)
    narration, fit = build_narration(work)
    audio_master = work / "narration_180s_sync.m4a"
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(narration),
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=7", "-c:a", "aac", "-b:a", "160k",
         "-t", "180", "-movflags", "+faststart", str(audio_master)])
    fit = measure_encoded_audio(audio_master, work, fit)
    source_texts = read_srt_text(SOURCE_SRT)
    synced_srt = work / "voiceover-v2-synced.srt"
    cues = build_synced_srt(source_texts, fit, synced_srt)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source_video),
         "-i", str(audio_master), "-i", str(synced_srt),
         "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0", "-c:v", "copy", "-c:a", "copy",
         "-c:s", "mov_text", "-metadata:s:s:0", "language=zho", "-t", "180",
         "-movflags", "+faststart", str(args.output)])
    final_probe = probe(args.output)
    final_duration = float(final_probe.get("format", {}).get("duration", 0))
    types = {s.get("codec_type") for s in final_probe.get("streams", [])}
    if abs(final_duration - TARGET_SECONDS) > 0.2 or not {"video", "audio", "subtitle"}.issubset(types):
        raise RenderError(f"Final QC failed: duration={final_duration:.3f}s streams={sorted(types)}")
    output_video_hash = video_packet_hash(args.output)
    if output_video_hash != source_video_hash:
        raise RenderError("Video packet hash changed; picture stream must remain byte-identical.")

    sync_report = {
        "status": "PASS",
        "project_id": "episode-42-wu-yitian-redesign-v2",
        "source_video": {"file": source_video.name, "sha256": digest(source_video),
                          "video_packet_sha256": source_video_hash, "duration_seconds": round(source_duration, 3)},
        "output_video_packet_sha256": output_video_hash,
        "visual_stream_unchanged": True,
        "agnes_calls": 0,
        "narration_voice_id": "voice-09",
        "policy": {
            "shot_seconds": SHOT_SECONDS,
            "voice_limit_seconds": VOICE_LIMIT,
            "minimum_voice_to_cut_gap_seconds": MIN_CUT_GAP,
            "maximum_tempo": MAX_ATEMPO,
            "speech_detection_threshold_dbfs": ACTIVITY_THRESHOLD_DB,
            "silence_handling": "trim leading/trailing silence only; preserve internal phrase pauses",
            "subtitle_timing": "per-shot measured voice bounds with short readable lead/tail",
        },
        "shots": fit,
        "subtitle_cues": cues,
        "final": {"file": args.output.name, "sha256": digest(args.output), "bytes": args.output.stat().st_size,
                   "duration_seconds": round(final_duration, 3),
                   "streams": {x: next(s.get("codec_name") for s in final_probe["streams"] if s.get("codec_type") == x)
                               for x in sorted(types)},
                   "subtitle_file": args.output.with_suffix(".srt").name},
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    sync_path = args.output.with_suffix(".audio-sync.json")
    sync_path.write_text(json.dumps(sync_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    technical = {
        "project_id": sync_report["project_id"],
        "source_video": sync_report["source_video"],
        "video_packet_sha256_unchanged": output_video_hash,
        "audio_sync": {"status": "PASS", "shots": len(fit), "minimum_seconds_before_cut":
                       round(min(row["seconds_before_cut"] for row in fit), 3),
                       "maximum_fit_speed": max(row["fit_speed"] for row in fit),
                       "subtitle_cues": len(cues)},
        "final": sync_report["final"],
        "human_review": "timing verified from decoded audio activity; full listening and full-motion editorial review still required",
    }
    args.output.with_suffix(".technical-report.json").write_text(
        json.dumps(technical, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    shutil.copy2(synced_srt, args.output.with_suffix(".srt"))
    print(f"NARRATION_SYNC_PASS {args.output} duration={final_duration:.3f}s "
          f"min_cut_gap={technical['audio_sync']['minimum_seconds_before_cut']:.3f}s "
          f"video_unchanged={output_video_hash}", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RenderError, subprocess.CalledProcessError, OSError, ValueError) as exc:
        print(f"SAFE_STOP: {exc}", file=__import__("sys").stderr, flush=True)
        raise SystemExit(2)
