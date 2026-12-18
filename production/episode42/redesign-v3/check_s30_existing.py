#!/usr/bin/env python3
"""Poll and fetch the already-submitted S30 task only. This module has no create/POST path."""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import generate_v3 as v3


def main() -> int:
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("GITHUB_REF") != f"refs/heads/{v3.BRANCH}":
        raise v3.StopRun("S30 status polling is restricted to the fixed-branch GitHub Action.")
    if not os.getenv("AGNES_API_KEY", "").strip():
        raise v3.StopRun("AGNES_API_KEY missing; no task was queried.")
    plan, shots, marker = v3.read_approved()
    doc = v3.read_results()
    row = doc.get("shots", {}).get("S30", {})
    if row.get("status") != "submitted" or not row.get("video_id"):
        raise v3.StopRun("S30 is not in submitted state with a recorded task ID; refusing any create call.")
    shot = next(s for s in shots if s["id"] == "S30")
    video_id = str(row["video_id"])
    base = os.getenv("AGNES_BASE_URL", "https://apihub.agnes-ai.com").strip().rstrip("/")
    if base.endswith("/v1"):
        base = base[:-3]

    print("READ_ONLY: polling the recorded S30 task ID; no new task will be created.", flush=True)
    try:
        final, video_url = v3.poll(os.environ["AGNES_API_KEY"].strip(), video_id, shot, base)
    except v3.StopRun as exc:
        row["last_poll_error"] = str(exc)[:500]
        row["last_poll_failed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        v3.persist(doc, "read-only S30 status query stopped; no create call")
        raise

    if not video_url:
        row.update({"status": "failed", "provider_status": str(final.get("status", "failed"))})
        row["last_poll_failed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        v3.persist(doc, "S30 existing provider task failed; no replacement created")
        print(f"S30 existing task is terminal: {row['provider_status']}; no retry.", file=sys.stderr, flush=True)
        return 2

    target = v3.CLIPS / "S30.mp4"
    digest, size = v3.download(video_url, target)
    row.update({
        "status": "completed",
        "video_url": video_url,
        "sha256": digest,
        "bytes": size,
        "provider_status": str(final.get("status", "completed")),
        "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    })
    v3.persist(doc, "download existing completed S30 task; no create call")
    print(f"S30 existing task downloaded: {size} bytes; create calls: 0.", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except v3.StopRun as exc:
        print(f"READ_ONLY_STOP: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(2)
