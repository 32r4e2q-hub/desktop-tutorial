#!/usr/bin/env python3
"""确认 Agnes 生图：/v1/images/generations + agnes-image-2.5-flash。"""
from __future__ import annotations
import json, os, traceback, urllib.error, urllib.request
from pathlib import Path

BASE = "https://apihub.agnes-ai.com"
LOG = Path("production/leibel_case/IMAGE_API_PROBE.log")
buf: list[str] = []


def note(s: str) -> None:
    print(s, flush=True); buf.append(s); LOG.write_text("\n".join(buf) + "\n", encoding="utf-8")


def post(path: str, key: str, payload: dict) -> tuple[int, str]:
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        return 0, f"{type(e).__name__}: {e}"


def main() -> int:
    key = os.environ["AGNES_API_KEY"].strip()
    note("=== 指定 model 后重试 ===")
    for model in ("agnes-image-2.5-flash", "agnes-image-2.1-flash", "agnes-image-2.0-flash"):
        for size in ("1024x1792", "1024x1024"):
            code, body = post("/v1/images/generations", key,
                              {"model": model, "prompt": "a photorealistic portrait of a woman, cinematic",
                               "n": 1, "size": size})
            note(f"{model} size={size} -> HTTP {code} :: {' '.join(body.split())[:400]}")
            if code == 200:
                Path("production/leibel_case/IMAGE_API_FOUND.json").write_text(body, encoding="utf-8")
                note("*** 可用 ***")
                return 0
    note("DONE-未找到")
    return 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception:
        note("FATAL\n" + traceback.format_exc()); raise SystemExit(1)
