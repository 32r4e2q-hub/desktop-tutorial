#!/usr/bin/env python3
"""Use the remaining approved 150 seconds for S06–S30, then render if all shots are available."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import generate_chikugo as api

HERE = Path(__file__).resolve().parent
PLAN = HERE / "shots-v1.json"
APPROVAL = HERE / "approval-v1.json"
PRIOR_RESULTS = HERE / "results-v1.json"
RECOVERY_REPORT = HERE / "recovery-report-v1.json"
REQUEST = HERE / "GEN_CONTINUATION_REQUEST"
RESULTS = HERE / "results-continuation-v2.json"
WORK = Path("work/episode42-chikugo-first-cut")
CLIPS = WORK / "clips"
VISUAL = WORK / "episode42-chikugo-visual-180s.mp4"
FINAL = WORK / "episode42-chikugo-replacement-v1-180s.mp4"
CREATE_GAP_SECONDS = 300


class ContinuationError(RuntimeError):
    pass


def write_checkpoint(doc: dict) -> None:
    doc["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def validate() -> tuple[list[dict], dict, dict]:
    marker = json.loads(REQUEST.read_text(encoding="utf-8"))
    plan_bytes = PLAN.read_bytes()
    approval_bytes = APPROVAL.read_bytes()
    prior_bytes = PRIOR_RESULTS.read_bytes()
    recovery_bytes = RECOVERY_REPORT.read_bytes()
    plan = json.loads(plan_bytes)
    approval = json.loads(approval_bytes)
    prior = json.loads(prior_bytes)
    recovery = json.loads(recovery_bytes)
    expected_ids = [f"S{i:02d}" for i in range(6, 31)]

    if marker.get("request_id") != "episode42-chikugo-first-cut-missing-s06-s30-v3":
        raise ContinuationError("First-cut request ID mismatch.")
    if marker.get("user_instruction") != "continue until first cut; original 180-second authorization, reuse known S01-S05 tasks":
        raise ContinuationError("Request does not match the user's first-cut instruction.")
    if (marker.get("approved") is not True or marker.get("total_authorized_seconds") != 180
            or marker.get("already_created_seconds") != 30 or marker.get("maximum_seconds") != 150):
        raise ContinuationError("The remaining requests must stay within the original 180-second cap.")
    if marker.get("shot_ids") != expected_ids or marker.get("automatic_retries") is not False:
        raise ContinuationError("Only S06–S30 once each are authorized; no create retries.")
    if marker.get("excluded_existing_shots") != ["S01", "S02", "S03", "S04", "S05"]:
        raise ContinuationError("Known existing tasks must be polled/reused, never recreated.")
    if marker.get("plan_sha256") != hashlib.sha256(plan_bytes).hexdigest():
        raise ContinuationError("Approved plan changed after request seal.")
    if marker.get("approval_sha256") != hashlib.sha256(approval_bytes).hexdigest():
        raise ContinuationError("Approval changed after request seal.")
    if marker.get("prior_results_sha256") != hashlib.sha256(prior_bytes).hexdigest():
        raise ContinuationError("Prior results changed after request seal.")
    if marker.get("recovery_report_sha256") != hashlib.sha256(recovery_bytes).hexdigest():
        raise ContinuationError("Recovered task IDs changed after request seal.")
    if (approval.get("project_id") != "episode42-chikugo-recycling-shop-replacement"
            or approval.get("execution_authorized") is not True
            or approval.get("voice_id_proposed") != "voice-11"):
        raise ContinuationError("Project approval does not match this case.")
    if prior.get("run_conclusion") != "failure" or recovery.get("mode", "").find("read-only recovery") != 0:
        raise ContinuationError("Expected failed first batch and read-only recovery record.")
    for sid in [f"S{i:02d}" for i in range(1, 6)]:
        row = recovery.get("shots", {}).get(sid, {})
        if not (row.get("video_id") or row.get("task_id")):
            raise ContinuationError(f"{sid} has no existing task ID to recover; refusing to duplicate it.")
    for sid in expected_ids:
        row = recovery.get("shots", {}).get(sid, {})
        if row.get("video_id") or row.get("task_id"):
            raise ContinuationError(f"{sid} already has a provider task ID; refusing duplicate creation.")
    shots = plan.get("shots", [])
    if [s.get("id") for s in shots] != [f"S{i:02d}" for i in range(1, 31)]:
        raise ContinuationError("Approved plan must contain exactly S01–S30.")
    by_id = {s["id"]: s for s in shots}
    selected = [by_id[sid] for sid in expected_ids]
    if sum(s.get("seconds", 0) for s in selected) != 150:
        raise ContinuationError("S06–S30 must total exactly the remaining 150 seconds.")
    for shot in selected:
        if (shot.get("seconds") != 6 or shot.get("model", api.MODEL) != api.MODEL
                or shot.get("size", "720P") != "720P" or shot.get("aspect_ratio", "16:9") != "16:9"
                or shot.get("mode", "text") != "text" or shot.get("n", 1) != 1
                or hashlib.sha256(shot["prompt"].encode("utf-8")).hexdigest() != shot.get("prompt_sha256")
                or shot.get("reference_image_urls") not in (None, [])):
            raise ContinuationError(f"{shot.get('id')}: invalid or changed request parameters.")
        if "no readable text" not in shot["prompt"].lower() or "no violence" not in shot["prompt"].lower():
            raise ContinuationError(f"{shot['id']}: approved safety constraints missing.")
    return selected, marker, recovery


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    shots, marker, recovery = validate()
    print("VALID_FIRST_CUT new_shots=S06-S30 new_seconds=150 reused_tasks=S01-S05 total=180 retries=0", flush=True)
    if args.validate_only:
        return 0
    if not args.execute:
        parser.error("pass --validate-only or --execute")
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("GITHUB_REF") != "refs/heads/arena/315d3a6a-desktop-tutorial":
        raise ContinuationError("Execution restricted to the fixed GitHub Actions branch.")
    if os.getenv("GITHUB_RUN_ATTEMPT") != "1":
        raise ContinuationError("Workflow reruns forbidden; no create request made.")
    key = os.getenv("AGNES_API_KEY", "")
    if not key:
        raise ContinuationError("AGNES_API_KEY unavailable; no create request made.")
    if RESULTS.exists():
        raise ContinuationError("Continuation receipts already exist; refusing a second execution.")
    raw_base = (os.getenv("AGNES_BASE_URL", "") or "https://apihub.agnes-ai.com").strip().rstrip("/")
    if not raw_base:
        raw_base = "https://apihub.agnes-ai.com"
    base = raw_base[:-3] if raw_base.endswith("/v1") else raw_base
    if not base.startswith("https://"):
        raise ContinuationError("AGNES_BASE_URL must resolve to an HTTPS base URL; no requests sent.")
    run_id = os.getenv("GITHUB_RUN_ID", "")
    if not run_id.isdigit():
        raise ContinuationError("Missing GitHub Actions run ID.")

    WORK.mkdir(parents=True, exist_ok=True)
    CLIPS.mkdir(parents=True, exist_ok=True)
    api.WORK, api.CLIPS, api.SILENT = WORK, CLIPS, VISUAL
    doc = {
        "request_id": marker["request_id"],
        "run_id": run_id,
        "run_attempt": "1",
        "total_authorized_seconds": 180,
        "reused_existing_seconds": 30,
        "new_generation_seconds_cap": 150,
        "status": "in_progress",
        "create_retries": 0,
        "shots": {},
    }
    write_checkpoint(doc)

    # Poll and download only the five pre-existing task IDs. Never create these again.
    for sid in [f"S{i:02d}" for i in range(1, 6)]:
        source = recovery["shots"][sid]
        video_id = str(source.get("video_id") or source.get("task_id"))
        row = {"id": sid, "status": "polling_existing", "video_id": video_id, "seconds": 6}
        doc["shots"][sid] = row
        write_checkpoint(doc)
        try:
            final, url = api.poll(key, video_id, {"id": sid}, base)
            if not url:
                row.update({"status": "existing_task_failed", "provider_status": str(final.get("status", "failed"))})
                write_checkpoint(doc)
                continue
            digest, size = api.download(url, CLIPS / f"{sid}.mp4")
            row.update({"status": "completed", "bytes": size, "sha256": digest,
                        "provider_status": str(final.get("status", "completed")), "completed_at": now()})
        except Exception as exc:
            row.update({"status": "existing_task_recovery_error", "error": f"{type(exc).__name__}: {exc}"})
        write_checkpoint(doc)

    last_create = 0.0
    for shot in shots:
        sid = shot["id"]
        row = {"id": sid, "status": "creating", "seconds": 6,
               "prompt_sha256": shot["prompt_sha256"], "pre_create_at": now()}
        doc["shots"][sid] = row
        write_checkpoint(doc)
        if last_create:
            delay = 300 - (time.time() - last_create)
            if delay > 0:
                print(f"{sid}: spacing wait {delay:.0f}s", flush=True)
                time.sleep(delay)
        last_create = time.time()
        try:
            code, body, text, _ = api.request("POST", base + "/v1/videos", key, api.payload_for(shot), timeout=120)
        except Exception as exc:
            row.update({"status": "unknown", "error": f"Create outcome ambiguous ({type(exc).__name__}); no retry."})
            write_checkpoint(doc)
            print(f"{sid}: outcome unknown; proceeding to next unique shot, no retry", flush=True)
            continue
        if not 200 <= code < 300 or body is None:
            row.update({"status": "unknown" if code >= 500 else "create_rejected",
                        "http_status": code, "error": text[:300] + "; no retry."})
            write_checkpoint(doc)
            print(f"{sid}: provider HTTP {code}; no retry", flush=True)
            continue
        video_id = api.nested_id(body, ("video_id", "videoId"))
        task_id = api.nested_id(body, ("id", "task_id", "taskId"))
        if not video_id:
            row.update({"status": "unknown", "task_id": task_id or None,
                        "error": "Create response omitted video ID; no retry."})
            write_checkpoint(doc)
            print(f"{sid}: missing video ID; no retry", flush=True)
            continue
        row.update({"status": "submitted", "video_id": video_id, "task_id": task_id or None,
                    "submitted_at": now()})
        write_checkpoint(doc)
        print(f"{sid}: submitted once", flush=True)

    # Poll/download only task IDs explicitly recorded in this run; never POST from the poll loop.
    doc["status"] = "polling_recorded_tasks"
    write_checkpoint(doc)
    for shot in shots:
        sid = shot["id"]
        row = doc["shots"][sid]
        if row.get("status") != "submitted":
            continue
        try:
            final, url = api.poll(key, row["video_id"], shot, base)
            if not url:
                row.update({"status": "provider_failed", "provider_status": str(final.get("status", "failed"))})
            else:
                digest, size = api.download(url, CLIPS / f"{sid}.mp4")
                row.update({"status": "completed", "bytes": size, "sha256": digest,
                            "provider_status": str(final.get("status", "completed")), "completed_at": now()})
        except Exception as exc:
            row.update({"status": "poll_or_download_error", "error": f"{type(exc).__name__}: {exc}; no create retry."})
        write_checkpoint(doc)

    missing = [f"S{i:02d}" for i in range(1, 31) if not (CLIPS / f"S{i:02d}.mp4").is_file()]
    doc["missing_shots"] = missing
    if not missing:
        try:
            api.assemble_visual(json.loads(PLAN.read_text(encoding="utf-8"))["shots"])
            render_script = HERE / "render_chikugo.py"
            result = subprocess.run([
                sys.executable, str(render_script), "--visual-artifact", str(WORK),
                "--audio-dir", str(HERE / "audio"), "--subtitle", str(HERE / "voiceover-v1.srt"),
                "--manifest", str(HERE / "audio/voice-v1.json"), "--output", str(FINAL),
            ], check=False, capture_output=True, text=True)
            doc["render_exit_code"] = result.returncode
            doc["render_log"] = (result.stdout + "\n" + result.stderr)[-12000:]
            doc["status"] = "first_cut_ready" if result.returncode == 0 else "all_visuals_render_failed"
        except Exception as exc:
            doc["status"] = "visual_assembly_failed"
            doc["render_error"] = f"{type(exc).__name__}: {exc}"
    else:
        doc["status"] = "missing_shots_no_first_cut"
    doc["first_cut_file"] = FINAL.name if doc.get("status") == "first_cut_ready" else None
    doc["human_review"] = "pending"
    doc["publication_authorized"] = False
    write_checkpoint(doc)
    print(f"FIRST_CUT_STATUS {doc['status']} complete={30-len(missing)}/30 missing={','.join(missing)}", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ContinuationError, OSError, ValueError, KeyError) as exc:
        print(f"SAFE_STOP: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(2)
