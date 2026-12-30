#!/usr/bin/env python3
"""在 CI runner 上从已跑通的参考工程同步流水线引擎文件（幂等）。

只复制与案件内容无关的引擎脚本，并把参考工程的片名/slug 替换为本期值。
不触碰 story.json / build_story.py / build_reference.py / workflows（这些是本期唯一内容源）。
"""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFERENCE = ROOT / "production" / "ewha2002_case"

ENGINE_FILES = (
    "generate.py",
    "qc.py",
    "preflight.py",
    "throttle.py",
    "narration_fit.py",
    "build_audio_manifest.py",
    "build_sfx.py",
    "render.py",
    "make_contact_sheet.py",
)

# 长串优先，避免半截替换
REPLACEMENTS = (
    ("荒唐的妄想_三分钟_带声音.mp4", "张玮凌失踪案_电梯只进不出十三年后一台电脑翻案_三分钟_带声音.mp4"),
    ("荒唐的妄想", "张玮凌失踪案_电梯只进不出十三年后一台电脑翻案"),
    ("ewha2002_case", "teo2007"),
    ("2002030600", "2007062900"),
    ("2026-12-25", "2026-12-30"),
)


def main() -> int:
    if not REFERENCE.is_dir():
        raise SystemExit(f"缺少参考工程：{REFERENCE}")
    created = []
    for name in ENGINE_FILES:
        src = REFERENCE / name
        dst = HERE / name
        if not src.is_file():
            raise SystemExit(f"参考工程缺少引擎文件：{src}")
        if dst.is_file():
            continue
        text = src.read_text(encoding="utf-8")
        for old, new in REPLACEMENTS:
            text = text.replace(old, new)
        dst.write_text(text, encoding="utf-8")
        created.append(name)
    print(f"bootstrap: created {len(created)} engine files: {', '.join(created) or 'none (already present)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
