#!/usr/bin/env python3
"""把看过的首帧登记进 approvals.json。

登记等于声明「这张图逐张看过」，所以只收显式点名的图，绝不批量自动通过。

    # 1. 选定候选（或直接登记已放进 reference/ 的图），然后提交
    python3 approve_references.py pick P04=P04_a P05=P05_b
    python3 approve_references.py pick P01 P02
    # 2. 提交之后，把不可变 commit 写进去（Agnes 从这个 commit 取首帧）
    python3 approve_references.py pin
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REF = HERE / "reference"
APPROVALS = REF / "approvals.json"
REVISION = REF / "revision.txt"
REVIEWED_AT = "2026-12-22"


def image_size(raw: bytes) -> tuple[int, int]:
    """只认 PNG 与 JPEG，直接读文件头。"""
    if raw[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", raw[16:24])
    if raw[:2] != b"\xff\xd8":
        raise ValueError("既不是 PNG 也不是 JPEG")
    i = 2
    while i + 9 < len(raw):
        if raw[i] != 0xFF:
            i += 1
            continue
        marker = raw[i + 1]
        if marker == 0xFF or 0xD0 <= marker <= 0xD9 or marker == 0x01:
            i += 1 if marker == 0xFF else 2
            continue
        length = struct.unpack(">H", raw[i + 2:i + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", raw[i + 5:i + 9])
            return w, h
        i += 2 + length
    raise ValueError("JPEG 里没有尺寸段")


def load() -> dict:
    return json.loads(APPROVALS.read_text(encoding="utf-8")) if APPROVALS.is_file() else {"assets": {}}


def save(doc: dict) -> None:
    doc["assets"] = dict(sorted(doc["assets"].items()))
    APPROVALS.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def pick(items: list[str]) -> None:
    doc = load()
    for item in items:
        aid, _, source = item.partition("=")
        dest = REF / f"{aid}.jpg"
        if source:
            shutil.copyfile(REF / "candidates" / f"{source}.jpg", dest)
        raw = dest.read_bytes()
        w, h = image_size(raw)
        if not aid.startswith("C") and abs(w / h - 16 / 9) > 0.015:
            raise SystemExit(f"{aid}: {w}x{h} 不是 16:9")
        doc["assets"][aid] = {
            "status": "approved", "file": f"reference/{aid}.jpg",
            "sha256": hashlib.sha256(raw).hexdigest(), "dimensions": [w, h],
            "type": "character" if aid.startswith("C") else "scene",
            "note": f"由 Agent 逐张看过（创作者授权自审）；来源 {source or '工作区生图'}",
            "approved_at": REVIEWED_AT,
        }
        print(f"PICK {aid} <- {source or dest.name} {w}x{h}")
    save(doc)


def pin() -> None:
    doc = load()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    rel = HERE.relative_to(ROOT).as_posix()
    for aid, row in doc["assets"].items():
        old = row.get("revision")
        for revision in ([old] if old else []) + [head]:
            shown = subprocess.run(["git", "show", f"{revision}:{rel}/{row['file']}"], cwd=ROOT, capture_output=True)
            if shown.returncode == 0 and hashlib.sha256(shown.stdout).hexdigest() == row["sha256"]:
                row["revision"] = revision
                break
        else:
            raise SystemExit(f"{aid}: 还没提交，先 git commit 再 pin")
    save(doc)
    REVISION.write_text(head + "\n", encoding="utf-8")
    print(f"PIN {len(doc['assets'])} 张 @ {head[:12]}")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "pick":
        pick(sys.argv[2:])
    elif sys.argv[1:] == ["pin"]:
        pin()
    else:
        raise SystemExit(__doc__)
