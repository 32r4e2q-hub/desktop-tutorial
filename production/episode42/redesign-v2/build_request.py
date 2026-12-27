#!/usr/bin/env python3
"""Build the approved-reference Agnes Video 2.5 Flash request packet without making API calls."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT_DIR = HERE.parent
STORYBOARD = HERE / "storyboard-v2.md"
ASSET_MANIFEST = HERE / "assets" / "approval-manifest.json"
OUTPUT = HERE / "shots-v2.json"
ASSET_COMMIT = "4b2ff590599ee17a384598c1b1a4c254cd9ce717"
REPOSITORY = "32r4e2q-hub/desktop-tutorial"
MODEL = "agnes-video-2.5-flash"

ASSET_FILES = {
    "C01": "C01-wu-yitian-fictional-reference.png",
    "C02": "C02-anonymous-adult-relative-reference.png",
    "C03": "C03-anonymous-defendant-reference.png",
    "C04": "C04-fictional-trial-judge-reference.png",
    "C05": "C05-fictional-appeal-panel-reference.png",
    "C06": "C06-fictional-prosecutor-reference.png",
    "C07": "C07-fictional-defense-lawyer-reference.png",
    "C08": "C08-fictional-court-clerk-reference.png",
    "C09": "C09-fictional-reporters-group-reference.png",
    "C10": "C10-fictional-public-observers-reference.png",
}

CHARACTER_ANCHORS = {
    "C01": "15岁马来西亚华裔女孩，日常便服，中长黑发；只用背影、肩线、手部或远景，不出现清晰正脸；纯属虚构示意，不对应真实照片，只呈现平静生活与创作兴趣。",
    "C02": "匿名成年旁听者/亲属示意，普通便装，侧影或背影，不指代真实家属，不呈现未经核实的具体情绪或证词。",
    "C03": "成年男性被告示意，深色西装，只用背影、远景或侧后方，不出现可识别正脸，不作罪犯化妆或戏剧化表演。",
    "C04": "虚构成年一审法官，东南亚外观，中性深色法袍，不出现徽章、国徽或真实肖像。",
    "C05": "三名虚构成年上诉法官的固定群像，东南亚外观，深色司法袍，作为抽象合议庭示意，不声称对应真实法官。",
    "C06": "虚构成年女性控方律师，东南亚外观，深色职业套装，克制专业，不对应真实律师。",
    "C07": "虚构成年男性辩方律师，东南亚外观，灰色职业套装，克制专业，不对应真实律师。",
    "C08": "虚构成年法院书记员/庭务人员，东南亚外观，朴素正式服装，无徽章，不对应真实工作人员。",
    "C09": "三名虚构成年马来西亚记者群像，东南亚多元外观，素色服装，话筒无台标，不出现新闻文字或真实媒体标志。",
    "C10": "不同年龄的虚构成年公众旁听者群像，以侧影/背影为主，不暗示其为真实家属或证人。",
}

# These five shots name several role families; select only the references that are
# actually visible/needed, respecting Agnes's documented five-image maximum.
REFERENCE_OVERRIDES = {
    "S01": ["C03", "C04", "C06", "C07", "C10"],
    "S14": ["C03", "C05", "C06", "C07", "C10"],
    "S22": ["C03", "C05", "C06", "C07", "C10"],
    "S26": ["C03", "C05", "C06", "C07", "C10"],
    "S29": ["C01", "C06", "C07", "C09", "C10"],
}


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def table_rows(text: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        if not re.match(r"^\| S\d{2} /", line):
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) != 4:
            raise ValueError(f"Unexpected storyboard table row: {line}")
        id_match = re.match(r"(S\d{2}) / (\d{2}:\d{2})–(\d{2}:\d{2})", cols[0])
        if not id_match:
            raise ValueError(f"Invalid timecode row: {cols[0]}")
        shot_id, start, end = id_match.groups()
        ids = []
        for match in re.finditer(r"C(\d{2})(?:–C(\d{2}))?", cols[3]):
            first, last = match.groups()
            if last:
                ids.extend(f"C{i:02d}" for i in range(int(first), int(last) + 1))
            else:
                ids.append(f"C{first}")
        ids = list(dict.fromkeys(ids))
        refs = REFERENCE_OVERRIDES.get(shot_id, ids)
        if not refs or len(refs) > 5 or any(ref not in ASSET_FILES for ref in refs):
            raise ValueError(f"{shot_id}: invalid reference selection {refs}")
        rows.append({"id": shot_id, "start": start, "end": end, "narration": cols[1],
                     "scene": cols[2], "storyboard_character_refs": ids, "reference_ids": refs})
    if len(rows) != 30 or [r["id"] for r in rows] != [f"S{i:02d}" for i in range(1, 31)]:
        raise ValueError("Expected S01–S30 in sequence.")
    return rows


def main() -> None:
    storyboard = STORYBOARD.read_text(encoding="utf-8")
    assets = json.loads(ASSET_MANIFEST.read_text(encoding="utf-8"))
    if assets.get("status") != "approved" or len(assets.get("items", [])) != 10:
        raise ValueError("The complete ten-image reference bundle must be approved first.")
    asset_by_id = {x["id"]: x for x in assets["items"]}
    prefix = storyboard.split("## 全局视觉提示词前缀（每镜拼接）\n\n", 1)[1].split("\n\n**全局负面提示词：**", 1)[0].strip()
    negative = storyboard.split("**全局负面提示词：**", 1)[1].split("\n\n## 固定角色参考资产草案", 1)[0].strip()
    shots = []
    for index, row in enumerate(table_rows(storyboard), 1):
        ref_ids = row["reference_ids"]
        anchors = [f"【{rid}角色锚点】{CHARACTER_ANCHORS[rid]}" for rid in ref_ids]
        prompt = "\n\n".join([prefix, *anchors, row["scene"], f"【NEGATIVE】{negative}"])
        urls = []
        for rid in ref_ids:
            record = asset_by_id[rid]
            if record.get("sha256") != hashlib.sha256((HERE / "assets" / ASSET_FILES[rid]).read_bytes()).hexdigest():
                raise ValueError(f"{rid}: approved asset hash mismatch")
            rel = f"production/episode42/redesign-v2/assets/{ASSET_FILES[rid]}"
            urls.append(f"https://raw.githubusercontent.com/{REPOSITORY}/{ASSET_COMMIT}/{rel}")
        payload = {
            "model": MODEL,
            "prompt": prompt,
            "seconds": "6",
            "size": "720P",
            "aspect_ratio": "16:9",
            "mode": "reference",
            "n": 1,
            "seed": 42000 + index,
            "images": urls,
        }
        request_hash = hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        shots.append({
            "id": row["id"], "start": row["start"], "end": row["end"],
            "seconds": "6", "narration": row["narration"],
            "model": MODEL, "size": "720P", "aspect_ratio": "16:9",
            "mode": "reference", "n": 1, "seed": payload["seed"],
            "reference_asset_ids": ref_ids, "reference_image_urls": urls,
            "prompt": prompt, "prompt_sha256": digest(prompt), "request_sha256": request_hash,
        })
    packet = {
        "project_id": "episode-42-wu-yitian-redesign-v2",
        "approval_status": "approved",
        "prompt_approval_date": "2026-12-14",
        "assets_status": "approved",
        "assets_commit": ASSET_COMMIT,
        "model": MODEL, "size": "720P", "aspect_ratio": "16:9",
        "shot_count": 30, "shot_seconds": 6, "planned_video_seconds": 180,
        "automatic_create_retries": False,
        "voice_id": "voice-09", "voiceover_status": "new script pending approval and fresh synthesis",
        "api_mode_note": "Reference-image mode; each shot uses 1–5 approved, immutable raw-GitHub PNG URLs.",
        "shots": shots,
    }
    OUTPUT.write_text(json.dumps(packet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(PROJECT_DIR.parent)}: {len(shots)} shots, 180 seconds.")
    print(f"References per shot: min={min(len(s['reference_asset_ids']) for s in shots)}, max={max(len(s['reference_asset_ids']) for s in shots)}")
    print("Packet built locally; this script makes no Agnes API calls.")


if __name__ == "__main__":
    main()
