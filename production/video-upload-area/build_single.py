#!/usr/bin/env python3
"""Build the single-file 视频上传区 from index.html + media-rules.js.

The two-file version works when opened from disk (index.html loads
media-rules.js next to it). The single-file build inlines the rules so the
page can be downloaded or emailed on its own. Both are tested by
production/tests/test_video_upload_area.py.

    python3 production/video-upload-area/build_single.py           # write
    python3 production/video-upload-area/build_single.py --check   # verify only
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
INDEX = HERE / "index.html"
RULES = HERE / "media-rules.js"
SINGLE = HERE / "video-upload.html"
START = '<script src="media-rules.js"></script>'
END = "__MEDIA_RULES__"


def build(html: str, rules: str) -> str:
    line = f"<script>\n{END}\n</script>"
    if START not in html:
        raise SystemExit(f"index.html 缺少 {START}，无法内联规则脚本")
    # 规则脚本自带 UMD 包装，内联后仍会挂到 window.MediaRules。
    out = html.replace(START, "<script>\n" + END + "\n</script>")
    return out.replace(END, rules.rstrip())


def main(argv: list[str]) -> int:
    check_only = "--check" in argv
    html = INDEX.read_text(encoding="utf8")
    rules = RULES.read_text(encoding="utf8")
    expected = build(html, rules)
    if check_only:
        if not SINGLE.is_file():
            print(f"缺 {SINGLE.name}：先跑 python3 {Path(__file__).name}", file=sys.stderr)
            return 1
        if SINGLE.read_text(encoding="utf8") != expected:
            print(f"{SINGLE.name} 与 index.html + media-rules.js 不一致：重新构建", file=sys.stderr)
            return 1
        print(f"{SINGLE.name} 已是最新")
        return 0
    SINGLE.write_text(expected, encoding="utf8")
    print(f"写出 {SINGLE.relative_to(HERE.parent.parent)}（{SINGLE.stat().st_size:,} B）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
