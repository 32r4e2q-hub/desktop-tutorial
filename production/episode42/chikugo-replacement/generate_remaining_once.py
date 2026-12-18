#!/usr/bin/env python3
"""Submit only S06–S30 once, under the user's capped 150-second continuation authorization."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import time

import generate_chikugo as api

HERE = Path(__file__).resolve().parent
PLAN = HERE / "shots-v1.json"
APPROVAL = HERE / "approval-v1.json"
PRIOR_RESULTS = HERE / "results-v1.json"
REQUEST = HERE / "GEN_CONTINUATION_REQUEST"
RESULTS = HERE / "results-continuation-v1.json"
CLIPS = Path("work/episode42-chikugo-continuation/clips")
CREATE_GAP_SECONDS = 300


class ContinuationError(RuntimeError):
    pass


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_checkpoint(doc: dict) -> None:
    doc["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    RESULTS.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def validate() -> tuple[list[dict], dict]:
    marker = json.loads(REQUEST.read_text(encoding="utf-8"))
    plan_bytes = PLAN.read_bytes()
    approval_bytes = APPROVAL.read_bytes()
    prior_bytes = PRIOR_RESULTS.read_bytes()
    plan = json.loads(plan_bytes)
    approval = json.loads(approval_bytes)
    prior = json.loads(prior_bytes)

    expected_ids = [f"S{i:02d}" for i in range(6, 31)]
    if marker.get("request_id") != "episode42-chikugo-remaining-s06-s30-v1":
        raise ContinuationError("Continuation request ID mismatch.")
    if marker.get("authorization") != "user selected remaining_once in response to capped-budget clarification":
        raise ContinuationError("No matching user authorization record.")
    if marker.get("approved") is not True or marker.get("maximum_seconds") != 150:
        raise ContinuationError("Continuation must have the user's exact 150-second cap.")
    if marker.get("shot_ids") != expected_ids or marker.get("automatic_retries") is not False:
        raise ContinuationError("Only S06–S30 once each are authorized; no retries.")
    if marker.get("excluded_uncertain_shot") != "S05" or marker.get("excluded_submitted_shots") != ["S01", "S02", "S03", "S04"]:
        raise ContinuationError("Previously submitted or ambiguous shots must be excluded.")
    if marker.get("plan_sha256") != hashlib.sha256(plan_bytes).hexdigest():
        raise ContinuationError("Approved shot plan changed after continuation approval.")
    if marker.get("approval_sha256") != hashlib.sha256(approval_bytes).hexdigest():
        raise ContinuationError("Approval record changed after continuation request was sealed.")
    if marker.get("prior_results_sha256") != hashlib.sha256(prior_bytes).hexdigest():
        raise ContinuationError("Prior results changed after the continuation request was sealed.")
    if (approval.get("project_id") != "episode42-chikugo-recycling-shop-replacement"
            or approval.get("execution_authorized") is not True
            or approval.get("voice_id_proposed") != "voice-11"):
        raise ContinuationError("Project approval does not match this replacement project.")
    if prior.get("run_conclusion") != "failure" or prior.get("batch_status") != "stopped_incomplete_no_retry":
        raise ContinuationError("Prior one-shot batch is not in the expected stopped state.")
    for i in range(1, 5):
        row = prior.get("shots", {}).get(f"S{i:02d}", {})
        if row.get("status") != "submitted" or not row.get("video_id"):
            raise ContinuationError(f"S{i:02d} is not a confirmed submitted shot; refusing continuation.")
    uncertain = prior.get("shots", {}).get("S05", {})
    if uncertain.get("status") != "unknown":
        raise ContinuationError("S05 must remain excluded with unknown status.")
    for sid in expected_ids:
        if prior.get("shots", {}).get(sid, {}).get("status") != "not_submitted":
            raise ContinuationError(f"{sid} is not confirmed unsubmitted; refusing duplicate creation.")

    shots = plan.get("shots", [])
    if [shot.get("id") for shot in shots] != [f"S{i:02d}" for i in range(1, 31)]:
        raise ContinuationError("Approved plan must contain S01–S30 in order.")
    by_id = {shot["id"]: shot for shot in shots}
    selected = [by_id[sid] for sid in expected_ids]
    if sum(shot.get("seconds", 0) for shot in selected) != 150:
        raise ContinuationError("Selected shot seconds exceed or differ from the authorized 150 seconds.")
    for shot in selected:
        if (shot.get("seconds") != 6 or shot.get("model", api.MODEL) != api.MODEL
                or shot.get("size", "720P") != "720P" or shot.get("aspect_ratio", "16:9") != "16:9"
                or shot.get("mode", "text") != "text" or shot.get("n", 1) != 1):
            raise ContinuationError(f"{shot['id']}: request parameters do not match the approved plan.")
        if hashlib.sha256(shot["prompt"].encode("utf-8")).hexdigest() != shot.get("prompt_sha256"):
            raise ContinuationError(f"{shot['id']}: prompt hash mismatch.")
        if shot.get("reference_image_urls") not in (None, []):
            raise ContinuationError(f"{shot['id']}: reuse of prior-case references is prohibited.")
        if "no readable text" not in shot["prompt"].lower() or "no violence" not in shot["prompt"].lower():
            raise ContinuationError(f"{shot['id']}: approved safety constraints missing.")
    return selected, marker


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    shots, marker = validate()
    print("VALID_CONTINUATION shots=S06-S30 seconds=150 retries=0 excluded=S01-S05", flush=True)
    if args.validate_only:
        return 0
    if not args.execute:
        parser.error("pass --validate-only or --execute")
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("GITHUB_REF") != "refs/heads/arena/315d3a6a-desktop-tutorial":
        raise ContinuationError("Execution is restricted to the approved one-time GitHub Actions run.")
    if os.getenv("GITHUB_RUN_ATTEMPT") != "1":
        raise ContinuationError("Workflow reruns are forbidden; no create request made.")
    key = os.getenv("AGNES_API_KEY", "")
    if not key:
        raise ContinuationError("AGNES_API_KEY is unavailable; no create request made.")
    if RESULTS.exists():
        raise ContinuationError("A continuation result file already exists; refusing a second batch.")
    raw_base = os.getenv("AGNES_BASE_URL", "https://apihub.agnes-ai.com").strip().rstrip("/")
    base_url = raw_base[:-3] if raw_base.endswith("/v1") else raw_base
    run_id = os.getenv("GITHUB_RUN_ID", "")
    if not run_id.isdigit():
        raise ContinuationError("Missing GitHub Actions run ID.")

    doc = {
        "request_id": marker["request_id"],
        "authorization_seconds": 150,
        "submitted_seconds_cap": 150,
        "run_id": run_id,
        "run_attempt": "1",
        "status": "in_progress",
        "excluded_shots": ["S01", "S02", "S03", "S04", "S05"],
        "shots": {},
    }
    write_checkpoint(doc)
    last_create = 0.0
    for shot in shots:
        sid = shot["id"]
        row = {"id": sid, "status": "creating", "seconds": 6,
               "prompt_sha256": shot["prompt_sha256"],
               "pre_create_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")}
        doc["shots"][sid] = row
        write_checkpoint(doc)
        if last_create:
            delay = CREATE_GAP_SECONDS - (time.time() - last_create)
            if delay > 0:
                print(f"{sid}: waiting {delay:.0f}s for create spacing", flush=True)
                time.sleep(delay)
        try:
            code, body, text, _ = api.request("POST", base_url + "/v1/videos", key, api.payload_for(shot), timeout=120)
        except Exception as exc:
            row.update({"status": "unknown", "error": f"POST outcome ambiguous ({type(exc).__name__}); never retry."})
            doc["status"] = "stopped_ambiguous_no_retry"
            write_checkpoint(doc)
            raise ContinuationError(f"{sid}: create outcome ambiguous; stopping all later requests.") from exc
        last_create = time.time()
        if not 200 <= code < 300 or body is None:
            row.update({"status": "unknown" if code >= 500 else "create_rejected",
                        "http_status": code, "error": text[:300] + "; never retry."})
            doc["status"] = "stopped_create_error_no_retry"
            write_checkpoint(doc)
            raise ContinuationError(f"{sid}: provider returned HTTP {code}; no later create requests sent.")
        video_id = api.nested_id(body, ("video_id", "videoId"))
        task_id = api.nested_id(body, ("id", "task_id", "taskId"))
        if not video_id:
            row.update({"status": "unknown", "task_id": task_id or None,
                        "error": "Create response omitted video ID; outcome unresolved; never retry."})
            doc["status"] = "stopped_ambiguous_no_retry"
            write_checkpoint(doc)
            raise ContinuationError(f"{sid}: response has no video ID; stopping to prevent duplicates.")
        row.update({"status": "submitted", "video_id": video_id,
                    "task_id": task_id or None,
                    "submitted_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")})
        write_checkpoint(doc)
        print(f"{sid}: submitted once; no create retry", flush=True)

    doc["status"] = "all_25_submitted_polling"
    write_checkpoint(doc)
    for shot in shots:
        sid = shot["id"]
        row = doc["shots"][sid]
        try:
            final, video_url = api.poll(key, row["video_id"], shot, base_url)
            if not video_url:
                row.update({"status": "failed", "provider_status": str(final.get("status", "failed"))})
                doc["status"] = "stopped_provider_failure_no_retry"
                write_checkpoint(doc)
                raise ContinuationError(f"{sid}: provider task failed; no replacement request.")
            path = Path(CLIPS / f"{sid}.mp4")
            digest, size = api.download(video_url, path)
            row.update({"status": "completed", "clip_path": path.as_posix(), "bytes": size,
                        "sha256": digest,
                        "provider_status": str(final.get("status", "completed")),
                        "completed_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")})
            write_checkpoint(doc)
        except Exception as exc:
            if row.get("status") not in {"failed", "completed"}:
                row.update({"status": "poll_or_download_failed", "error": f"{type(exc).__name__}: {exc}; no generation retry."})
            doc["status"] = "stopped_poll_or_download_error_no_retry"
            write_checkpoint(doc)
            raise
    doc["status"] = "all_25_clips_completed"
    doc["note"] = "These S06-S30 clips do not constitute a full 180-second film; S01-S04 were not downloaded as source clips and S05 is ambiguous. No publication authorization is implied."
    write_checkpoint(doc)
    print(f"CONTINUATION_COMPLETE shots={len(shots)} seconds=150", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ContinuationError, OSError, ValueError, KeyError) as exc:
        print(f"SAFE_STOP: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(2)
