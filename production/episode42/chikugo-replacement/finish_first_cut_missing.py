#!/usr/bin/env python3
"""Generate only five confirmed-missing shots, reuse the recovered 25, and render the first cut."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import generate_chikugo as api

HERE = Path(__file__).resolve().parent
PLAN = HERE / "shots-v1.json"
APPROVAL = HERE / "approval-v1.json"
RECOVERY = HERE / "recovery-report-v1.json"
REQUEST = HERE / "FINISH_FIRST_CUT_REQUEST"
RESULTS = HERE / "results-missing-v1.json"
WORK = Path("work/episode42-chikugo-first-cut-final")
CLIPS = WORK / "clips"
VISUAL = WORK / "episode42-chikugo-visual-180s.mp4"
FINAL = WORK / "episode42-chikugo-replacement-v1-180s.mp4"
MISSING = ["S22", "S24", "S26", "S28", "S30"]


class FinishError(RuntimeError):
    pass


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def checkpoint(doc: dict) -> None:
    doc["updated_at"] = now()
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def validate(receipt_root: Path):
    marker = json.loads(REQUEST.read_text(encoding="utf-8"))
    plan_bytes = PLAN.read_bytes()
    approval_bytes = APPROVAL.read_bytes()
    recovery_bytes = RECOVERY.read_bytes()
    plan = json.loads(plan_bytes)
    approval = json.loads(approval_bytes)
    recovery = json.loads(recovery_bytes)
    if marker.get("request_id") != "episode42-chikugo-fill-five-missing-v1":
        raise FinishError("Missing-shot request ID mismatch.")
    if marker.get("user_instruction") != "continue until first cut; create only confirmed-missing shots and reuse all recovered visuals":
        raise FinishError("Request does not match the user's first-cut instruction.")
    if marker.get("approved") is not True or marker.get("shot_ids") != MISSING or marker.get("maximum_seconds") != 30:
        raise FinishError("This run may create only the five missing six-second shots (30 seconds total).")
    if marker.get("automatic_retries") is not False or marker.get("recovery_run_id") != "50493380129":
        raise FinishError("Missing-shot request must be one pass, tied to the recovered source artifacts.")
    if marker.get("plan_sha256") != hashlib.sha256(plan_bytes).hexdigest():
        raise FinishError("Approved plan changed after request seal.")
    if marker.get("approval_sha256") != hashlib.sha256(approval_bytes).hexdigest():
        raise FinishError("Approval changed after request seal.")
    if marker.get("recovery_report_sha256") != hashlib.sha256(recovery_bytes).hexdigest():
        raise FinishError("Recovered-visual report changed after request seal.")
    if (approval.get("project_id") != "episode42-chikugo-recycling-shop-replacement"
            or approval.get("execution_authorized") is not True
            or approval.get("voice_id_proposed") != "voice-11"):
        raise FinishError("Project approval mismatch.")
    if recovery.get("source_runs", [])[-1:] != ["50427786834"]:
        raise FinishError("Expected corrected generation recovery report.")
    if recovery.get("missing_shots") != MISSING or recovery.get("recovered_clip_count") != 25:
        raise FinishError("Expected exactly 25 recovered visuals and these five missing shots.")
    plan_shots = json.loads(plan_bytes)["shots"]
    by_id = {s["id"]: s for s in plan_shots}
    for i in range(1, 31):
        sid = f"S{i:02d}"
        if sid in MISSING:
            continue
        row = recovery.get("shots", {}).get(sid, {})
        if row.get("status") != "recovered_from_artifact":
            raise FinishError(f"{sid} is not confirmed recovered; refusing to render with missing sources.")
        candidates = list(receipt_root.rglob(f"{sid}.mp4"))
        if not candidates or candidates[0].stat().st_size != row.get("bytes"):
            raise FinishError(f"{sid} source clip missing or size differs from recovery receipt.")
    for sid in MISSING:
        shot = by_id[sid]
        if (shot.get("seconds") != 6 or shot.get("model", api.MODEL) != api.MODEL
                or shot.get("size", "720P") != "720P" or shot.get("aspect_ratio", "16:9") != "16:9"
                or shot.get("mode", "text") != "text" or shot.get("n", 1) != 1
                or hashlib.sha256(shot["prompt"].encode("utf-8")).hexdigest() != shot.get("prompt_sha256")
                or shot.get("reference_image_urls") not in (None, [])):
            raise FinishError(f"{sid}: generation parameters or approved prompt hash mismatch.")
    return by_id, recovery


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt-root", type=Path, required=True)
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    by_id, recovery = validate(args.receipt_root)
    print("VALID_FINISH_FIRST_CUT recovered=25 create_only=S22,S24,S26,S28,S30 seconds=30 retries=0", flush=True)
    if args.validate_only:
        return 0
    if not args.execute:
        parser.error("pass --validate-only or --execute")
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("GITHUB_REF") != "refs/heads/arena/315d3a6a-desktop-tutorial":
        raise FinishError("Execution restricted to the fixed GitHub Actions branch.")
    if os.getenv("GITHUB_RUN_ATTEMPT") != "1":
        raise FinishError("Reruns are disabled; no create request made.")
    key = os.getenv("AGNES_API_KEY", "")
    if not key:
        raise FinishError("AGNES_API_KEY unavailable; no create request made.")
    if RESULTS.exists():
        raise FinishError("Result file exists; refusing another run.")
    raw_base = (os.getenv("AGNES_BASE_URL", "") or "https://apihub.agnes-ai.com").strip().rstrip("/")
    if not raw_base:
        raw_base = "https://apihub.agnes-ai.com"
    base = raw_base[:-3] if raw_base.endswith("/v1") else raw_base
    if not base.startswith("https://"):
        raise FinishError("Invalid HTTPS provider base URL; no requests sent.")

    WORK.mkdir(parents=True, exist_ok=True)
    CLIPS.mkdir(parents=True, exist_ok=True)
    for i in range(1, 31):
        sid = f"S{i:02d}"
        if sid in MISSING:
            continue
        source = next(p for p in args.receipt_root.rglob(f"{sid}.mp4") if p.is_file())
        shutil.copy2(source, CLIPS / f"{sid}.mp4")

    doc = {"request_id": "episode42-chikugo-fill-five-missing-v1", "run_id": os.getenv("GITHUB_RUN_ID"),
           "status": "in_progress", "created_seconds_cap": 30, "create_retries": 0,
           "reused_clip_count": 25, "shots": {}}
    for sid in range(1, 31):
        name = f"S{sid:02d}"
        if name not in MISSING:
            doc["shots"][name] = {"status": "reused_existing_recovered_clip", "bytes": (CLIPS / f"{name}.mp4").stat().st_size}
    checkpoint(doc)

    last_create = 0.0
    for sid in MISSING:
        shot = by_id[sid]
        row = {"status": "creating", "seconds": 6, "prompt_sha256": shot["prompt_sha256"], "pre_create_at": now()}
        doc["shots"][sid] = row
        checkpoint(doc)
        if last_create:
            delay = 300 - (time.time() - last_create)
            if delay > 0:
                time.sleep(delay)
        last_create = time.time()
        try:
            code, body, text, _ = api.request("POST", base + "/v1/videos", key, api.payload_for(shot), timeout=120)
        except Exception as exc:
            row.update({"status": "unknown", "error": f"Create outcome ambiguous ({type(exc).__name__}); never retry."})
            checkpoint(doc)
            continue
        if not 200 <= code < 300 or body is None:
            row.update({"status": "unknown" if code >= 500 else "create_rejected", "http_status": code,
                        "error": text[:300] + "; never retry."})
            checkpoint(doc)
            continue
        video_id = api.nested_id(body, ("video_id", "videoId"))
        task_id = api.nested_id(body, ("id", "task_id", "taskId"))
        if not video_id:
            row.update({"status": "unknown", "task_id": task_id or None, "error": "No video ID; never retry."})
        else:
            row.update({"status": "submitted", "video_id": video_id, "task_id": task_id or None, "submitted_at": now()})
        checkpoint(doc)

    for sid in MISSING:
        row = doc["shots"][sid]
        if row.get("status") != "submitted":
            continue
        try:
            final, url = api.poll(key, row["video_id"], by_id[sid], base)
            if not url:
                row.update({"status": "provider_failed", "provider_status": str(final.get("status", "failed"))})
            else:
                digest, size = api.download(url, CLIPS / f"{sid}.mp4")
                row.update({"status": "completed", "bytes": size, "sha256": digest, "completed_at": now()})
        except Exception as exc:
            row.update({"status": "poll_or_download_error", "error": f"{type(exc).__name__}: {exc}; no create retry."})
        checkpoint(doc)

    missing = [f"S{i:02d}" for i in range(1, 31) if not (CLIPS / f"S{i:02d}.mp4").is_file()]
    doc["missing_shots"] = missing
    if not missing:
        try:
            api.WORK, api.CLIPS, api.SILENT = WORK, CLIPS, VISUAL
            api.assemble_visual(json.loads(PLAN.read_text(encoding="utf-8"))["shots"])
            result = subprocess.run([
                sys.executable, str(HERE / "render_chikugo.py"), "--visual-artifact", str(WORK),
                "--audio-dir", str(HERE / "audio"), "--subtitle", str(HERE / "voiceover-v1.srt"),
                "--manifest", str(HERE / "audio/voice-v1.json"), "--output", str(FINAL),
            ], check=False, capture_output=True, text=True)
            doc["render_exit_code"] = result.returncode
            doc["render_log"] = (result.stdout + "\n" + result.stderr)[-12000:]
            doc["status"] = "first_cut_ready" if result.returncode == 0 else "render_failed"
        except Exception as exc:
            doc["status"] = "visual_assembly_failed"
            doc["render_error"] = f"{type(exc).__name__}: {exc}"
    else:
        doc["status"] = "missing_shots_no_first_cut"
    doc["first_cut_file"] = FINAL.name if doc.get("status") == "first_cut_ready" else None
    doc["human_review"] = "pending"
    doc["publication_authorized"] = False
    checkpoint(doc)
    print(f"FIRST_CUT_STATUS {doc['status']} missing={','.join(missing)}", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (FinishError, OSError, ValueError, KeyError) as exc:
        print(f"SAFE_STOP: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(2)
