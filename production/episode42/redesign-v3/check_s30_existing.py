#!/usr/bin/env python3
"""Poll/download only the already-submitted S30 task. There is deliberately no create/POST path."""
from __future__ import annotations

import os
import sys
import time

import generate_v3 as v3


def record(doc: dict, row: dict, message: str) -> None:
    v3.persist(doc, message)
    print(message, flush=True)


def main() -> int:
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("GITHUB_REF") != f"refs/heads/{v3.BRANCH}":
        raise v3.StopRun("S30 status polling is restricted to the fixed-branch GitHub Action.")
    if not os.getenv("AGNES_API_KEY", "").strip():
        raise v3.StopRun("AGNES_API_KEY missing; no task was queried.")

    doc = v3.read_results()
    row = doc.get("shots", {}).get("S30", {})
    if row.get("status") != "submitted" or not row.get("video_id"):
        raise v3.StopRun("S30 is not in submitted state with a recorded task ID; refusing any create call.")
    plan, shots, _marker = v3.read_approved()
    shot = next(s for s in shots if s["id"] == "S30")
    video_id = str(row["video_id"])
    base = (os.getenv("AGNES_BASE_URL", "").strip() or "https://apihub.agnes-ai.com").rstrip("/")
    if base.endswith("/v1"):
        base = base[:-3]

    print("READ_ONLY: polling the recorded S30 task ID; no new task will be created.", flush=True)
    try:
        final, video_url = v3.poll(os.environ["AGNES_API_KEY"].strip(), video_id, shot, base)
    except Exception as exc:
        row["last_poll_error_type"] = type(exc).__name__
        row["last_poll_error"] = str(exc).replace(os.getenv("AGNES_API_KEY", ""), "[REDACTED]")[:250]
        row["last_poll_failed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        record(doc, row, "S30 read-only poll errored; existing task ID retained; no create call.")
        raise

    if not video_url:
        row.update({"status": "failed", "provider_status": str(final.get("status", "failed"))})
        row["last_poll_failed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        record(doc, row, "S30 existing provider task is terminal; no replacement task created.")
        print(f"Existing S30 task terminal status: {row['provider_status']}; no retry.", file=sys.stderr, flush=True)
        return 2

    target = v3.CLIPS / "S30.mp4"
    target.parent.mkdir(parents=True, exist_ok=True)
    last_error = None
    for attempt in range(1, 4):
        try:
            digest, size = v3.download(video_url, target)
            break
        except Exception as exc:
            last_error = exc
            target.with_suffix(target.suffix + ".part").unlink(missing_ok=True)
            row["download_attempts"] = attempt
            row["last_download_error_type"] = type(exc).__name__
            row["last_download_failed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            v3.persist(doc, f"S30 existing-task download attempt {attempt} failed; no create call")
            if attempt < 3:
                time.sleep(10 * attempt)
    else:
        print(f"Existing S30 task is complete, but result download failed: {type(last_error).__name__}; no new task.", file=sys.stderr, flush=True)
        return 3

    row.update({
        "status": "completed",
        "sha256": digest,
        "bytes": size,
        "provider_status": str(final.get("status", "completed")),
        "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    })
    row.pop("last_download_error_type", None)
    record(doc, row, "Downloaded the existing completed S30 task; generation create calls: 0.")
    print(f"S30 existing task saved: {size} bytes; create calls: 0.", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"READ_ONLY_FAILURE {type(exc).__name__}: {str(exc)[:250]}", file=sys.stderr, flush=True)
        raise SystemExit(2)
