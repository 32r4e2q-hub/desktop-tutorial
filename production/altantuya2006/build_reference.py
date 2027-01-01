#!/usr/bin/env python3
"""第55期《蒙古女郎炸尸案》参考图生成：38 张（C01–C08 人物 + P01–P30 场景）。

提示词直接取自唯一内容源 build_story.py，确保参考图与视频共用同一套去 AI 味风格与画面设计。
端点（沿用第三十七期实测确认）：
    POST https://apihub.agnes-ai.com/v1/images/generations
    model: agnes-image-2.5-flash
    人物竖版 1024x1792，场景横版 1536x864（16:9）

Agent 沙箱出口封了 apihub，必须在 CI runner 上执行（workflow 的 references 模式）。

    python3 production/altantuya2006/build_reference.py --plan
    python3 production/altantuya2006/build_reference.py --generate --batch 1

铁律：每张提示词都带「禁止任何文字」，出现文字就等于视频里会放大成招牌。
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

from build_story import CHARACTERS, CHARACTER_REFERENCE_IDS, ROWS, STYLE, NEGATIVE

HERE = Path(__file__).resolve().parent
REF = HERE / "reference"
BASE = "https://apihub.agnes-ai.com"
MODEL = "agnes-image-2.5-flash"

# 与 build_story.py 的 STYLE / NEGATIVE 完全同源，保证参考图与视频去 AI 味方向一致
REF_STYLE = STYLE
NO_TEXT = "画面中不得出现任何文字、字母、数字、招牌、标牌、标签、水印、可读证件信息。"
NO_GORE = (
    "画面必须干净：不出现伤口、血迹、遗体、尸体、施暴动作、武器、鱼枪、铁锤、刀具、枪支、"
    "绑缚、窒息过程、裸露、碎骨、焦痕、塑胶炸药，也不出现任何真实人物肖像或清晰正脸。"
)

CHARACTER_PROMPTS = {
    asset_id: CHARACTERS[role]
    for role, asset_id in CHARACTER_REFERENCE_IDS.items()
}
SCENE_PROMPTS = {f"P{i:02d}": row[2] for i, row in enumerate(ROWS, 1)}
ALL = {**CHARACTER_PROMPTS, **SCENE_PROMPTS}


def build_prompt(asset_id: str) -> str:
    aspect = "竖版9:16人物肖像构图、非对称自然站姿" if asset_id.startswith("C") else "16:9横版纪实场景构图、非对称三分线"
    return f"{ALL[asset_id]}。{aspect}。{REF_STYLE}{NO_TEXT}{NO_GORE}{NEGATIVE}"


def api(path: str, key: str, payload: dict | None = None, method: str = "POST") -> tuple[int, dict | str]:
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Authorization": f"Bearer {key}",
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            raw = r.read().decode("utf-8", "replace")
            try:
                return r.status, json.loads(raw)
            except ValueError:
                return r.status, raw
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        return 0, f"{type(e).__name__}: {e}"


def generate_one(asset_id: str, key: str) -> bytes:
    size = "1024x1792" if asset_id.startswith("C") else "1536x864"
    payload = {"model": MODEL, "prompt": build_prompt(asset_id), "n": 1, "size": size}
    code, body = api("/v1/images/generations", key, payload)
    if code != 200 or not isinstance(body, dict):
        raise RuntimeError(f"HTTP {code}: {str(body)[:300]}")
    item = (body.get("data") or [{}])[0]
    if item.get("b64_json"):
        return base64.b64decode(item["b64_json"])
    url = item.get("url")
    if not url:
        raise RuntimeError(f"响应里既无 b64 也无 url: {str(body)[:300]}")
    with urllib.request.urlopen(url, timeout=180) as r:
        return r.read()


def main() -> int:
    ap = argparse.ArgumentParser(description="第五十五期阿尔丹杜雅案参考图生成")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--generate", action="store_true")
    ap.add_argument("--batch", type=int, default=0)
    ap.add_argument("--only", default="")
    ap.add_argument("--force", action="store_true",
                    help="重新生成 --only 指定的图，即使文件已存在")
    args = ap.parse_args()

    if args.plan or not args.generate:
        for i in ALL:
            print(f"\n[{i}]\n{build_prompt(i)}")
        print(f"\n共 {len(ALL)} 张（人物 8 + 场景 30）")
        return 0

    key = os.environ.get("AGNES_API_KEY", "").strip()
    if not key:
        raise SystemExit("缺少 AGNES_API_KEY")

    if args.only:
        ids = [x.strip() for x in args.only.split(",") if x.strip() in ALL]
        if not args.force:
            print("NOTE: --only 已指定具体资产，默认按 --force 重画", flush=True)
            args.force = True
    elif args.batch:
        lo = (args.batch - 1) * 10
        ids = list(ALL)[lo:lo + 10]
    else:
        ids = [i for i in ALL if not (REF / f"{i}.png").is_file()]

    REF.mkdir(parents=True, exist_ok=True)
    ok, bad = [], []
    for asset_id in ids:
        dest = REF / f"{asset_id}.png"
        if dest.is_file() and dest.stat().st_size > 30000 and not args.force:
            print(f"SKIP {asset_id}（已存在；要重画请加 --force）", flush=True)
            ok.append(asset_id)
            continue
        try:
            for attempt in range(5):
                try:
                    print(f"GEN {asset_id} …", flush=True)
                    data = generate_one(asset_id, key)
                    break
                except RuntimeError as exc:
                    if "HTTP 429" in str(exc) and attempt < 4:
                        delay = 60 * (attempt + 1)
                        print(f"  429 backs off {delay}s (attempt {attempt + 1})", flush=True)
                        time.sleep(delay)
                        continue
                    raise
            if len(data) < 20000:
                raise RuntimeError(f"图片过小 {len(data)} 字节")
            dest.write_bytes(data)
            print(f"  OK {asset_id} {len(data)/1024:.0f} KB sha256={hashlib.sha256(data).hexdigest()[:16]}", flush=True)
            ok.append(asset_id)
        except Exception as exc:  # noqa: BLE001
            print(f"  FAIL {asset_id}: {exc}", flush=True)
            bad.append(asset_id)
        time.sleep(2)

    print(f"\nDONE ok={len(ok)} fail={len(bad)}", flush=True)
    if bad:
        print("失败：" + ",".join(bad), flush=True)
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
