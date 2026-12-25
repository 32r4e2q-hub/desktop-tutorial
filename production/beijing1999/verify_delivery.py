#!/usr/bin/env python3
"""交付验收：调用仓库共用的 production/verify_master.py，再补查它按「一镜一条字幕」配对时查不到的部分。

共用校验器把第 n 条字幕和第 n 个镜头配对，条数不等就判失败；现在全系列的字幕都按标点切成短语，
本片 30 镜有一百来条。这里不改共用校验器，分两步查：

1. 把交付的 SRT 按镜头合并成 30 条，原样交给 verify_master.py
   （时长、帧数、分辨率、音轨长度、采样率、字幕窗口、字幕与语音同步都照它的判据）；
2. 再用它的同一套函数和阈值，逐条查真正交付的短语字幕：
   不跨镜、不重叠、每镜都有、文字和旁白一字不差、窗口里有声音、不抢在语音前面超过 0.20 秒。

有一项不过就返回 1。它量的是整条音轨，分不出旁白和音效；「念的字对不对」由 listen_check.py 查。

    python3 verify_delivery.py --film 审阅版.mp4 母版.mp4 --srt 字幕.srt --json qa/verify-delivery.json
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import verify_master  # noqa: E402

EDGE = 0.02


def plain(text: str) -> str:
    return re.sub(r"[\s，。！？；：、…—“”\"·]", "", text)


def assign(cues: list, story: dict) -> tuple[dict[str, list], list[str]]:
    """每条字幕归到唯一一个镜头；跨镜、重叠、漏镜、错字都记成问题。"""
    spans, problems = verify_master.shot_spans(story), []
    owned: dict[str, list] = {sid: [] for sid, _, _ in spans}
    for i, (start, end, text) in enumerate(cues, 1):
        home = [sid for sid, a, b in spans if start >= a - EDGE and end <= b + EDGE]
        if len(home) != 1:
            problems.append(f"第 {i} 条字幕 {start:.2f}–{end:.2f}s 没有落在单个镜头里：{text}")
            continue
        owned[home[0]].append((start, end, text))
        if end <= start:
            problems.append(f"第 {i} 条字幕时长非正")
        if i > 1 and start < cues[i - 2][1] - 1e-3:
            problems.append(f"第 {i} 条字幕和上一条重叠")
    for shot in story["shots"]:
        said, shown = plain(shot["narration"]), plain("".join(t for _, _, t in owned[shot["id"]]))
        if said != shown:
            problems.append(f"{shot['id']}: 字幕「{shown}」和旁白「{said}」不一致")
    return owned, problems


def check_phrases(film: Path, owned: dict[str, list], story: dict, max_lead: float) -> tuple[dict, list[str]]:
    spans = {sid: (sid, a, b) for sid, a, b in verify_master.shot_spans(story)}
    pairs = [(cue, spans[sid]) for sid, rows in owned.items() for cue in rows]
    samples, rate = verify_master.decode_audio(film)
    blocks = verify_master.rms_blocks(samples, rate)
    offsets = verify_master.speech_windows([c for c, _ in pairs], [s for _, s in pairs], blocks)
    problems, leads = [], []
    for (cue, span), item in zip(pairs, offsets):
        if item is None or not item[2]:
            problems.append(f"{span[0]}: 字幕「{cue[2]}」的窗口里没有声音")
            continue
        leads.append(item[0])
        if item[0] > max_lead:
            problems.append(f"{span[0]}: 字幕「{cue[2]}」比声音早 {item[0]:.2f}s")
    return {"phrases": len(pairs), "max_lead_seconds": max(leads, default=None)}, problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--film", type=Path, nargs="+", required=True)
    ap.add_argument("--srt", type=Path, required=True)
    ap.add_argument("--story", type=Path, default=HERE / "story.json")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--max-lead", type=float, default=0.20)
    args = ap.parse_args()

    story = json.loads(args.story.read_text(encoding="utf-8"))
    cues = verify_master.parse_srt(args.srt)
    owned, problems = assign(cues, story)
    report = {"srt": args.srt.name, "cues": len(cues), "shots": len(story["shots"]), "subtitle_problems": problems,
              "method": "verify_master.py（SRT 按镜头合并后） + 逐条短语复查", "films": {}}
    failed = bool(problems) or not cues

    with tempfile.TemporaryDirectory() as box:
        merged = Path(box) / "per-shot.srt"
        stamp = lambda s: f"{int(s) // 3600:02}:{int(s) // 60 % 60:02}:{int(s) % 60:02},{round(s % 1 * 1000) % 1000:03}"
        rows = [(r[0][0], r[-1][1], "".join(t for _, _, t in r)) for r in owned.values() if r]
        merged.write_text("\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n" for i, (a, b, t) in enumerate(rows, 1)),
                          encoding="utf-8")
        for film in args.film:
            log, result = io.StringIO(), Path(box) / "result.json"
            result.unlink(missing_ok=True)
            with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
                code = verify_master.main(["--film", str(film), "--story", str(args.story), "--srt", str(merged),
                                           "--max-lead", str(args.max_lead), "--json", str(result)])
            shared = json.loads(result.read_text(encoding="utf-8")) if result.is_file() else {"failures": [log.getvalue()]}
            shared["film"] = film.name
            phrases, bad = check_phrases(film, owned, story, args.max_lead) if film.is_file() else ({}, ["缺少成片"])
            report["films"][film.name] = {"verify_master_exit": code, "verify_master": shared, **phrases,
                                          "phrase_problems": bad}
            failed = failed or code != 0 or bool(bad)
            print(f"{film.name}: verify_master 退出码 {code}；{phrases.get('phrases', 0)} 条短语字幕，"
                  f"最多比声音早 {phrases.get('max_lead_seconds')}s；问题 {len(shared.get('failures', [])) + len(bad)} 个")
            for line in [*shared.get("failures", []), *bad]:
                print("  -", line)
    for line in problems:
        print("  -", line)
    report["status"] = "FAIL" if failed else "PASS"
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("交付验收：" + report["status"])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
