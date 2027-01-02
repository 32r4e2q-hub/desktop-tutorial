#!/usr/bin/env python3
"""第56期「去 AI 味」胶片化后期＋原创背景音乐混音（CI 内执行，紧接 generate.py --render-only 之后）。

  - 细密胶片颗粒（时间+空间变化）打散 AI 生成画面过度平滑的纹理
  - 轻暗角 + 收饱和 + 微冷灰蓝色彩平衡，去除塑料感与过饱和霓虹
  - 柔和高光滚降，保留实用光源与皮肤真实纹理
  - 混入 make_bgm.py 原创程序化低音悬疑配乐（旁白期间自动闪避，48kHz 立体声）
处理后原子替换交付 MP4，重跑 qc.py 硬校验，并同步 results.json 的交付 SHA-256/字节数。
所有改动在 CI 内提交回分支并记录在 qa/film-finish.json 与 qa/bgm-report.json。
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILM_NAME = "乔迪案_九岁被偷窥的十年_三分钟_带声音.mp4"
FINAL = ROOT / "交付" / FILM_NAME
SOURCES = ROOT / "work" / "jodi2007" / "sources"
BGM = ROOT / "work" / "jodi2007" / "bgm.wav"
RESULTS = HERE / "results.json"

# 细颗粒 + 轻暗角 + 低饱和冷灰蓝，克制不糊字幕
FILM_GRADE = (
    "noise=alls=2.4:allf=t+u,"
    "vignette=angle=PI/7,"
    "eq=contrast=0.985:brightness=0.004:saturation=0.93,"
    "colorbalance=rs=-0.008:gs=-0.003:bs=0.007:rm=-0.006:bm=0.005"
)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def probe(path: Path) -> dict:
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)
    ], text=True))


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True,
                                   stderr=subprocess.STDOUT, timeout=120)


def main() -> int:
    if not FINAL.is_file():
        raise SystemExit(f"缺少待后期成片：{FINAL}")
    if not BGM.is_file():
        raise SystemExit(f"缺少原创配乐 {BGM}；请先运行 make_bgm.py（用户要求本期必须配乐）")
    before_sha = digest(FINAL)
    before_bytes = FINAL.stat().st_size
    bgm_sha = digest(BGM)
    tmp = FINAL.with_suffix(".film_finish.mp4")

    # 本 runner 的 ffmpeg 4.1 在「视频滤镜＋音频混流」单步编码时会静默截断末尾约 2s 音频
    # （与 render.py 中记录的同款坑一致），因此拆成三步：纯视频胶片化 → 独立 180s 音频总线 → 无损封装。
    graded = FINAL.with_name(FINAL.stem + ".graded.mp4")
    audio_bus = FINAL.with_name(FINAL.stem + ".audio-bus.m4a")
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-threads", "2",
        "-i", str(FINAL), "-an", "-vf", FILM_GRADE,
        "-t", "180", "-frames:v", "4320", "-r", "24", "-vsync", "cfr",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(graded),
    ], check=True)

    # 旁白+轻量音效（母版）与原创配乐混音；amix 在本 runner 的 ffmpeg 4.1 默认除以 2，
    # 因此 volume=2.0 补偿，保证旁白电平不变，BGM 按 make_bgm.py 的自动闪避包络垫底。
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(FINAL), "-i", str(BGM),
        "-filter_complex",
        "[1:a]aresample=48000,apad,atrim=duration=180[bgm];"
        "[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=0,volume=2.0,"
        "apad,atrim=duration=180[aout]",
        "-map", "[aout]", "-vn",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", "180", str(audio_bus),
    ], check=True)
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(graded), "-i", str(audio_bus),
        "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", "-t", "180",
        "-movflags", "+faststart", str(tmp),
    ], check=True)
    graded.unlink(missing_ok=True)
    audio_bus.unlink(missing_ok=True)

    meta = probe(tmp)
    video = next(s for s in meta["streams"] if s.get("codec_type") == "video")
    audio = next(s for s in meta["streams"] if s.get("codec_type") == "audio")
    duration = float(meta["format"]["duration"])
    frames = int(video.get("nb_frames") or 0)
    if abs(duration - 180.0) > 0.04 or (video["width"], video["height"], video.get("avg_frame_rate")) != (1920, 1080, "24/1"):
        raise RuntimeError(f"胶片化后视频规格漂移：{duration}s {video['width']}x{video['height']} {video.get('avg_frame_rate')}")
    if int(audio.get("sample_rate", 0)) != 48_000:
        raise RuntimeError("混音后音频采样率不是 48000 Hz")
    audio_seconds = float(audio.get("duration") or 0.0)
    if abs(audio_seconds - 180.0) > 0.06:
        raise RuntimeError(f"混音后音频流时长是 {audio_seconds:.3f}s，应为 180.000s")

    # qc.py 要求成片同名的 .srt 边车；先准备临时边车再复检
    tmp_srt = tmp.with_suffix(".srt")
    srt_candidates = [FINAL.with_suffix(".srt"), FINAL.with_name(FILM_NAME.replace("_三分钟_带声音.mp4", "_Subtitles.srt"))]
    for candidate in srt_candidates:
        if candidate.is_file():
            tmp_srt.write_bytes(candidate.read_bytes())
            break
    subprocess.run([sys.executable, str(HERE / "qc.py"),
                    "--sources", str(SOURCES), "--film", str(tmp)], cwd=ROOT, check=True)
    tmp_srt.unlink(missing_ok=True)
    os.replace(tmp, FINAL)
    after_sha = digest(FINAL)
    after_bytes = FINAL.stat().st_size

    bgm_report_path = HERE / "qa" / "bgm-report.json"
    bgm_report = json.loads(bgm_report_path.read_text(encoding="utf-8")) if bgm_report_path.is_file() else {}
    bgm_info = {
        "status": "ORIGINAL_BGM_MIXED",
        "source": "production/jodi2007/make_bgm.py",
        "sha256": bgm_sha,
        "policy": "原创程序化D小调悬疑配乐，解说期间自动闪避，无第三方版权音频",
        "duck_gain_speech": bgm_report.get("duck_gain_speech"),
        "duck_gain_gap": bgm_report.get("duck_gain_gap"),
        "target_rms_dbfs": bgm_report.get("target_rms_dbfs"),
        "mix_note": "amix=2 默认归一化后 volume=2.0 补偿，旁白电平保持不变",
    }
    report = {
        "status": "FILM_FINISH_PASS",
        "filter": FILM_GRADE,
        "before": {"bytes": before_bytes, "sha256": before_sha},
        "after": {"bytes": after_bytes, "sha256": after_sha,
                  "duration_seconds": duration, "frames": frames,
                  "width": video["width"], "height": video["height"],
                  "fps": video.get("avg_frame_rate"),
                  "audio_sample_rate": int(audio["sample_rate"])},
        "bgm": bgm_info,
        "qc_rechecked": True,
        "human_visual_signoff_required": True,
    }
    qa_dir = HERE / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)
    (qa_dir / "film-finish.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    doc = json.loads(RESULTS.read_text(encoding="utf-8")) if RESULTS.is_file() else {}
    delivered = doc.setdefault("delivery", {}).setdefault("delivered", {})
    if FILM_NAME in delivered:
        delivered[FILM_NAME]["bytes"] = after_bytes
        delivered[FILM_NAME]["sha256"] = after_sha
    doc["film_finish"] = report
    doc["bgm_finish"] = bgm_info
    RESULTS.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if os.getenv("GITHUB_ACTIONS") == "true":
        git("config", "user.name", "github-actions[bot]")
        git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
        paths = [
            str(FINAL.relative_to(ROOT)),
            str((ROOT / "交付" / "乔迪案_九岁被偷窥的十年_Subtitles.srt").relative_to(ROOT)),
            str(FINAL.with_suffix(".srt").relative_to(ROOT)),
            str((ROOT / "交付" / "乔迪案_九岁被偷窥的十年_Cover.jpg").relative_to(ROOT)),
            str((ROOT / "交付" / "乔迪案_九岁被偷窥的十年_Technical_Report.json").relative_to(ROOT)),
            str(RESULTS.relative_to(ROOT)),
            str((qa_dir / "film-finish.json").relative_to(ROOT)),
            str((qa_dir / "bgm-report.json").relative_to(ROOT)),
            str((qa_dir / "qc-report.json").relative_to(ROOT)),
        ]
        git("add", "-f", "--", *[p for p in paths if (ROOT / p).is_file()])
        if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode:
            git("commit", "-m", "jodi2007: 胶片化去AI味后期与原创配乐混音")
            for attempt in range(3):
                try:
                    git("push", "origin", "arena/ewha2002-desktop-tutorial")
                    break
                except subprocess.CalledProcessError:
                    if attempt == 2:
                        raise
                    git("pull", "--rebase", "origin", "arena/ewha2002-desktop-tutorial")
    print(f"FILM_FINISH_PASS {after_bytes}B sha256={after_sha} BGM={bgm_sha[:16]}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
