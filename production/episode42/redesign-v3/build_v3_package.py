#!/usr/bin/env python3
"""Build an offline V3 prompt package. This script never contacts Agnes or submits work."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
V2 = ROOT.parent / "redesign-v2"
PROPOSAL = ROOT / "PROPOSAL.md"

REUSE = {"S02", "S03", "S04", "S08", "S11", "S16", "S24"}


def parse_table(section: str) -> dict[str, list[str]]:
    rows: dict[str, list[str]] = {}
    for line in section.splitlines():
        if not line.startswith("| S"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if re.fullmatch(r"S\d{2}", cells[0]):
            rows[cells[0]] = cells[1:]
    return rows


def section_between(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]


def main() -> None:
    text = PROPOSAL.read_text(encoding="utf-8")
    narration = parse_table(section_between(text, "## 新旁白初稿", "## 画面与剪辑升级方向"))
    visuals = parse_table(section_between(text, "### 建议重做23镜（一次提交、无自动重试）", "## 额度与闸门"))
    ids = [f"S{i:02d}" for i in range(1, 31)]
    if set(narration) != set(ids) or set(visuals) != set(ids) - REUSE:
        raise SystemExit("Proposal tables must contain exactly the approved 30 VO lines and 23 new visual directions.")

    old = json.loads((V2 / "shots-v2.json").read_text(encoding="utf-8"))
    old_by_id = {shot["id"]: shot for shot in old["shots"]}
    request = {
        "project_id": "episode-42-wu-yitian-redesign-v3",
        "approval_status": "creative_plan_and_138_seconds_user_confirmed; one_shot_execution_authorized",
        "prompt_approval_date": "2026-12-05",
        "assets_status": "reuse-existing-user-approved-v2-cast-reference-bundle",
        "assets_commit": old["assets_commit"],
        "model": old["model"],
        "size": old["size"],
        "aspect_ratio": old["aspect_ratio"],
        "shot_count": 23,
        "shot_seconds": 6,
        "planned_video_seconds": 138,
        "automatic_create_retries": False,
        "execution_authorized": True,
        "quota_confirmed_by_user": True,
        "quota_confirmed_seconds": 138,
        "voice_id": "voice-11",
        "voiceover_status": "all 30 V3 narration segments synthesized with user-selected voice-11; mix and QC pending",
        "reused_visual_shots": sorted(REUSE),
        "quota_note": "The user explicitly confirmed at least 138 seconds are available and authorized one submission; the provider balance is not independently queryable here.", 
        "api_mode_note": "Reference-image mode reuses the approved V2 cast bundle. This V3 request is one-shot and user-authorized; no automatic retries.",
        "shots": [],
    }

    for shot_id in ids:
        old_shot = old_by_id[shot_id]
        if shot_id in REUSE:
            continue
        shot = dict(old_shot)
        shot["narration"] = narration[shot_id][0]
        shot["project_id"] = request["project_id"]
        # Preserve the common safety/style rules and approved cast anchors, replace only the old shot action.
        prompt = shot["prompt"]
        before_negative, negative_marker, negative = prompt.rpartition("\n\n【NEGATIVE】")
        if not negative_marker:
            raise SystemExit(f"Missing negative-prompt block in source {shot_id}")
        prefix, separator, _old_action = before_negative.rpartition("\n\n")
        if not separator:
            raise SystemExit(f"Missing action paragraph in source {shot_id}")
        action = visuals[shot_id][0]
        shot["prompt"] = (
            prefix
            + "\n\n"
            + action
            + " 镜头运动平稳、连续、克制；只表现虚构示意，不表现真实庭审记录。画面不生成字幕、日期或可读文件；需要的信息由后期图卡添加。"
            + "\n\n【NEGATIVE】"
            + negative
        )
        # Make the new request fingerprint explicit for later workflow validation.
        shot["prompt_sha256"] = __import__("hashlib").sha256(shot["prompt"].encode("utf-8")).hexdigest()
        payload = {
            "model": shot["model"], "prompt": shot["prompt"], "seconds": shot["seconds"],
            "size": shot["size"], "aspect_ratio": shot["aspect_ratio"], "mode": shot["mode"],
            "n": shot["n"], "seed": shot["seed"], "images": shot["reference_image_urls"],
        }
        canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
        shot["request_sha256"] = __import__("hashlib").sha256(canonical).hexdigest()
        request["shots"].append(shot)

    (ROOT / "shots-v3.json").write_text(json.dumps(request, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# 第42期吴易甜案｜V3旁白与分镜（创意方案与138秒配额已确认）",
        "",
        "全片30镜，每镜6秒，总长180秒。7镜沿用V2画面，23镜V3生成片段均已完成；30段voice-11新旁白已合成，混音、同步与人工审查待完成。法律译名、日期及出版表述仍须复核；此为渲染前母版，不是最终成片。",
        "",
        "| 镜头 | 时间 | 旁白 | 画面处理 |",
        "|---|---|---|---|",
    ]
    for i, shot_id in enumerate(ids):
        start, end = i * 6, (i + 1) * 6
        fmt = lambda sec: f"{sec // 60:02d}:{sec % 60:02d}"
        narration_line = narration[shot_id][0]
        visual = ("沿用V2现有画面" if shot_id in REUSE else visuals[shot_id][0])
        lines.append(f"| {shot_id} | {fmt(start)}–{fmt(end)} | {narration_line} | {visual} |")
    lines.extend([
        "",
        "## 声音与后期",
        "",
        "旁白应以清晰、克制但有力度的节奏演绎：开场落点明确，司法转折处适度加速，法律术语减速咬字，结尾留白。轻微纸页、门轴、脚步与室内底噪可帮助建立空间；不使用惊吓音效或暗示罪责的音乐。字幕和法律动态图卡由后期制作，画面全程保留“AI情景重现·非真实影像”标识。",
        "",
        "## 执行状态",
        "",
        "用户已确认创意路径、至少138秒可用额度并授权单次提交：保留7镜、重做23镜（138秒），无自动重试；S30已从既有任务完成，无重复生成。30段新旁白已用用户试听选择的voice-11合成，待混音、音画同步、法律术语与听感复核。",
    ])
    (ROOT / "storyboard-v3.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def stamp(seconds: int) -> str:
        return f"00:{seconds // 60:02d}:{seconds % 60:02d},000"

    subtitle_blocks = []
    for i, shot_id in enumerate(ids):
        subtitle_blocks.append(
            f"{i + 1}\n{stamp(i * 6)} --> {stamp((i + 1) * 6)}\n{narration[shot_id][0]}\n"
        )
    (ROOT / "voiceover-v3.srt").write_text("\n".join(subtitle_blocks) + "\n", encoding="utf-8")
    print(f"Prepared {len(request['shots'])} offline shot requests ({request['planned_video_seconds']} seconds); no external calls made.")


if __name__ == "__main__":
    main()
