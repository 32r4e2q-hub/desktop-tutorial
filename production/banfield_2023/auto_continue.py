#!/usr/bin/env python3
"""Move a completed render/QC pipeline forward, with bounded source-shot repairs.

Only objective per-shot technical failures reported in render-failure.log are auto-retried.
Subjective defects (AI-looking faces, factual mismatch, awkward acting) still require human review.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_RETRIES_PER_SHOT = 3
REPAIRABLE = re.compile(
    r"\b(S\d{2}): (?:near-total whiteout|near-total black|missing completed source|source receipt checksum/size mismatch|no video stream)"
)


def read_json(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def marker_mode(path: Path) -> str:
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("mode", "")
    except (OSError, json.JSONDecodeError):
        return ""


def main() -> int:
    results_path = HERE / "results.json"
    if not results_path.is_file():
        print("No results.json; nothing to continue.")
        return 0
    results = read_json(results_path, {})
    state_path = HERE / "qa" / "auto-retry-state.json"
    state = read_json(state_path, {"attempts": {}, "pending": {}, "blocked": []})
    seed_path = HERE / "qa" / "auto-retry-seeds.json"
    seeds = read_json(seed_path, {})
    story = read_json(HERE / "story.json", {})
    result_shots = results.get("shots", {})
    phase = results.get("phase")
    failure_log = HERE / "qa" / "render-failure.log"
    delivery = results.get("delivery", {})

    # A successful final render supersedes any previous diagnostic log. Queue both
    # post-render audits first, so an identical old failure hash cannot short-circuit them.
    if phase == "first_cut_ready" and delivery.get("film"):
        if failure_log.is_file():
            retry_dir = HERE / "qa" / "retry-history"
            retry_dir.mkdir(parents=True, exist_ok=True)
            archived = retry_dir / f"resolved-render-failure-{sha(failure_log)[:10]}.log"
            if not archived.exists():
                os.replace(failure_log, archived)
            else:
                failure_log.unlink()
        (HERE / "VISUAL_QC_REQUEST").write_text('{"requested_by":"auto-continue"}\\n', encoding="utf-8")
        (HERE / "VERBATIM_REQUEST").write_text('{"requested_by":"auto-continue"}\\n', encoding="utf-8")
        print("Film rendered; queued visual QC and verbatim audio check.")
        return 0

    # A render failure is processed once by content hash. Only objectively identified
    # source failures get new seeds; global render/audio/master failures are not clip defects.
    if failure_log.is_file():
        failure_hash = sha(failure_log)
        if failure_hash == state.get("last_failure_hash") and not state.get("pending"):
            print("This render failure was already assessed; waiting for human diagnosis rather than looping.")
            return 0
        if failure_hash != state.get("last_failure_hash"):
            message = failure_log.read_text(encoding="utf-8", errors="replace")
            failed_ids = sorted(set(REPAIRABLE.findall(message)))
            state["last_failure_hash"] = failure_hash
            attempts = state.setdefault("attempts", {})
            pending = state.setdefault("pending", {})
            seed_records = {shot["id"]: shot for shot in story.get("shots", [])}
            eligible = [sid for sid in failed_ids
                        if int(attempts.get(sid, 0)) < MAX_RETRIES_PER_SHOT
                        and sid in seed_records and sid in result_shots]
            if not eligible:
                if failed_ids:
                    state.setdefault("blocked", []).append({
                        "failure_hash": failure_hash,
                        "shots": failed_ids,
                        "reason": f"Automatic retry cap ({MAX_RETRIES_PER_SHOT}) reached or source metadata unavailable.",
                    })
                else:
                    state.setdefault("blocked", []).append({
                        "failure_hash": failure_hash,
                        "shots": [],
                        "reason": "No objective per-shot source defect was identified; requires manual diagnosis.",
                    })
                write_json(state_path, state)
                print("Render failed, but no safe automatic per-clip repair was identified. Manual diagnosis required.")
                return 0

            old_hashes = {}
            for sid in eligible:
                shot = seed_records[sid]
                count = int(attempts.get(sid, 0)) + 1
                attempts[sid] = count
                old_hashes[sid] = result_shots[sid].get("request_hash")
                # A new seed invalidates only this shot's cached result while preserving all others.
                seeds[sid] = int(shot.get("seed", 20260101)) + 100_003 * count
                pending[sid] = {"old_request_hash": old_hashes[sid], "attempt": count}

            write_json(seed_path, seeds)
            subprocess.run([sys.executable, str(HERE / "build_story.py")], cwd=HERE.parents[1], check=True)
            state["pending"] = {sid: pending[sid] for sid in eligible}
            write_json(state_path, state)
            retry_dir = HERE / "qa" / "retry-history"
            retry_dir.mkdir(parents=True, exist_ok=True)
            archived = retry_dir / f"render-failure-attempt-{max(attempts[sid] for sid in eligible)}-{failure_hash[:10]}.log"
            os.replace(failure_log, archived)
            request = {"mode": "clips", "only": ",".join(eligible), "workers": 2}
            (HERE / "GEN_REQUEST").write_text(json.dumps(request, separators=(",", ":")) + "\n", encoding="utf-8")
            print(f"Queued automatic regeneration for {','.join(eligible)}; attempt(s): " +
                  ", ".join(f"{sid}={attempts[sid]}/{MAX_RETRIES_PER_SHOT}" for sid in eligible))
            return 0

    # Wait for every regenerated clip to finish under its new request hash before rendering again.
    pending = state.setdefault("pending", {})
    if pending:
        if phase not in {"sources_ready_pending_render", "selected_sources_ready"}:
            print(f"Waiting for targeted regeneration to finish (phase={phase}).")
            return 0
        if not all(result_shots.get(f"S{i:02d}", {}).get("status") == "completed" for i in range(1, 31)):
            print("Waiting for the full set of source shots to remain complete after repair.")
            return 0
        unfinished = []
        for sid, record in pending.items():
            row = result_shots.get(sid, {})
            if row.get("status") != "completed" or row.get("request_hash") == record.get("old_request_hash"):
                unfinished.append(sid)
        if unfinished:
            print("Waiting for repaired source clips: " + ",".join(unfinished))
            return 0
        state["pending"] = {}
        # A later render can reproduce the same QC log byte-for-byte; allow it a fresh retry cycle.
        state["last_failure_hash"] = None
        write_json(state_path, state)
        (HERE / "GEN_REQUEST").write_text('{"mode":"render"}\n', encoding="utf-8")
        print("Repaired sources passed generation; queued a fresh render and complete technical QC.")
        return 0

    # Initial first render after all 30 clips, or automated post-delivery checks.
    complete = all(result_shots.get(f"S{i:02d}", {}).get("status") == "completed" for i in range(1, 31))
    delivery = results.get("delivery", {})
    if phase == "sources_ready_pending_render" and complete and not delivery.get("film"):
        if marker_mode(HERE / "GEN_REQUEST") != "render":
            (HERE / "GEN_REQUEST").write_text('{"mode":"render"}\n', encoding="utf-8")
            print("All 30 source clips are complete; queued render stage.")
        else:
            print("Render already queued.")
        return 0
    print(f"No stage transition for phase={phase!r}, all_clips={complete}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
