#!/usr/bin/env python3
"""Build V2 subtitle cues from the approved storyboard table."""
from __future__ import annotations
import re
from pathlib import Path
HERE = Path(__file__).resolve().parent
STORYBOARD = HERE / "storyboard-v2.md"
OUTPUT = HERE / "voiceover-v2.srt"

def stamp(mmss: str) -> str:
    mm, ss = (int(x) for x in mmss.split(":"))
    return f"00:{mm:02d}:{ss:02d},000"

rows=[]
for line in STORYBOARD.read_text(encoding="utf-8").splitlines():
    if not re.match(r"^\| S\d{2} /", line):
        continue
    cols=[c.strip() for c in line.strip().strip("|").split("|")]
    m=re.match(r"S(\d{2}) / (\d{2}:\d{2})–(\d{2}:\d{2})",cols[0])
    if not m: raise SystemExit(f"bad shot timecode: {cols[0]}")
    num,start,end=m.groups()
    rows.append(f"{int(num)}\n{stamp(start)} --> {stamp(end)}\n{cols[1]}\n")
if len(rows)!=30:
    raise SystemExit(f"expected 30 subtitle cues, found {len(rows)}")
OUTPUT.write_text("\n".join(rows),encoding="utf-8")
print(f"Wrote {OUTPUT.name}: {len(rows)} cues, 180 seconds")
