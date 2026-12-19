#!/usr/bin/env python3
"""One-shot, no-create-retry Agnes renderer for approved V3 23-shot subset."""
from __future__ import annotations

from datetime import datetime
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
V2 = HERE.parent / "redesign-v2"
BRANCH = "arena/315d3a6a-desktop-tutorial"
MODEL = "agnes-video-2.5-flash"
REPOSITORY = "32r4e2q-hub/desktop-tutorial"
ASSET_COMMIT = "4b2ff590599ee17a384598c1b1a4c254cd9ce717"
PLAN = HERE / "shots-v3.json"
APPROVAL = HERE / "approval-v3.json"
ASSET_MANIFEST = V2 / "assets" / "approval-manifest.json"
REQUEST = HERE / "GEN_REQUEST"
RESULTS = HERE / "results-v3.json"
WORK = ROOT / "work" / "episode-42-wu-yitian-v3"
CLIPS = WORK / "clips"
FINAL = WORK / "episode42-wu-yitian-redesign-v3_visual-clips.mp4"
CREATE_GAP_SECONDS = 300.0
POLL_SECONDS = 15
TERMINAL_OK = {"completed", "complete", "succeeded", "success", "done", "finished"}
TERMINAL_BAD = {"failed", "failure", "error", "cancelled", "canceled", "expired", "rejected"}


class StopRun(RuntimeError):
    pass


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def payload_for(shot: dict) -> dict:
    return {
        "model": shot["model"], "prompt": shot["prompt"], "seconds": shot["seconds"],
        "size": shot["size"], "aspect_ratio": shot["aspect_ratio"], "mode": shot["mode"],
        "n": shot["n"], "seed": shot["seed"], "images": shot["reference_image_urls"],
    }


def read_approved() -> tuple[dict, list[dict], dict]:
    approval = json.loads(APPROVAL.read_text(encoding="utf-8"))
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    manifest = json.loads(ASSET_MANIFEST.read_text(encoding="utf-8"))
    marker = json.loads(REQUEST.read_text(encoding="utf-8"))
    if (approval.get("execution_authorized") is not True
            or marker.get("approval") != "approved"
            or marker.get("execution_authorized") is not True
            or marker.get("quota_confirmed_by_user") is not True
            or marker.get("quota_confirmed_seconds", 0) < 138
            or marker.get("single_submission_only") is not True
            or marker.get("resume_existing_first") is not False):
        raise StopRun("V3 approval/quota/single-submission gates are incomplete; no Agnes request may be made.")
    request_id = str(marker.get("request_id") or "")
    if marker.get("model") != MODEL or plan.get("model") != MODEL or approval.get("provider") != "Agnes Video 2.5 Flash":
        raise StopRun("Model mismatch; no Agnes request may be made.")
    if (marker.get("request_version") != "redesign-v3" or not request_id
            or marker.get("auto_retry_create") is not False):
        raise StopRun("Request marker is malformed or permits retries.")
    expected_ids = ["S01", "S05", "S06", "S07", "S09", "S10", "S12", "S13", "S14", "S15", "S17", "S18", "S19", "S20", "S21", "S22", "S23", "S25", "S26", "S27", "S28", "S29", "S30"]
    if [s.get("id") for s in plan.get("shots", [])] != expected_ids or marker.get("shot_count") != 23:
        raise StopRun("V3 must contain the exact approved 23-shot subset.")
    if sum(int(s["seconds"]) for s in plan["shots"]) != 138 or marker.get("requested_seconds") != 138:
        raise StopRun("V3 request must be exactly 138 seconds.")
    if approval.get("model_seconds_requested") != 138 or approval.get("quota_confirmation_seconds") != 138:
        raise StopRun("V3 quota authorization does not match this request.")
    assets = {a["id"]: a for a in manifest.get("items", [])}
    if len(assets) != 10:
        raise StopRun("Expected the approved 10-image assets bundle.")
    for asset_id, item in assets.items():
        path = ROOT / item["file"]
        if not path.is_file() or file_digest(path) != item.get("sha256"):
            raise StopRun(f"{asset_id}: approved local image is missing or its hash changed.")
    shots = plan["shots"]
    for index, shot in enumerate(shots, 1):
        if shot.get("seconds") != "6":
            raise StopRun(f"{shot.get('id')}: duration mismatch; each V3 request must be six seconds.")
        if (shot.get("model") != MODEL or shot.get("size") != "720P"
                or shot.get("aspect_ratio") != "16:9" or shot.get("mode") != "reference"
                or shot.get("n") != 1 or not shot.get("prompt")):
            raise StopRun(f"{shot.get('id')}: API parameters are not approved V3 reference mode.")
        if sha256_bytes(shot["prompt"].encode("utf-8")) != shot.get("prompt_sha256"):
            raise StopRun(f"{shot['id']}: prompt SHA-256 mismatch.")
        if not 1 <= len(shot.get("reference_asset_ids", [])) <= 5:
            raise StopRun(f"{shot['id']}: reference count is outside Agnes limits.")
        expected_urls = []
        for asset_id in shot["reference_asset_ids"]:
            if asset_id not in assets:
                raise StopRun(f"{shot['id']}: unknown approved reference ID {asset_id}.")
            rel = Path(assets[asset_id]["file"]).as_posix()
            expected_urls.append(f"https://raw.githubusercontent.com/{REPOSITORY}/{ASSET_COMMIT}/{rel}")
        if shot.get("reference_image_urls") != expected_urls:
            raise StopRun(f"{shot['id']}: reference URL is not pinned to the approved asset commit.")
        payload = payload_for(shot)
        request_hash = sha256_bytes(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8"))
        if request_hash != shot.get("request_sha256"):
            raise StopRun(f"{shot['id']}: request SHA-256 mismatch.")
    return plan, shots, marker


def request(method: str, url: str, key: str, payload: dict | None = None, timeout: int = 120):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    headers = {"Authorization": f"Bearer {key}", "Accept": "application/json", "User-Agent": "episode42-redesign-v3/1.0"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            code, raw, retry_after = response.status, response.read(), response.headers.get("Retry-After")
    except urllib.error.HTTPError as exc:
        code, raw, retry_after = exc.code, exc.read(), exc.headers.get("Retry-After") if exc.headers else None
    text = raw.decode("utf-8", "replace")
    try:
        body = json.loads(text) if text.strip() else None
    except json.JSONDecodeError:
        body = None
    return code, body if isinstance(body, dict) else None, text.replace(key, "[REDACTED]"), retry_after


def id_from(body: dict, keys: tuple[str, ...]) -> str:
    for key in keys:
        if body.get(key):
            return str(body[key])
    data = body.get("data")
    if isinstance(data, dict):
        for key in keys:
            if data.get(key):
                return str(data[key])
    return ""


def video_url_from(body: dict) -> str:
    candidates = [body.get("url"), body.get("video_url")]
    for key in ("data", "output", "result"):
        nested = body.get(key)
        if isinstance(nested, dict):
            candidates.extend([nested.get("url"), nested.get("video_url")])
    return next((u for u in candidates if isinstance(u, str) and u.startswith("https://")), "")


def read_results() -> dict:
    if not RESULTS.exists():
        return {"project_id": "episode-42-wu-yitian-redesign-v3", "model": MODEL, "request_id": None, "shots": {}}
    doc = json.loads(RESULTS.read_text(encoding="utf-8"))
    if doc.get("model") != MODEL:
        raise StopRun("Existing V3 results model mismatch.")
    return doc


def persist(doc: dict, message: str) -> None:
    doc["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    doc["run_id"] = os.getenv("GITHUB_RUN_ID")
    RESULTS.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if os.getenv("GITHUB_ACTIONS") != "true":
        return
    rel = RESULTS.relative_to(ROOT).as_posix()
    subprocess.run(["git", "add", "--", rel], cwd=ROOT, check=True)
    changed = subprocess.run(["git", "diff", "--cached", "--quiet", "--", rel], cwd=ROOT)
    if changed.returncode == 0:
        return
    subprocess.run(["git", "config", "user.name", "github-actions[bot]"], cwd=ROOT, check=True)
    subprocess.run(["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-m", f"episode42 V3: {message}", "--", rel], cwd=ROOT, check=True)
    for attempt in range(3):
        pushed = subprocess.run(["git", "push", "origin", f"HEAD:refs/heads/{BRANCH}"], cwd=ROOT)
        if pushed.returncode == 0:
            return
        if attempt == 2:
            raise StopRun("Could not persist V3 checkpoint; stopping before any new video task.")
        subprocess.run(["git", "fetch", "origin", BRANCH], cwd=ROOT, check=True)
        subprocess.run(["git", "pull", "--rebase", "origin", BRANCH], cwd=ROOT, check=True)


def poll(key: str, video_id: str, shot: dict, base_url: str) -> tuple[dict, str]:
    if not video_id:
        raise StopRun(f"{shot['id']}: no video_id; refusing to submit a replacement.")
    url = base_url + "/agnesapi?" + urllib.parse.urlencode({"video_id": video_id, "model_name": MODEL})
    deadline = time.monotonic() + 2 * 60 * 60
    failures = 0
    while time.monotonic() < deadline:
        try:
            code, body, text, retry_after = request("GET", url, key, timeout=60)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            failures += 1
            if failures >= 20:
                raise StopRun(f"{shot['id']}: polling could not confirm the existing task; no new task created.") from exc
            time.sleep(min(30, POLL_SECONDS * failures))
            continue
        if code == 429 or code >= 500:
            failures += 1
            if failures >= 20:
                raise StopRun(f"{shot['id']}: persistent poll error HTTP {code}; existing task retained.")
            try:
                wait = max(POLL_SECONDS, min(180, float(retry_after or 0)))
            except (TypeError, ValueError):
                wait = POLL_SECONDS
            time.sleep(wait)
            continue
        if code == 404 and shot.get("task_id"):
            legacy_url = base_url + "/v1/videos/" + urllib.parse.quote(str(shot["task_id"]), safe="")
            try:
                code, body, text, retry_after = request("GET", legacy_url, key, timeout=60)
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                failures += 1
                if failures >= 20:
                    raise StopRun(f"{shot['id']}: both status endpoints failed; existing task retained.") from exc
                time.sleep(min(30, POLL_SECONDS * failures))
                continue
        if code < 200 or code >= 300 or body is None:
            raise StopRun(f"{shot['id']}: polling returned HTTP {code}; existing task retained. {text[:200]}")
        failures = 0
        status = str(body.get("status", "")).lower()
        print(f"{shot['id']}: status={status or 'unknown'} progress={body.get('progress', '?')}", flush=True)
        if status in TERMINAL_BAD:
            return body, ""
        url = video_url_from(body)
        if status in TERMINAL_OK and url:
            return body, url
        time.sleep(POLL_SECONDS)
    raise StopRun(f"{shot['id']}: poll timeout; task remains recorded, no replacement request will be made.")


def download(url: str, target: Path) -> tuple[str, int]:
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_suffix(target.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "episode42-redesign-v3/1.0"})
    with urllib.request.urlopen(req, timeout=300) as response, part.open("wb") as stream:
        shutil.copyfileobj(response, stream, 1024 * 256)
    size = part.stat().st_size
    if size < 1024:
        part.unlink(missing_ok=True)
        raise StopRun(f"Downloaded clip unexpectedly small ({size} bytes); no replacement generation.")
    part.replace(target)
    return file_digest(target), size


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true", help="validate the approved packet without API calls")
    parser.add_argument("--execute", action="store_true", help="execute the one-shot approved batch in GitHub Actions")
    args = parser.parse_args()
    plan, shots, marker = read_approved()
    print(f"VALID_V3_PLAN model={MODEL} shots={len(shots)} total_seconds=138 refs=approved", flush=True)
    if args.validate_only:
        return 0
    if not args.execute:
        parser.error("pass --validate-only or --execute")
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("GITHUB_REF") != f"refs/heads/{BRANCH}":
        raise StopRun("Actual Agnes generation is restricted to the fixed-branch GitHub Action.")
    if (HERE / "CANCEL_REQUEST").is_file():
        raise StopRun("V3 CANCEL_REQUEST found; stopping before any API call.")
    key = os.getenv("AGNES_API_KEY", "").strip()
    if not key:
        raise StopRun("AGNES_API_KEY secret missing; no API request created.")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise StopRun("ffmpeg/ffprobe missing; no API request created.")
    raw_base = os.getenv("AGNES_BASE_URL", "https://apihub.agnes-ai.com").strip() or "https://apihub.agnes-ai.com"
    base_url = raw_base.rstrip("/")
    if base_url.endswith("/v1"):
        base_url = base_url[:-3]
    run_id = os.getenv("GITHUB_RUN_ID", "")
    run_attempt = os.getenv("GITHUB_RUN_ATTEMPT", "1")
    if not run_id.isdigit() or not run_attempt.isdigit():
        raise StopRun("GitHub run ID/attempt missing; no API request created.")

    CLIPS.mkdir(parents=True, exist_ok=True)
    doc = read_results()
    request_id = marker["request_id"]
    if doc.get("request_id") not in (None, request_id):
        raise StopRun("A different V3 request ID is already recorded; refusing any new tasks.")
    if doc.get("submission_run_id"):
        same_run = str(doc["submission_run_id"]) == run_id and str(doc.get("submission_run_attempt", "1")) == run_attempt
        if not same_run:
            if marker.get("resume_existing_first") is not True:
                raise StopRun("This V3 approval forbids reruns/resumption; no tasks will be created.")
            continuation_ids = list(doc.get("continuation_run_ids", []))
            if doc.get("continuation_run_id") and doc["continuation_run_id"] not in continuation_ids:
                continuation_ids.append(str(doc["continuation_run_id"]))
            try:
                requested_sequence = int(marker.get("continuation_sequence", 0))
            except (TypeError, ValueError):
                requested_sequence = 0
            if requested_sequence != len(continuation_ids) + 1 or requested_sequence > 1:
                raise StopRun("V3 is a single submission only; continuation is not authorized.")
            unresolved = [sid for sid, row in doc.get("shots", {}).items()
                          if row.get("status") in {"creating", "unknown", "create_rejected", "failed", "download_failed"}
                          and not row.get("video_id")]
            if unresolved:
                raise StopRun(f"Unresolved prior create outcomes for {', '.join(sorted(unresolved))}; no new task may be created.")
            if marker.get("poll_existing_only") is True:
                missing_ids = [s["id"] for s in shots if not doc.get("shots", {}).get(s["id"], {}).get("video_id")]
                if missing_ids:
                    raise StopRun(f"Poll-only continuation requires all task IDs first; missing {', '.join(missing_ids)}.")
            doc["continuation_run_ids"] = continuation_ids + [run_id]
            doc["continuation_run_id"] = run_id
            doc["continuation_run_attempt"] = run_attempt
            doc["continuation_started_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            persist(doc, "lock single safe continuation; poll known IDs before any pending creates")
    else:
        doc["request_id"] = request_id
        doc["submission_run_id"] = run_id
        doc["submission_run_attempt"] = run_attempt
        doc["submission_started_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        persist(doc, "lock one-shot batch")

    # Phase 1: create every missing clip exactly once; never wait on a task before submitting the next.
    # This keeps one approved 30-shot batch together and lets rendering happen in parallel.
    last_create = 0.0
    for prior in doc.get("shots", {}).values():
        stamp = prior.get("submitted_at")
        if stamp:
            try:
                last_create = max(last_create, datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp())
            except (TypeError, ValueError):
                raise StopRun("A prior create timestamp is malformed; refusing to violate provider spacing.")
    for shot in shots:
        sid = shot["id"]
        row = doc.setdefault("shots", {}).setdefault(sid, {"id": sid, "request_sha256": shot["request_sha256"]})
        if row.get("request_sha256") != shot["request_sha256"]:
            raise StopRun(f"{sid}: stored request hash differs; no new request sent.")
        target = CLIPS / f"{sid}.mp4"
        if row.get("status") == "completed" and target.is_file() and file_digest(target) == row.get("sha256"):
            print(f"{sid}: verified completed clip; reusing within this same batch.", flush=True)
            continue
        video_id = row.get("video_id")
        if video_id:
            continue
        if marker.get("poll_existing_only") is True:
            raise StopRun(f"{sid}: poll-only continuation has no recorded task ID; refusing all Agnes creates.")
        if row.get("status") in {"creating", "unknown", "create_rejected", "failed", "download_failed", "completed", "submitted"}:
            raise StopRun(f"{sid}: prior create outcome is unresolved/rejected; no retry.")
        wait = CREATE_GAP_SECONDS - (time.time() - last_create) if last_create else 0
        if wait > 0:
            print(f"{sid}: respecting Agnes create spacing; waiting {wait:.0f}s.", flush=True)
            time.sleep(wait)
        row.update({"status": "creating", "seconds": 6, "request_sha256": shot["request_sha256"],
                    "pre_create_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        persist(doc, f"pre-create checkpoint {sid}")
        payload = payload_for(shot)
        try:
            code, body, text, _ = request("POST", base_url + "/v1/videos", key, payload, timeout=120)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            row.update({"status": "unknown", "error": f"POST outcome ambiguous: {type(exc).__name__}; no retry."})
            persist(doc, f"ambiguous create {sid}")
            raise StopRun(f"{sid}: POST outcome ambiguous; stopping to prevent duplicate creation.") from exc
        last_create = time.time()
        if not 200 <= code < 300 or body is None:
            row.update({"status": "create_rejected" if code < 500 else "unknown", "http_status": code, "error": text[:300]})
            persist(doc, f"create stopped {sid}")
            raise StopRun(f"{sid}: Agnes returned HTTP {code}; no retries; batch stopped.")
        video_id = id_from(body, ("video_id", "videoId"))
        task_id = id_from(body, ("id", "task_id", "taskId"))
        if not video_id:
            row.update({"status": "unknown", "task_id": task_id or None, "error": "Create response omitted video_id; no retry."})
            persist(doc, f"unresolved create {sid}")
            raise StopRun(f"{sid}: create response omitted video_id; no replacement request.")
        row.update({"status": "submitted", "video_id": video_id, "task_id": task_id or None,
                    "submitted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        persist(doc, f"submitted {sid}")
        print(f"{sid}: submitted once; video_id recorded.", flush=True)

    # Phase 2: poll only recorded IDs and download; this phase has no POST path.
    for shot in shots:
        sid = shot["id"]
        row = doc.get("shots", {}).get(sid, {})
        target = CLIPS / f"{sid}.mp4"
        if row.get("status") == "completed" and target.is_file() and file_digest(target) == row.get("sha256"):
            print(f"{sid}: verified completed clip; reusing within this same batch.", flush=True)
            continue
        video_id = row.get("video_id")
        if not video_id:
            raise StopRun(f"{sid}: no recorded task ID after create phase; refusing to submit during polling.")
        try:
            final, video_url = poll(key, str(video_id), shot, base_url)
        except StopRun as exc:
            row["last_poll_error"] = str(exc)[:500]
            row["last_poll_failed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            persist(doc, f"poll stopped {sid}; existing task ID retained")
            raise
        if not video_url:
            row.update({"status": "failed", "provider_status": str(final.get("status", "failed"))})
            persist(doc, f"failed {sid}")
            raise StopRun(f"{sid}: provider task failed; no automatic replacement.")
        try:
            digest, size = download(video_url, target)
        except (urllib.error.URLError, TimeoutError, OSError, StopRun) as exc:
            row.update({"status": "download_failed", "video_url": video_url, "error": f"Download failed; no regeneration: {type(exc).__name__}"})
            persist(doc, f"download failed {sid}")
            raise StopRun(f"{sid}: result download failed; no generation retry.") from exc
        row.update({"status": "completed", "video_url": video_url, "sha256": digest, "bytes": size,
                    "provider_status": str(final.get("status", "completed")),
                    "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        persist(doc, f"completed {sid}")
        print(f"{sid}: saved {size} bytes; create calls are never retried.", flush=True)

    if any(doc.get("shots", {}).get(s["id"], {}).get("status") != "completed" for s in shots):
        raise StopRun("Not all 23 V3 clips completed; no partial batch will be presented as complete.")
    doc["phase"] = "v3_23_clips_ready"
    doc["completion"] = {"shots": 23, "generated_seconds": 138, "automatic_create_retries": False,
                         "voiceover": "not synthesized", "human_visual_review": "pending"}
    persist(doc, "all 23 V3 clips ready")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except StopRun as exc:
        print(f"SAFE_STOP: {exc}", file=__import__('sys').stderr, flush=True)
        raise SystemExit(2)
