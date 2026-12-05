#!/usr/bin/env python3
"""探测 Agnes 的图片生成端点（Agnes 文档称支持 text-to-image）。

在 CI runner 上跑（沙箱出口封了 apihub.agnes-ai.com）。
依次试常见路径与模型名，打印每个组合的真实响应，找到可用组合就存一张样图。

    python3 production/leibel_case/probe_image_api.py
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://apihub.agnes-ai.com"

# 候选端点（OpenAI 兼容风格 + 常见变体）
ENDPOINTS = [
    ("/v1/images/generations", {"prompt": "a red apple on a wooden table", "n": 1, "size": "1024x1024"}),
    ("/v1/image/generations", {"prompt": "a red apple on a wooden table", "n": 1, "size": "1024x1024"}),
    ("/images/generations", {"prompt": "a red apple on a wooden table", "n": 1, "size": "1024x1024"}),
    ("/v1/images/generate", {"prompt": "a red apple on a wooden table", "n": 1}),
    ("/v1/image/generate", {"prompt": "a red apple on a wooden table", "n": 1}),
]

# 候选模型名（不同网关命名习惯）
MODELS = [
    None,
    "agnes-image-1.0",
    "agnes-image-2.0",
    "agnes-image-2.5",
    "dall-e-3",
    "flux-1.1-pro",
    "flux-schnell",
    "gpt-image-1",
    "image-1",
]


def call(path: str, payload: dict, key: str) -> tuple[int, str]:
    url = BASE + path
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                 "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001
        return 0, f"{type(exc).__name__}: {exc}"


def main() -> int:
    key = os.environ.get("AGNES_API_KEY", "").strip()
    if not key:
        raise SystemExit("缺少 AGNES_API_KEY")

    log = []
    print("=== 1. 探测端点（不带 model 字段）===", flush=True)
    working = []
    for path, payload in ENDPOINTS:
        code, body = call(path, payload, key)
        snippet = " ".join(body.split())[:400]
        print(f"{path:32s} HTTP {code}  {snippet}", flush=True)
        log.append(f"[{path}] HTTP {code}\n{snippet}\n")
        # 404/405 = 路径不存在；401/403 = 认证；400 = 路径对但参数不对
        if code not in (404, 405):
            working.append(path)
    Path("production/leibel_case/IMAGE_API_PROBE.log").write_text("\n".join(log), encoding="utf-8")

    if not working:
        print("\n所有候选端点都不存在。", flush=True)
        return 1

    print(f"\n=== 2. 对可用端点试模型名 ===", flush=True)
    for path in working:
        base_payload = dict(next(p for pt, p in ENDPOINTS if pt == path))
        for model in MODELS:
            payload = dict(base_payload)
            if model:
                payload["model"] = model
            code, body = call(path, payload, key)
            snippet = " ".join(body.split())[:200]
            label = model or "(无 model 字段)"
            print(f"  {path:30s} {label:18s} HTTP {code}  {snippet}", flush=True)
            log.append(f"[{path} model={model}] HTTP {code}\n{snippet}\n")
            Path("production/leibel_case/IMAGE_API_PROBE.log").write_text("\n".join(log), encoding="utf-8")
            if code == 200:
                try:
                    doc = json.loads(body)
                except ValueError:
                    continue
                if doc.get("data") or doc.get("url") or doc.get("image"):
                    print(f"\n*** 可用组合: POST {path}  model={model} ***", flush=True)
                    out = {"endpoint": path, "model": model, "sample": doc}
                    with open("production/leibel_case/IMAGE_API_FOUND.json", "w", encoding="utf-8") as f:
                        json.dump(out, f, ensure_ascii=False, indent=2)
                    print("已写入 IMAGE_API_FOUND.json", flush=True)
                    return 0
    print("\n没有找到可用组合。", flush=True)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
