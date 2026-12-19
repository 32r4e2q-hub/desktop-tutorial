#!/usr/bin/env python3
"""Recover only already-created Chikugo tasks; render a first cut only if all 30 clips exist."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import generate_chikugo as api

HERE = Path(__file__).resolve().parent
PLAN = HERE / "shots-v1.json"
PRIMARY_RESULTS = HERE / "results-v1.json"
AUDIO = HERE / "audio"
SRT = HERE / "voiceover-v1.srt"
MANIFEST = AUDIO / "voice-v1.json"
VISUAL_NAME = "episode42-chikugo-visual-180s.mp4"


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt-root", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    key = os.getenv("AGNES_API_KEY", "")
    if not key:
        raise RuntimeError("AGNES_API_KEY unavailable; no task polling attempted.")
    base = (os.getenv("AGNES_BASE_URL", "") or "https://apihub.agnes-ai.com").strip().rstrip("/")
    if not base:
        base = "https://apihub.agnes-ai.com"
    if base.endswith("/v1"):
        base = base[:-3]

    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    shots = plan["shots"]
    by_id = {s["id"]: s for s in shots}
    receipt_files = (
        list(args.receipt_root.rglob("results-v1.json"))
        + list(args.receipt_root.rglob("results-continuation-v1.json"))
        + list(args.receipt_root.rglob("results-continuation-v2.json"))
        + list(args.receipt_root.rglob("results-missing-v1.json"))
    )
    receipts = [read_json(path) for path in receipt_files]
    receipts = [doc for doc in receipts if isinstance(doc, dict)]
    primary = read_json(PRIMARY_RESULTS) or {}
    row_candidates: dict[str, list[dict]] = {f"S{i:02d}": [] for i in range(1, 31)}
    for doc in [primary, *receipts]:
        for sid, row in doc.get("shots", {}).items():
            if sid in row_candidates and isinstance(row, dict):
                row_candidates[sid].append(row)
    merged = {}
    for sid, rows in row_candidates.items():
        merged[sid] = next((r for r in reversed(rows) if r.get("video_id") or r.get("task_id")), rows[-1] if rows else {"id": sid, "status": "no_receipt"})

    args.output_root.mkdir(parents=True, exist_ok=True)
    clip_dir = args.output_root / "clips"
    clip_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "project_id": plan["project_id"],
        "mode": "read-only recovery; no video creation requests are sent",
        "source_runs": ["50314526860", "50321353014", "50427786834", "50493697059", "50503094468"],
        "receipt_files_found": [str(p) for p in receipt_files],
        "generation_runs": [
            {"request_id": doc.get("request_id"), "run_id": doc.get("run_id"),
             "status": doc.get("status"), "missing_shots": doc.get("missing_shots"),
             "render_exit_code": doc.get("render_exit_code"), "first_cut_file": doc.get("first_cut_file")}
            for doc in receipts if doc.get("request_id")
        ],
        "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "shots": {},
    }

    # Reuse any MP4 that is already in the downloaded artifacts.
    for sid in by_id:
        found = [p for p in args.receipt_root.rglob(f"{sid}.mp4") if p.is_file()]
        if found:
            target = clip_dir / f"{sid}.mp4"
            shutil.copy2(found[0], target)
            report["shots"][sid] = {"status": "recovered_from_artifact", "bytes": target.stat().st_size}

    for sid, row in merged.items():
        if sid in report["shots"]:
            continue
        video_id = str(row.get("video_id") or row.get("task_id") or "")
        if not video_id:
            report["shots"][sid] = {"status": row.get("status", "no_receipt"),
                                    "note": "No recorded task ID; no creation or retry attempted."}
            continue
        try:
            final, url = api.poll(key, video_id, by_id[sid], base)
            if not url:
                report["shots"][sid] = {"status": "provider_failed", "provider_status": str(final.get("status", "failed"))}
                continue
            target = clip_dir / f"{sid}.mp4"
            digest, size = api.download(url, target)
            report["shots"][sid] = {"status": "recovered", "video_id": video_id,
                                    "bytes": size, "sha256": digest,
                                    "provider_status": str(final.get("status", "completed"))}
        except Exception as exc:
            report["shots"][sid] = {"status": "recovery_error", "video_id": video_id,
                                    "error": f"{type(exc).__name__}: {exc}; no create request was made"}

    present = sorted(p.stem for p in clip_dir.glob("S[0-9][0-9].mp4"))
    missing = [f"S{i:02d}" for i in range(1, 31) if f"S{i:02d}" not in present]
    report["recovered_clip_count"] = len(present)
    report["missing_shots"] = missing
    report["finished_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if not missing:
        api.WORK = args.output_root
        api.CLIPS = clip_dir
        api.SILENT = args.output_root / VISUAL_NAME
        api.assemble_visual(shots)
        render_script = HERE / "render_chikugo.py"
        final_path = args.output_root / "episode42-chikugo-replacement-v1-180s.mp4"
        result = subprocess.run([
            sys.executable, str(render_script),
            "--visual-artifact", str(args.output_root),
            "--audio-dir", str(AUDIO),
            "--subtitle", str(SRT),
            "--manifest", str(MANIFEST),
            "--output", str(final_path),
        ], check=False, capture_output=True, text=True)
        report["render_exit_code"] = result.returncode
        report["render_log"] = (result.stdout + "\n" + result.stderr)[-12000:]
        report["status"] = "first_cut_rendered" if result.returncode == 0 else "visual_complete_render_failed"
        report["final_file"] = final_path.name if result.returncode == 0 else None
    else:
        report["status"] = "missing_visuals_no_first_cut"
        report["note"] = "First cut not assembled because one or more source shots are missing. This workflow sent no create requests."
    (args.output_root / "recovery-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"RECOVERY_{report['status'].upper()} clips={len(present)}/30 missing={len(missing)}", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"SAFE_STOP: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(2)
