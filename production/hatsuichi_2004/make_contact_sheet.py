#!/usr/bin/env python3
"""为每一镜生成高分辨率联系表，供人工视觉审核。

背景：artifact 走 Azure CDN，在沙箱内不可达；参考图与成片都是靠"提交回分支"取证的。
这里沿用同一思路——用 results.json 里已存的 video_url 把源片取回本地（不重新生成、
不消耗额度），每个镜头抽 4 帧拼成 1920x1080 的 2x2 大图，落到 qa/sheets/ 下，
再由 workflow 提交回分支。

为什么是 1920x1080：上个项目用 320x180 的联系表审片，远景小字看不清被漏掉。
这里每帧 960x540，是原来的 9 倍像素量。

产物只用于审片，不参与最终成片。
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "production"))
sys.path.insert(0, str(ROOT))

import agnes_video as agnes  # noqa: E402

SOURCES = REPO / "work" / "hatsuichi_2004" / "clips"
OUT = ROOT / "qa" / "sheets"

# 每镜 6.02s（Agnes Video 2.5 Flash 实测）。镜头可以更长，按实际时长取百分位。
MARKS_PCT = [0.12, 0.37, 0.62, 0.87]
TILE_W = 960  # 960x540 → 2x2 = 1920x1080


def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"{cmd[0]} 失败:\n{proc.stdout[-1500:]}")


def duration_of(clip: Path) -> float:
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_format", "-of", "json", str(clip)
    ], text=True))
    return float(probe["format"]["duration"])


def sheet_for(clip: Path, dest: Path) -> None:
    dur = duration_of(clip)
    with tempfile.TemporaryDirectory() as tmp:
        pad_dir = Path(tmp) / "pad"
        pad_dir.mkdir()
        for idx, pct in enumerate(MARKS_PCT):
            frame = pad_dir / f"f{idx}.png"
            run([
                "ffmpeg", "-nostdin", "-y", "-loglevel", "error",
                "-ss", f"{dur * pct:.3f}", "-i", str(clip),
                "-frames:v", "1", "-vf", f"scale={TILE_W}:-2", str(frame),
            ])
        run([
            "ffmpeg", "-nostdin", "-y", "-loglevel", "error",
            "-i", str(pad_dir / "f0.png"), "-i", str(pad_dir / "f1.png"),
            "-i", str(pad_dir / "f2.png"), "-i", str(pad_dir / "f3.png"),
            "-filter_complex", "[0][1]hstack[t];[2][3]hstack[b];[t][b]vstack",
            str(dest),
        ])


def ensure_clip(sid: str, receipt: dict) -> Path | None:
    """优先用本地已取回的源片；没有就从已存的 video_url 重新下载（不消耗额度）。"""
    dest = SOURCES / f"{sid}.mp4"
    if dest.is_file() and dest.stat().st_size > 0:
        return dest
    url = receipt.get("video_url")
    if not url:
        return None
    SOURCES.mkdir(parents=True, exist_ok=True)
    agnes.download(url, dest, retries=3, retry_delay=5)
    return dest


def main() -> int:
    results_path = ROOT / "results.json"
    if not results_path.is_file():
        print("缺少 results.json", file=sys.stderr)
        return 2

    story = json.loads((ROOT / "story.json").read_text(encoding="utf-8"))
    receipts = json.loads(results_path.read_text(encoding="utf-8"))["shots"]
    expected = [s["id"] for s in story["shots"]]
    OUT.mkdir(parents=True, exist_ok=True)

    made, missing = [], []
    for sid in expected:
        receipt = receipts.get(sid, {})
        if receipt.get("status") != "completed":
            missing.append(sid)
            print(f"{sid} 未完成（{receipt.get('status')}）", file=sys.stderr, flush=True)
            continue
        clip = ensure_clip(sid, receipt)
        if clip is None or not clip.is_file():
            missing.append(sid)
            print(f"{sid} 无源片且无 video_url", file=sys.stderr, flush=True)
            continue
        dest = OUT / f"{sid}.jpg"
        sheet_for(clip, dest)
        made.append(sid)
        print(f"{sid} ✓ {dest.stat().st_size / 1024:.0f} KB", flush=True)

    print(f"\n联系表 {len(made)}/{len(expected)} 张 → {OUT.relative_to(REPO)}", flush=True)
    if missing:
        print("缺失: " + ",".join(missing), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
