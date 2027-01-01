#!/usr/bin/env python3
"""第55期「去 AI 味」胶片化后期（CI 内执行，紧接 generate.py --render-only 之后）。

只做统一质感处理，不改变叙事、字幕、时长、帧数、分辨率与音频：
  - 细密胶片颗粒（时间+空间变化）打散 AI 生成画面过度平滑的纹理
  - 轻暗角 + 收饱和 + 微冷灰蓝色彩平衡，去除塑料感与过饱和霓虹
  - 柔和高光滚降，保留实用光源与皮肤真实纹理
处理后原子替换交付 MP4，重跑 qc.py 硬校验，并同步 results.json 的交付 SHA-256/字节数。
未经主创授权不改母版以外的内容；所有改动在 CI 内提交回分支并记录在 qa/film-finish.json。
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
FILM_NAME = "蒙古女郎炸尸案_388块碎骨却一滴血都没有_三分钟_带声音.mp4"
FINAL = ROOT / "交付" / FILM_NAME
SOURCES = ROOT / "work" / "altantuya2006" / "sources"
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
    before_sha = digest(FINAL)
    before_bytes = FINAL.stat().st_size
    tmp = FINAL.with_suffix(".film_finish.mp4")

    # 音频原样拷贝，保证 48kHz 与旁白字节完全不变
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(FINAL),
        "-vf", FILM_GRADE,
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-r", "24", "-frames:v", "4320",
        "-c:a", "copy",
        "-movflags", "+faststart", str(tmp),
    ]
    subprocess.run(cmd, check=True)

    meta = probe(tmp)
    video = next(s for s in meta["streams"] if s.get("codec_type") == "video")
    audio = next(s for s in meta["streams"] if s.get("codec_type") == "audio")
    duration = float(meta["format"]["duration"])
    frames = int(video.get("nb_frames") or 0)
    if abs(duration - 180.0) > 0.04 or (video["width"], video["height"], video.get("avg_frame_rate")) != (1920, 1080, "24/1"):
        raise RuntimeError(f"胶片化后视频规格漂移：{duration}s {video['width']}x{video['height']} {video.get('avg_frame_rate')}")
    if int(audio.get("sample_rate", 0)) != 48_000:
        raise RuntimeError("胶片化后音频采样率不是 48000 Hz")

    # qc.py 要求成片同名的 .srt 边车；先准备临时边车再复检
    tmp_srt = tmp.with_suffix(".srt")
    srt_candidates = [FINAL.with_suffix(".srt"), FINAL.with_name(FILM_NAME.replace("_三分钟_带声音.mp4", "_Subtitles.srt"))]
    for candidate in srt_candidates:
        if candidate.is_file():
            tmp_srt.write_bytes(candidate.read_bytes())
            break
    # 复检源片 SHA 与成片规格/字幕/语音能量；通过后才原子替换交付文件
    subprocess.run([sys.executable, str(HERE / "qc.py"),
                    "--sources", str(SOURCES), "--film", str(tmp)], cwd=ROOT, check=True)
    tmp_srt.unlink(missing_ok=True)
    os.replace(tmp, FINAL)
    after_sha = digest(FINAL)
    after_bytes = FINAL.stat().st_size

    report = {
        "status": "FILM_FINISH_PASS",
        "filter": FILM_GRADE,
        "before": {"bytes": before_bytes, "sha256": before_sha},
        "after": {"bytes": after_bytes, "sha256": after_sha,
                  "duration_seconds": duration, "frames": frames,
                  "width": video["width"], "height": video["height"],
                  "fps": video.get("avg_frame_rate"),
                  "audio_sample_rate": int(audio["sample_rate"])},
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
    RESULTS.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if os.getenv("GITHUB_ACTIONS") == "true":
        git("config", "user.name", "github-actions[bot]")
        git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
        paths = [
            str(FINAL.relative_to(ROOT)),
            str((ROOT / "交付" / "蒙古女郎炸尸案_388块碎骨却一滴血都没有_Subtitles.srt").relative_to(ROOT)),
            str(FINAL.with_suffix(".srt").relative_to(ROOT)),
            str((ROOT / "交付" / "蒙古女郎炸尸案_388块碎骨却一滴血都没有_Cover.jpg").relative_to(ROOT)),
            str((ROOT / "交付" / "蒙古女郎炸尸案_388块碎骨却一滴血都没有_Technical_Report.json").relative_to(ROOT)),
            str(RESULTS.relative_to(ROOT)),
            str((qa_dir / "film-finish.json").relative_to(ROOT)),
            str((qa_dir / "qc-report.json").relative_to(ROOT)),
        ]
        git("add", "-f", "--", *[p for p in paths if (ROOT / p).is_file()])
        if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode:
            git("commit", "-m", "altantuya2006: 胶片化去AI味后期与质检同步")
            for attempt in range(3):
                try:
                    git("push", "origin", "arena/ewha2002-desktop-tutorial")
                    break
                except subprocess.CalledProcessError:
                    if attempt == 2:
                        raise
                    git("pull", "--rebase", "origin", "arena/ewha2002-desktop-tutorial")
    print(f"FILM_FINISH_PASS {after_bytes}B sha256={after_sha}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
