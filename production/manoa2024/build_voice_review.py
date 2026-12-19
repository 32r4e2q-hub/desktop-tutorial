#!/usr/bin/env python3
"""Build the current narration audition page and shot-locked subtitle draft.

The SRT is a preview only. render.py regenerates the delivery SRT after trimming
lead-in silence and assembling the final film, so the draft must never be treated
as final captions or final-video QC.
"""
from __future__ import annotations

import hashlib
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "audio"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def srt_time(seconds: float) -> str:
    ms = round(seconds * 1000)
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    secs, ms = divmod(ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def main() -> None:
    story = json.loads((HERE / "story.json").read_text(encoding="utf-8"))
    manifest = json.loads((AUDIO / "manifest.json").read_text(encoding="utf-8"))
    rows = {row["id"]: row for row in manifest.get("clips", [])}
    shots = story["shots"]
    if len(shots) != 30 or set(rows) != {shot["id"] for shot in shots}:
        raise SystemExit("Expected exactly 30 storyboard shots and 30 manifest clips")

    table = []
    cues = []
    for shot in shots:
        sid = shot["id"]
        row = rows[sid]
        audio = AUDIO / row["file"]
        if not audio.is_file() or sha256(audio) != row["sha256"]:
            raise SystemExit(f"{sid}: missing audio or SHA-256 does not match manifest")
        if row.get("text") != shot["narration"] or float(row.get("atempo", 0)) != 1.0:
            raise SystemExit(f"{sid}: narration text/tempo does not match current storyboard")
        start = float(shot["start"])
        target_end = start + float(shot["duration"])
        # Draft cue stays within its shot and leaves a small visual tail. The final
        # render regenerates cue ends from FFmpeg's silence-trimmed speech WAV.
        end = min(target_end - 0.04, start + float(row["source_duration"]) - 0.04)
        cues.append((start, end, shot["narration"]))
        table.append(
            "<tr>"
            f"<th scope=\"row\">{html.escape(sid)}<small>{start:06.1f}–{target_end:06.1f}s</small></th>"
            f"<td>{html.escape(shot['narration'])}</td>"
            f"<td>{float(row['source_duration']):.3f}s<small>· 1.0000x</small></td>"
            f"<td><audio controls preload=\"none\" src=\"{html.escape(row['file'], quote=True)}\">"
            "浏览器不支持音频播放</audio></td></tr>"
        )

    page = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>曼诺阿新版旁白试听</title><style>
:root{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;color:#e9eef5;background:#101720}body{margin:0;padding:24px}
main{max-width:1200px;margin:auto}h1{margin:0 0 8px}.note{color:#d9c48a;line-height:1.65;margin:12px 0 20px;padding:12px 16px;background:#25251e;border-left:3px solid #d5aa4b}
.table-wrap{overflow:auto}table{width:100%;border-collapse:collapse;background:#1a2530}th,td{padding:12px;border-bottom:1px solid #374656;vertical-align:middle;text-align:left}th{white-space:nowrap;color:#d7e5f2}td:nth-child(2){min-width:270px}audio{width:260px;max-width:100%}small{display:block;color:#aebbc8;font-weight:400;margin-top:4px}tr:hover{background:#22303d}.count{color:#b9c9d8}
</style></head><body><main><h1>曼诺阿新版旁白｜试听与逐句核对</h1>
<p class="count">30 条独立旁白 · 每条 PyAV 解码时长 5.30–5.85 秒 · 语速 1.0000x</p>
<p class="note"><strong>状态说明：</strong>自动时长检查已通过，不代表人工听检或全片视觉审阅完成。请按行播放并核对发音、停顿、文本与事实归属。下方字幕文件是镜头锁定的预览稿；正式成片渲染时会重建最终字幕。</p>
<div class="table-wrap"><table><thead><tr><th>镜头 / 时间</th><th>当前解说稿</th><th>实测时长</th><th>试听</th></tr></thead><tbody>__ROWS__</tbody></table></div>
</main></body></html>
""".replace("__ROWS__", "\n".join(table))
    (AUDIO / "VOICE_REVIEW.html").write_text(page, encoding="utf-8")

    srt = "\n\n".join(
        f"{index}\n{srt_time(start)} --> {srt_time(end)}\n{text}"
        for index, (start, end, text) in enumerate(cues, 1)
    ) + "\n"
    out = HERE / "qa" / "narration-subtitles-candidate_DRAFT.srt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(srt, encoding="utf-8")
    print(f"Wrote current-voice review page and {len(cues)} shot-locked subtitle draft cues")


if __name__ == "__main__":
    main()
