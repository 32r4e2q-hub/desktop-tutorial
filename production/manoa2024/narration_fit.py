#!/usr/bin/env python3
"""Check shot-locked narration using decoded PyAV samples, not MP3 container duration."""
from __future__ import annotations
import json
from pathlib import Path
import av

HERE = Path(__file__).resolve().parent
MIN_SECONDS = 5.30
MAX_SECONDS = 5.85


def decoded_sample_duration(path: Path) -> float:
    total = 0.0
    count = 0
    with av.open(str(path)) as container:
        streams = container.streams.audio
        if not streams:
            raise ValueError(f"No audio stream: {path}")
        for frame in container.decode(streams[0]):
            if frame.samples <= 0 or not frame.sample_rate:
                raise ValueError(f"Invalid decoded audio frame: {path}")
            total += frame.samples / frame.sample_rate
            count += 1
    if not count:
        raise ValueError(f"No decoded samples: {path}")
    return total


def main() -> int:
    story = json.loads((HERE / "story.json").read_text(encoding="utf-8"))
    manifest = json.loads((HERE / "audio" / "manifest.json").read_text(encoding="utf-8"))
    rows = {row["id"]: row for row in manifest.get("clips", [])}
    lines = [
        "# 逐镜旁白解码时长检查", "",
        "每条 MP3 的时长按 PyAV 解码帧 `samples / sample_rate` 累加；不使用 MP3 容器时长。",
        "范围：5.30–5.85 秒；禁止加速/慢放，`atempo=1.0000x`。", "",
        "| 镜头 | PyAV解码秒数 | atempo | 结果 |", "|---|---:|---:|---|",
    ]
    failures = []
    for shot in story["shots"]:
        sid = shot["id"]
        row = rows.get(sid)
        if not row:
            failures.append(f"{sid}: manifest record missing")
            lines.append(f"| {sid} | — | — | FAIL: manifest missing |")
            continue
        path = HERE / "audio" / row.get("file", "")
        if not path.is_file():
            failures.append(f"{sid}: audio file missing")
            lines.append(f"| {sid} | — | — | FAIL: audio missing |")
            continue
        seconds = decoded_sample_duration(path)
        tempo = float(row.get("atempo", 1.0))
        passed = MIN_SECONDS <= seconds <= MAX_SECONDS and abs(tempo - 1.0) < 1e-9
        status = "PASS" if passed else "FAIL"
        lines.append(f"| {sid} | {seconds:.6f} | {tempo:.4f}x | {status} |")
        if not passed:
            failures.append(f"{sid}: {seconds:.6f}s / atempo={tempo:.4f}x outside acceptance")
    out = HERE / "qa" / "narration-fit.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    lines += ["", f"结果：{'FAIL' if failures else 'PASS'} — {len(failures)} 条不合格。"]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(failures) if failures else "All 30 narration clips pass decoded-sample duration and atempo requirements.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
