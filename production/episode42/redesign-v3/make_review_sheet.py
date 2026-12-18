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


def placeholder(label: str, note: str = "") -> Image.Image:
    im = Image.new("RGB", (CELL_W, CELL_H), (42, 45, 52))
    draw = ImageDraw.Draw(im)
    font = ImageFont.load_default()
    draw.text((14, 76), label[:52], font=font, fill=(255, 215, 130))
    if note:
        draw.text((14, 101), note[:52], font=font, fill=(220, 220, 220))
    return im


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact", required=True, type=Path)
    parser.add_argument("--results", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()

    results = json.loads(args.results.read_text(encoding="utf-8"))
    rows = results.get("shots", {})
    if set(rows) != set(EXPECTED):
        raise SystemExit("Saved results do not contain the exact approved V3 shot set.")
    clips = {p.name: p for p in args.artifact.rglob("*.mp4") if re.fullmatch(r"S\d{2}\.mp4", p.name)}
    completed = [sid for sid in EXPECTED if rows[sid].get("status") == "completed"]
    pending = [sid for sid in EXPECTED if rows[sid].get("status") != "completed"]
    if pending != ["S30"] or rows["S30"].get("status") != "submitted":
        raise SystemExit("Current result state differs from the pinned 22-complete / S30-submitted review request.")

    cells: list[tuple[str, Image.Image]] = []
    extraction_errors: list[str] = []
    successful_frames = 0
    with tempfile.TemporaryDirectory(prefix="episode42-v3-review-") as tmp:
        for sid in EXPECTED:
            if sid == "S30":
                for sec in (1, 4):
                    cells.append((f"S30 @ {sec}s - PENDING", placeholder("S30 clip not in artifact", "task was submitted; no retry")))
                continue
            clip = clips.get(f"{sid}.mp4")
            for sec in (1, 4):
                if clip is None:
                    extraction_errors.append(f"{sid}: MP4 missing from artifact")
                    cells.append((f"{sid} @ {sec}s - MISSING", placeholder("MP4 missing from artifact")))
                    continue
                frame = Path(tmp) / f"{sid}-{sec}.jpg"
                result = subprocess.run([
                    "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-ss", str(sec), "-i", str(clip), "-frames:v", "1",
                    "-vf", f"scale={CELL_W}:{CELL_H}:force_original_aspect_ratio=decrease,pad={CELL_W}:{CELL_H}:(ow-iw)/2:(oh-ih)/2",
                    "-q:v", "3", str(frame),
                ], capture_output=True, text=True)
                if result.returncode != 0 or not frame.is_file():
                    detail = (result.stderr.strip().splitlines() or ["frame extraction failed"])[-1]
                    extraction_errors.append(f"{sid} @ {sec}s: {detail[:200]}")
                    cells.append((f"{sid} @ {sec}s - EXTRACTION ERROR", placeholder("Frame extraction failed", detail)))
                    continue
                with Image.open(frame) as im:
                    cells.append((f"{sid} @ {sec}s", im.convert("RGB").copy()))
                    successful_frames += 1

    rows_count = math.ceil(len(cells) / COLUMNS)
    sheet = Image.new("RGB", (COLUMNS * CELL_W, 54 + rows_count * (CELL_H + LABEL_H)), (24, 27, 32))
    draw = ImageDraw.Draw(sheet)
    draw.text((16, 16), f"EP42 V3 GENERATED CLIPS | {len(completed)} / 23 COMPLETE | S30 PENDING", fill=(248, 224, 182), font=ImageFont.load_default())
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
        f"- 状态：{len(completed)}/23段已完成；S30仍为submitted，且未重提。",
        f"- 已成功抽帧：{successful_frames}/46张（每段尝试取1秒、4秒画面）。",
        "- 本材料仅用于快速抽帧检查，不等于逐帧或连续播放审片，不代表成片通过创意/事实/表演审核。",
        "",
        "## 片段状态",
        "",
        "| 镜头 | 状态 |",
        "|---|---|",
    ]
    for sid in EXPECTED:
        status = rows[sid].get("status", "unknown")
        file_note = "; artifact MP4 missing" if sid in completed and f"{sid}.mp4" not in clips else ""
        report.append(f"| {sid} | {status}{file_note} |")
    if extraction_errors:
        report.extend(["", "## 抽帧问题", ""])
        report.extend(f"- {error}" for error in extraction_errors)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Created {args.output}; {successful_frames}/46 frames extracted; {len(completed)}/23 clips completed.")


if __name__ == "__main__":
    main()
