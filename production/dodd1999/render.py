#!/usr/bin/env python3
"""《澳洲海莉案：一枚耳环，十八年悬案告破》—— 确定性 180 秒成片（模板由 production/templates/render.py 生成；内容只写在 build_story.py 里）。

只接受 results.json 里登记过、SHA-256 对得上的 Agnes 2.5 Flash 720P 片段 + 每镜一条 TTS；
缺任何一镜都直接报错，绝不用静帧/幻灯片顶替。输出成片、SRT、Technical_Report.json 与 QA 抽帧。
字幕、钩子大字、金色注释全部走仓库共享的 gwangju_style.py（从仓库根 production/ 导入，不拷贝）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FPS = 24
RATE = 48_000
# 响度：第三十三期实测 −22.8 dB 太轻（用户可听感差异明显），交付版是在混音后统一加 +19 dB
# 再压一道限幅修好的。这里把同一道处理放回渲染流程（第三十四期起），免得每次出片后再手工补，
# 也免得技术报告与实际响度不一致。
LOUDNESS_GAIN_DB = 19
LOUDNESS_LIMIT = 0.60
# 结尾渐黑（本片专属，可按需增删）：镜头号 -> (在结束前多少秒开始淡出, 淡出时长秒)。
# 默认只给最后一镜 S30（片尾标题在渐黑中压暗收场）；别的镜头的情绪停顿靠剪辑与音效做。
END_FADES = {"S30": (0.8, 0.8)}
# Agnes 2.5 Flash 最长只接受 12 秒来源；镜头窗口超过 12 秒时，渲染会以克隆最后一帧补齐（最多 2 秒），
# 并在日志里打印 SHORT-SOURCE 警告。超过 2 秒的不足仍然直接报错，绝不静默拉伸/变格。
SOURCE_SHORTFALL_TOLERANCE = 2.0


def normalized_video_filter(shot_id: str, shot_start: float,
                            target_seconds: float, frame_count: int,
                            shortfall: float = 0.0,
                            crop_left: int = 0, crop_width: int = 0) -> str:
    """Build a shot's normalized picture filter (global anti-flicker grade only)."""
    if frame_count != round(target_seconds * FPS):
        raise ValueError(f"{shot_id}: frame count does not match its target duration")
    # 2026-12-05：S04/S29 的 720P 源片把 4:3 画面塞进 16:9，左右各留纯黑边，放大到 1080P
    # 就成了横屏里套竖框。黑边在 main() 里按源片实测（detect_pillarbox），命中后在这里裁掉。
    # 先按源尺寸裁掉源片自带的黑边，再等比放大；直接对 720P 先放大后裁会把黑边的
    # 编码过渡带一起放大（2026-12-05：那样裁完仍残留 ~14px 灰带）。
    base = "deflicker=size=61:mode=am,hqdn3d=3:2:9:9,"
    if crop_width > 0:
        base += f"crop={crop_width}:ih:{crop_left}:0,"
    base += (f"scale=1920:1080:flags=lanczos,fps={FPS},"
             "eq=contrast=0.97:brightness=0.018:saturation=0.94")
    if shortfall > 0:
        print(f"SHORT-SOURCE {shot_id}: source is {shortfall:.3f}s under the {target_seconds:.1f}s window; "
              f"holding the last frame (tolerance {SOURCE_SHORTFALL_TOLERANCE:.1f}s)", flush=True)
        base += f",tpad=stop_mode=clone:stop_duration={shortfall + 0.05:.3f}"
    vf = (f"{base},trim=duration={target_seconds:.6f},setpts=PTS-STARTPTS,"
          "setsar=1,format=yuv420p")
    fade = END_FADES.get(shot_id)
    if fade:
        offset, fade_duration = fade
        # 只做画面渐隐；文字层由 presentation.hooks / explainers / end_title 承担，不新增后期大字。
        vf += f",fade=t=out:st={max(0.0, target_seconds - offset):.3f}:d={fade_duration:.3f}"
    return vf


def detect_pillarbox(path: Path) -> tuple[int, int]:
    """Return (left, width) of the real picture inside a pillarboxed source, else (0, 0).

    2026-12-05：Agnes 偶尔把 4:3 画面塞进 16:9 输出，左右各留一条纯黑竖条，放大到 1080P
    后就出现「横屏套竖框」。判定标准是**左右两侧都成片黑**（不是单列最暗），再要求中间
    剩余画面 ≥4:3；这样夜戏（S29，全片内容列平均亮度只有 8–22）不会被误裁。
    """
    info = probe(path)
    stream = next((x for x in info["streams"] if x.get("codec_type") == "video"), None)
    if not stream:
        return 0, 0
    width, height = int(stream["width"]), int(stream["height"])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "3", "-i", str(path), "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    if len(raw) != width * height:
        return 0, 0
    dark = 7          # 内容列最暗的镜头（S29 夜路）也在 8 以上，纯黑边在 3–6
    min_band = 8      # 少于 8 像素的暗条视为编码边缘，不算 pillarbox

    def column_mean(x: int) -> float:
        return sum(raw[y * width + x] for y in range(0, height, 4)) / (height // 4)

    means = [column_mean(x) for x in range(width)]
    left = 0
    while left < width // 4 and means[left] < dark:
        left += 1
    right = width - 1
    while right > width * 3 // 4 and means[right] < dark:
        right -= 1
    right_band = width - 1 - right
    if left < min_band or right_band < min_band:
        return 0, 0
    # pillarbox 一定左右对称；单侧暗（夜戏一边压暗）不能裁，否则会切掉真实画面。
    if abs(left - right_band) > max(16, int(0.12 * max(left, right_band))):
        return 0, 0
    picture = right - left + 1
    if picture / height < 4 / 3 - 0.06:
        return 0, 0
    # 黑边到画面的边界会糊一两像素（暗带 <阈值但其实仍是黑）：向内收 2 像素，
    # 宁肯少 2 列边缘画面，也不要把黑边带进 1080P（放大近 2 倍，2px 就变 4px 灰条）。
    left = left + 2
    picture = picture - 4
    if picture % 2:
        left += 1
        picture -= 2
    return left, picture


def run(args: list[object], capture: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run([str(x) for x in args], check=True, text=capture, capture_output=capture)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def probe(path: Path) -> dict:
    result = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path], True)
    return json.loads(result.stdout)


def duration(path: Path) -> float:
    return float(probe(path)["format"]["duration"])


def srt_time(seconds: float) -> str:
    ms = max(0, round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1_000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def ffmpeg_escape(path: Path) -> str:
    return str(path.resolve()).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


# 默认画面文字层：光州胶带案风格已固化为仓库共享模板。
sys.path.insert(0, str(ROOT / "production"))
from gwangju_style import ass_time, ass_escape, caption_lines, ass_caption, write_ass  # noqa: E402


def write_cover_ass(path: Path, title: str, subtitle: str) -> None:
    """Lay clean, legible title type over a real frame from this film (never a reference PNG)."""
    rows = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080",
        "WrapStyle: 2", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: CoverTitle,Noto Sans CJK SC,144,&H0000C8FF,&H00FFFFFF,&H00000000,&HAA000000,-1,0,0,0,100,100,0,0,1,6,2,2,100,100,188,1",
        "Style: CoverSubtitle,Noto Sans CJK SC,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&HAA000000,0,0,0,0,100,100,0,0,1,3,1,8,100,100,64,1",
        "Style: CoverAI,Noto Sans CJK SC,30,&H99FFFFFF,&H00FFFFFF,&H00000000,&HAA000000,0,0,0,0,100,100,0,0,1,1.6,0.5,7,34,34,26,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 1,0:00:00.00,0:00:02.00,CoverSubtitle,,0,0,0,,{{\\q2\\fad(0,0)}}{ass_escape(subtitle)}",
        f"Dialogue: 2,0:00:00.00,0:00:02.00,CoverTitle,,0,0,0,,{{\\q2\\fad(0,0)}}{ass_escape(title)}",
        "Dialogue: 3,0:00:00.00,0:00:02.00,CoverAI,,0,0,0,,AI动画情景重现 · 非真实影像",
    ]
    path.write_text("\n".join(rows) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()

    story = json.loads((HERE / "story.json").read_text(encoding="utf-8"))
    results = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    manifest_path = HERE / "audio" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    audio_rows = {row["id"]: row for row in manifest.get("clips", [])}
    if len(audio_rows) != len(story["shots"]):
        raise RuntimeError("Need exactly one verified narration clip for each of the 30 shots")
    if manifest.get("voice") != story["narration_spec"]["voice_id"]:
        raise RuntimeError("Narration manifest does not use the story's selected voice")

    args.work.mkdir(parents=True, exist_ok=True)
    sfx_dir = args.work / "sfx"
    subprocess.run([sys.executable, str(HERE / "build_sfx.py"), "--output", str(sfx_dir)],
                   cwd=ROOT, check=True)
    sfx_manifest = json.loads((sfx_dir / "manifest.json").read_text(encoding="utf-8"))
    sfx_rows = {row["id"]: row for row in sfx_manifest.get("clips", [])}
    if len(sfx_rows) != len(story["shots"]) or "no BGM" not in sfx_manifest.get("policy", ""):
        raise RuntimeError("Need exactly 30 scripted SFX clips and no BGM")
    segments = args.work / "segments"
    segments.mkdir(parents=True, exist_ok=True)
    video_list = args.work / "video-concat.txt"
    audio_list = args.work / "audio-concat.txt"
    srt = args.output.with_suffix(".srt")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    video_entries, audio_entries, cues, technical = [], [], [], []

    for shot in story["shots"]:
        sid = shot["id"]
        target = float(shot["duration"])
        frames = round(target * FPS)
        record = results.get("shots", {}).get(sid, {})
        source = args.sources / f"{sid}.mp4"
        if record.get("status") != "completed" or not source.is_file():
            raise RuntimeError(f"{sid}: no completed, retrieved Agnes source; refusing a still substitute")
        if record.get("request_hash") != __import__("generate").request_hash(story, shot):
            raise RuntimeError(f"{sid}: request hash differs from the approved storyboard")
        if record.get("sha256") != digest(source) or record.get("bytes") != source.stat().st_size:
            raise RuntimeError(f"{sid}: source SHA-256/size differs from its Agnes receipt")
        source_probe = probe(source)
        video = next((s for s in source_probe["streams"] if s.get("codec_type") == "video"), None)
        if not video:
            raise RuntimeError(f"{sid}: source has no video stream")
        source_duration = float(source_probe["format"]["duration"])
        width, height = int(video["width"]), int(video["height"])
        shortfall = max(0.0, target - source_duration)
        if shortfall > SOURCE_SHORTFALL_TOLERANCE or width < 640 or height < 360:
            raise RuntimeError(f"{sid}: source too short or too small ({source_duration:.3f}s, {width}x{height}; "
                               f"shortfall tolerance {SOURCE_SHORTFALL_TOLERANCE:.1f}s)")
        crop_left, crop_width = (0, 0)
        if abs(width / height - 16 / 9) > 0.015:
            raise RuntimeError(f"{sid}: source aspect ratio is not 16:9; refusing to distort/crop")
        # 4:3 塞进 16:9 的源片：像素是 16:9，画面两侧却是纯黑边。检测命中就裁掉，
        # 否则成片里会出现「横屏套竖框」。裁完仍是 16:9 等比放大，不拉伸。
        crop_left, crop_width = detect_pillarbox(source)
        if crop_width:
            print(f"PILLARBOX {sid}: source {width}x{height} has black side bars; "
                  f"cropping to x={crop_left} width={crop_width} before upscale", flush=True)

        normalized = segments / f"{sid}.mp4"
        vf = normalized_video_filter(sid, float(shot["start"]), target, frames, shortfall,
                                     crop_left, crop_width)
        filter_args = ["-vf", vf, "-map", "0:v:0"]
        run(["ffmpeg", "-y", "-v", "error", "-threads", "2", "-i", source,
             *filter_args, "-an", "-frames:v", frames, "-r", FPS,
             "-vsync", "cfr", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
             "-movflags", "+faststart", normalized])
        video_entries.append(f"file '{normalized.resolve()}'")

        arow = audio_rows.get(sid)
        narration = HERE / "audio" / (arow.get("file", "") if arow else "")
        if not arow or not narration.is_file() or arow.get("text") != shot["narration"]:
            raise RuntimeError(f"{sid}: missing narration or narration text mismatch")
        if arow.get("sha256") != digest(narration) or arow.get("voice_id") != manifest["voice"]:
            raise RuntimeError(f"{sid}: narration checksum/voice provenance mismatch")
        raw_duration = duration(narration)
        speed = max(1.0, raw_duration / target)
        if speed > 1.55 + 1e-9:
            raise RuntimeError(f"{sid}: speech needs {speed:.3f}x, beyond the 1.55x limit")
        # Strip the TTS lead-in silence first: otherwise every caption cue runs ~0.3s ahead
        # of the spoken word and the last line can spill past its shot window.
        speech = segments / f"{sid}.speech.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", narration, "-vn", "-af",
             "silenceremove=start_periods=1:start_duration=0:start_threshold=-50dB:start_silence=0.06,"
             f"atempo={speed:.6f}", "-ar", RATE, "-ac", 2, "-c:a", "pcm_s16le", speech])
        speech_seconds = duration(speech)
        if speech_seconds > target:
            extra = speech_seconds / target
            if speed * extra > 1.55 + 1e-9:
                raise RuntimeError(f"{sid}: speech cannot fit even at 1.55x")
            run(["ffmpeg", "-y", "-v", "error", "-i", speech, "-vn", "-af",
                 f"atempo={extra:.6f}", "-ar", RATE, "-ac", 2, "-c:a", "pcm_s16le", speech])
            speech_seconds = duration(speech)
        sfx_record = sfx_rows.get(sid, {})
        sfx_path = sfx_dir / sfx_record.get("file", "missing.wav")
        if (not sfx_path.is_file() or sfx_record.get("script_note") != shot["sound_design"]
                or sfx_record.get("sha256") != digest(sfx_path)
                or abs(float(sfx_record.get("seconds", 0)) - target) > 1e-9):
            raise RuntimeError(f"{sid}: scripted SFX file/hash/timing mismatch")
        wav = segments / f"{sid}.wav"
        # Pad narration to the exact shot window, mix only restrained scripted SFX underneath,
        # then trim to the exact shot length. No generated-video audio or BGM enters the mix.
        # This runner's pinned FFmpeg 4.1 build predates amix's ``normalize`` option.
        # Its default normalization divides two inputs by their count, so restore that
        # factor immediately after amix to retain the intended voice + quiet-SFX gain.
        mix_filter = (
            f"[0:a]apad,atrim=duration={target:.6f},volume=1.0[voice];"
            f"[1:a]atrim=duration={target:.6f},volume=0.35[sfx];"
            f"[voice][sfx]amix=inputs=2:duration=first:dropout_transition=0,volume=2.0,"
            f"alimiter=limit=0.98,atrim=duration={target:.6f}[a]"
        )
        run(["ffmpeg", "-y", "-v", "error", "-i", speech, "-i", sfx_path,
             "-filter_complex", mix_filter, "-map", "[a]", "-ar", RATE, "-ac", 2,
             "-c:a", "pcm_s16le", wav])
        segment_seconds = duration(wav)
        if abs(segment_seconds - target) > 0.02:
            raise RuntimeError(f"{sid}: narration segment is {segment_seconds:.3f}s, expected {target:.3f}s")
        audio_entries.append(f"file '{wav.resolve()}'")
        cues.append((float(shot["start"]),
                     float(shot["start"]) + min(target - 0.04, speech_seconds), shot["narration"]))
        technical.append({"id": sid, "source_pillarbox_crop": ({"left": crop_left, "width": crop_width}
                                                              if crop_width else None),
                          "target_seconds": target, "target_frames": frames,
                          "source_seconds": round(source_duration, 3), "source_size": [width, height],
                          "source_sha256": record["sha256"], "narration_seconds": round(raw_duration, 3),
                          "narration_atempo": round(speed, 4)})

    video_list.write_text("\n".join(video_entries) + "\n", encoding="utf-8")
    audio_list.write_text("\n".join(audio_entries) + "\n", encoding="utf-8")
    srt.write_text("\n".join(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{text}\n"
                                  for i, (a, b, text) in enumerate(cues, 1)), encoding="utf-8")
    ass = args.work / "subtitles.ass"
    pres = story["presentation"]
    write_ass(
        ass, cues, pres.get("highlight_phrases", []),
        (pres.get("end_title", ""), pres.get("end_subtitle", ""),
         float(pres.get("title_start", 174.6)), float(pres.get("title_end", 179.5)))
        if pres.get("end_title") else None,
        pres.get("onscreen_label", ""), pres.get("hooks", []), pres.get("explainers", []),
    )
    silent = args.work / "picture-only.mp4"
    audio_mix = args.work / "audio-mix.wav"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", video_list,
         "-c", "copy", "-an", "-movflags", "+faststart", silent])
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", audio_list,
         "-c:a", "pcm_s16le", "-ar", RATE, "-ac", 2, audio_mix])
    audio_mix_seconds = duration(audio_mix)
    if abs(audio_mix_seconds - 180.0) > 0.02:
        # Force the narration/SFX bus to the full 180s so no line or tail can be clipped.
        run(["ffmpeg", "-y", "-v", "error", "-i", audio_mix, "-af", "apad",
             "-t", "180.0", "-ar", RATE, "-ac", 2, "-c:a", "pcm_s16le", audio_mix])
        audio_mix_seconds = duration(audio_mix)
    if abs(audio_mix_seconds - 180.0) > 0.05:
        raise RuntimeError(f"Audio mix is {audio_mix_seconds:.3f}s; the master must be 180.000s")

    subtitle_filter = f"subtitles='{ffmpeg_escape(ass)}'"
    picture_filter = subtitle_filter
    # Encode picture and narration/SFX mix separately and then stream-copy them together.
    # On the runner's older ffmpeg a single combined encode silently dropped the last ~2s of
    # audio (177.834s instead of 180.000s), which clipped the closing question.
    picture = args.work / "picture-subbed.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-threads", "2", "-i", silent,
         "-vf", picture_filter, "-an", "-t", "180", "-frames:v", 180 * FPS,
         "-r", FPS, "-vsync", "cfr", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
         "-maxrate", "3200k", "-bufsize", "6400k", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", picture])
    audio_bus = args.work / "audio-bus.m4a"
    run(["ffmpeg", "-y", "-v", "error", "-i", audio_mix, "-af",
         f"apad,volume={LOUDNESS_GAIN_DB}dB,alimiter=limit={LOUDNESS_LIMIT}:level=disabled", "-t", "180",
         "-c:a", "aac", "-b:a", "192k", "-ar", RATE, "-ac", 2, audio_bus])
    run(["ffmpeg", "-y", "-v", "error", "-i", picture, "-i", audio_bus,
         "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", "-t", "180",
         "-movflags", "+faststart", args.output])
    print(f"PICTURE {duration(picture):.3f}s  AUDIO_MIX {audio_mix_seconds:.3f}s  MUXED {duration(args.output):.3f}s",
          flush=True)
    # GitHub rejects a single file over 100 MB; a 3-minute 1080p master must fit comfortably.
    size_mb = args.output.stat().st_size / (1024 * 1024)
    if size_mb > 95:
        raise RuntimeError(f"Final master is {size_mb:.1f} MB; cap the bitrate before delivering")

    pcm = probe(args.output)
    audio_stream = next((s for s in pcm["streams"] if s.get("codec_type") == "audio"), None)
    if audio_stream is None:
        raise RuntimeError("Master has no audio stream")
    audio_seconds = float(audio_stream.get("duration") or 0.0)
    if abs(audio_seconds - 180.0) > 0.06:
        raise RuntimeError(f"Master audio stream is {audio_seconds:.3f}s, expected 180.000s")

    film_name = str(story.get("film_name") or args.output.name)
    stem = film_name[: -len("_三分钟_带声音.mp4")] if film_name.endswith("_三分钟_带声音.mp4") else Path(film_name).stem
    cover_text = pres.get("cover_text") or ""
    end_title = pres.get("end_title") or ""
    if not cover_text or not end_title:
        raise RuntimeError("presentation.cover_text / presentation.end_title 必须在 build_story.py 里填好，渲染才生成封面")
    cover = args.output.parent / f"{stem}_Cover.jpg"
    cover_ass = args.work / "cover.ass"
    write_cover_ass(cover_ass, cover_text, end_title)
    cover_filter = f"setpts=PTS-STARTPTS,subtitles='{ffmpeg_escape(cover_ass)}'"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "2", "-i", silent,
         "-vf", cover_filter, "-frames:v", 1, "-q:v", 2, cover])
    if not cover.is_file() or cover.stat().st_size < 10_000:
        raise RuntimeError("Cover must be a real 1080p frame from the rendered film with the post-production title")

    def measure_loudness(path: Path) -> dict:
        output = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
                                 "-map", "0:a", "-af", "volumedetect", "-f", "null", os.devnull],
                                capture_output=True, text=True).stderr
        values = {}
        for key, name in (("mean_volume_db", "mean_volume"), ("max_volume_db", "max_volume")):
            match = re.search(rf"{name}: (-?\d+(?:\.\d+)?) dB", output)
            values[key] = float(match.group(1)) if match else None
        return values

    report = {"film": str(args.output), "duration_seconds": 180, "width": 1920, "height": 1080,
              "audio_mix_seconds": round(audio_mix_seconds, 3), "audio_stream_seconds": round(audio_seconds, 3),
              "fps": FPS, "frames": 180 * FPS,
              "anti_flicker": "all shots: deflicker=size=61:mode=am,hqdn3d=3:2:9:9,eq=contrast=0.97:brightness=0.018:saturation=0.94; no legacy frame gamma/blend spikes; no strobe/flash transitions",
              "audio": "shot-locked Mandarin narration plus scripted procedural SFX only; no BGM",
              "loudness": {"measured_with": "ffmpeg -map 0:a -af volumedetect", **measure_loudness(args.output),
                           "processing": f"volume=+{LOUDNESS_GAIN_DB}dB 后接 alimiter=limit={LOUDNESS_LIMIT}:level=disabled，视频流 copy 未重编码"},
              "sfx_manifest": str((sfx_dir / "manifest.json").relative_to(ROOT)),
              "cover": str(cover), "cover_sha256": digest(cover),
              "cover_source": "frame at 2 seconds from the rendered picture-only film; ASS title overlay",
              "subtitle_file": str(srt), "shots": technical}
    report_path = args.work / "technical-report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("FIRST_CUT_READY", args.output, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
