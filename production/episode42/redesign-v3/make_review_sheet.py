#!/usr/bin/env python3
"""Build a lightweight QA contact sheet from existing V3 clip artifacts; never calls Agnes."""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

EXPECTED = [
    "S01", "S05", "S06", "S07", "S09", "S10", "S12", "S13", "S14", "S15",
    "S17", "S18", "S19", "S20", "S21", "S22", "S23", "S25", "S26", "S27",
    "S28", "S29", "S30",
]
CELL_W, CELL_H, LABEL_H = 360, 203, 30
COLUMNS = 5


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact", required=True, type=Path)
    parser.add_argument("--results", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()

    results = json.loads(args.results.read_text(encoding="utf-8"))
    rows = results.get("shots", {})
    if list(rows) != EXPECTED:
        raise SystemExit("The saved results do not contain the exact approved V3 shot order.")
    clips = {p.name: p for p in args.artifact.rglob("*.mp4") if re.fullmatch(r"S\d{2}\.mp4", p.name)}
    completed = [sid for sid in EXPECTED if rows[sid].get("status") == "completed"]
    missing_files = [sid for sid in completed if f"{sid}.mp4" not in clips]
    if missing_files:
        raise SystemExit(f"Artifact is missing clips already marked completed: {', '.join(missing_files)}")
    pending = [sid for sid in EXPECTED if rows[sid].get("status") != "completed"]
    if set(pending) != {"S30"} or rows["S30"].get("status") != "submitted":
        raise SystemExit("Review preview expected only S30 to be pending; refusing a misleading sheet.")
    extra = set(clips) - {f"{sid}.mp4" for sid in completed}
    if extra:
        raise SystemExit(f"Unexpected clips in review artifact: {', '.join(sorted(extra))}")

    cells: list[tuple[str, Image.Image]] = []
    with tempfile.TemporaryDirectory(prefix="episode42-v3-review-") as tmp:
        for sid in EXPECTED:
            if sid == "S30":
                for sec in (1, 4):
                    im = Image.new("RGB", (CELL_W, CELL_H), (42, 45, 52))
                    d = ImageDraw.Draw(im)
                    f = ImageFont.load_default()
                    d.text((18, 78), "S30 clip not in artifact", font=f, fill=(255, 215, 130))
                    d.text((18, 103), "provider task was still submitted", font=f, fill=(220, 220, 220))
                    cells.append((f"S30 @ {sec}s - PENDING", im))
                continue
            clip = clips[f"{sid}.mp4"]
            for sec in (1, 4):
                frame = Path(tmp) / f"{sid}-{sec}.jpg"
                subprocess.run([
                    "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-ss", str(sec), "-i", str(clip), "-frames:v", "1",
                    "-vf", f"scale={CELL_W}:{CELL_H}:force_original_aspect_ratio=decrease,pad={CELL_W}:{CELL_H}:(ow-iw)/2:(oh-ih)/2",
                    "-q:v", "3", str(frame),
                ], check=True)
                with Image.open(frame) as im:
                    cells.append((f"{sid} @ {sec}s", im.convert("RGB").copy()))

    rows_count = math.ceil(len(cells) / COLUMNS)
    sheet = Image.new("RGB", (COLUMNS * CELL_W, 54 + rows_count * (CELL_H + LABEL_H)), (24, 27, 32))
    draw = ImageDraw.Draw(sheet)
    draw.text((16, 16), "EP42 V3 GENERATED CLIPS | 22 / 23 COMPLETE | S30 PENDING", fill=(248, 224, 182), font=ImageFont.load_default())
    for i, (label, im) in enumerate(cells):
        x = (i % COLUMNS) * CELL_W
        y = 54 + (i // COLUMNS) * (CELL_H + LABEL_H)
        sheet.paste(im.resize((CELL_W, CELL_H)), (x, y))
        draw.text((x + 8, y + CELL_H + 7), label, fill=(244, 239, 226), font=ImageFont.load_default())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output, format="JPEG", quality=88, optimize=True)

    report = [
        "# V3生成片段快速画面复核",
        "",
        "- 来源：GitHub Actions run 50060306769 的上传产物。",
        f"- 已下载并抽帧：{len(completed)}/23段。每段取1秒与4秒画面，仅作抽帧快速检查，不等于逐帧或连续播放审片。",
        "- S30：结果记录为 submitted；该段视频未出现在此次上传产物中。没有重新提交生成任务。",
        "- 本报告和缩略图不替代连续播放、人工叙事/表演审核或V2已有音画同步与听感审查。",
        "",
        "## 片段状态",
        "",
        "| 镜头 | 状态 |",
        "|---|---|",
    ]
    for sid in EXPECTED:
        status = rows[sid].get("status", "unknown")
        report.append(f"| {sid} | {status} |")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Created {args.output} with {len(completed)} completed shots and pending S30.")


if __name__ == "__main__":
    main()
