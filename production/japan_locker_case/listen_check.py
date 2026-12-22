#!/usr/bin/env python3
"""逐镜听检：让 whisper 听写旁白，再和脚本逐字比对。判据和转写都用仓库共用的 verbatim_check.py。

共用工具按章节切，本片五章有的长达五十多秒，出了错不好定位，所以这里按镜头切。

    python3 listen_check.py                          # 只听 audio/ 里的干净配音（补录之后、出片之前）
    python3 listen_check.py --film 交付/成片.mp4      # 再听成片：音效盖没盖住人声、有没有放错镜头

不给 whisper 任何提示词。它自己也会听错（人名地名尤其多），所以 needs_human_listen 的意思是
「这一句要人来定」，不等于念错；报告写进 qa/listen-check.json，返回码只反映工具有没有跑成。
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
import verbatim_check as vc  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--film", type=Path)
    ap.add_argument("--only", default="", help="逗号分隔的镜头号")
    ap.add_argument("--model", default=vc.DEFAULT_MODEL)
    ap.add_argument("--max-cer", type=float, default=vc.DEFAULT_MAX_CER)
    ap.add_argument("--work", type=Path, default=ROOT / "work" / "japan_locker_case" / "listen")
    ap.add_argument("--report", type=Path, default=HERE / "qa" / "listen-check.json")
    args = ap.parse_args()
    only = {x.strip() for x in args.only.split(",") if x.strip()}
    story = json.loads((HERE / "story.json").read_text(encoding="utf-8"))
    rows = [{"id": s["id"], "text": s["narration"], "start": float(s["start"]), "end": float(s["start"] + s["duration"])}
            for s in story["shots"] if not only or s["id"] in only]

    report = {"model": args.model, "max_cer_allowed": args.max_cer, "initial_prompt": None}
    clean = vc.transcribe({r["id"]: HERE / "audio" / f"{r['id']}.mp3" for r in rows}, args.model, "zh", args.work)
    report["narration"] = vc.compare(rows, clean, args.max_cer)
    if args.film:
        samples = vc.decode_audio(args.film, args.work)
        cut = {r["id"]: vc.write_wav(args.work / f"{r['id']}-film.wav",
                                     samples[int(r["start"] * vc.RATE): int(r["end"] * vc.RATE)]) for r in rows}
        report["film_file"] = args.film.name
        report["film"] = vc.compare(rows, vc.transcribe(cut, args.model, "zh", args.work), args.max_cer)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for part in ("narration", "film"):
        if part in report:
            print(f"{part}: 最大字错率 {report[part]['max_cer']}，需要人听的：{report[part]['failing'] or '无'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
