#!/usr/bin/env python3
"""探测 Agnes 生图端点。所有输出都写盘，绝不静默失败。"""
from __future__ import annotations

import json
import os
import traceback
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://apihub.agnes-ai.com"
LOG = Path("production/leibel_case/IMAGE_API_PROBE.log")
buf: list[str] = []


def note(line: str) -> None:
    print(line, flush=True)
    buf.append(line)
    LOG.write_text("\n".join(buf) + "\n", encoding="utf-8")


def http(method: str, url: str, key: str, payload: dict | None = None) -> tuple[int, str]:
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Authorization": f"Bearer {key}",
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        return 0, f"{type(e).__name__}: {e}"


def main() -> int:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    key = os.environ.get("AGNES_API_KEY", "").strip()
    note(f"key_present={bool(key)} len={len(key)}")

    note("\n=== 模型列表 ===")
    for path in ("/v1/models", "/models"):
        code, body = http("GET", BASE + path, key)
        note(f"GET {path} -> HTTP {code}")
        note(body[:3000])

    note("\n=== 生图端点 ===")
    cands = ["/v1/images/generations", "/v1/image/generations", "/images/generations",
             "/v1/images/generate", "/v1/image/generate", "/v1/agnes/image"]
    for path in cands:
        code, body = http("POST", BASE + path, key,
                          {"prompt": "a red apple", "n": 1, "size": "1024x1024"})
        note(f"POST {path} -> HTTP {code} :: {' '.join(body.split())[:300]}")
    note("\nDONE")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception:
        note("FATAL\n" + traceback.format_exc())
        raise SystemExit(1)
