#!/usr/bin/env python3
"""Seal the approved Chikugo plan and create its one-shot generation marker."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN = HERE / "shots-v1.json"
APPROVAL = HERE / "approval-v1.json"
REQUEST = HERE / "GEN_REQUEST"
MODEL = "agnes-video-2.5-flash"
SAFETY_SUFFIX = " Safety: no violence, no readable text, no identifiable faces, no logos."


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    approval = json.loads(APPROVAL.read_text(encoding="utf-8"))
    shots = plan["shots"]
    if len(shots) != 30 or sum(shot["seconds"] for shot in shots) != 180:
        raise SystemExit("Refusing to seal a plan other than 30 shots / 180 seconds.")
    for shot in shots:
        if not shot["prompt"].endswith(SAFETY_SUFFIX):
            shot["prompt"] += SAFETY_SUFFIX
        shot["prompt_sha256"] = sha256(shot["prompt"].encode("utf-8"))
        payload = {
            "model": MODEL,
            "prompt": shot["prompt"],
            "seconds": "6",
            "size": "720P",
            "aspect_ratio": "16:9",
            "mode": "text",
            "n": 1,
        }
        shot["request_sha256"] = sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8"))
    plan["model"] = MODEL
    plan["resolution"] = "720P"
    plan["aspect_ratio"] = "16:9"
    plan["mode"] = "text"
    plan["approval_status"] = "approved_by_user"
    plan_bytes = (json.dumps(plan, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    PLAN.write_bytes(plan_bytes)
    approval_bytes = APPROVAL.read_bytes()
    if approval.get("execution_authorized") is not True or approval.get("new_video_generation_seconds_requested") != 180:
        raise SystemExit("Approval record does not authorize exactly 180 seconds.")
    marker = {
        "request_id": "episode42-chikugo-replacement-v1-180s-one-shot",
        "request_version": "chikugo-replacement-v1",
        "approval": "approved",
        "execution_authorized": True,
        "quota_confirmed_by_user": True,
        "quota_confirmed_seconds": 180,
        "single_submission_only": True,
        "auto_retry_create": False,
        "shot_count": 30,
        "requested_seconds": 180,
        "model": MODEL,
        "plan_sha256": sha256(plan_bytes),
        "approval_sha256": sha256(approval_bytes),
        "source_youtube_id": "czsOI_HJ550",
        "reuse_previous_case_assets": False,
        "approval_recorded": "2026-12-05",
    }
    REQUEST.write_text(json.dumps(marker, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Sealed plan: 30 clips, 180s; one submission, no automatic retry.")
    print(f"Plan SHA-256: {sha256(plan_bytes)}")
    print(f"Approval SHA-256: {sha256(approval_bytes)}")


if __name__ == "__main__":
    main()
