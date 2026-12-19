#!/usr/bin/env python3
"""Generate the approved Episode 42 visuals with Agnes Video 2.5 Flash.

Creation requests are deliberately never retried. A pre-create checkpoint is pushed
before every POST; if its outcome is ambiguous, the shot is quarantined as unknown
and a later run will refuse to resubmit it. Large MP4s stay in ignored work/ and are
uploaded as a GitHub Actions artifact; only small provenance JSON is committed.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BRANCH = "arena/315d3a6a-desktop-tutorial"
MODEL = "agnes-video-2.5-flash"
_BASE_URL = (os.getenv("AGNES_BASE_URL", "https://apihub.agnes-ai.com").strip() or "https://apihub.agnes-ai.com").rstrip("/")
BASE_URL = _BASE_URL[:-3] if _BASE_URL.endswith("/v1") else _BASE_URL
CREATE_GAP_SECONDS = 300.0
POLL_SECONDS = 15
TERMINAL_OK = {"completed", "complete", "succeeded", "success", "done", "finished"}
TERMINAL_BAD = {"failed", "failure", "error", "cancelled", "canceled", "expired", "rejected"}
PLAN = HERE / "shots.json"
APPROVAL = HERE / "approval.json"
RESULTS = HERE / "results.json"
WORK = ROOT / "work" / "episode-42-wu-yitian"
CLIPS = WORK / "clips"
FINAL = WORK / "episode42-wu-yitian_visual-cut_180s.mp4"


class StopRun(RuntimeError):
    pass


def load_plan() -> tuple[dict, list[dict]]:
    approval = json.loads(APPROVAL.read_text(encoding="utf-8"))
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    if approval.get("status") != "approved" or plan.get("approval_status") != "approved":
        raise StopRun("The storyboard approval gate is not approved.")
    if approval.get("model") != MODEL or plan.get("model") != MODEL:
        raise StopRun("The approved plan does not match Agnes Video 2.5 Flash.")
    shots = plan.get("shots")
    if not isinstance(shots, list) or len(shots) != 36:
        raise StopRun("Expected the approved 36-shot plan.")
    ids = [str(row.get("id", "")) for row in shots]
    if ids != [f"S{i:02d}" for i in range(1, 37)]:
        raise StopRun("Shot IDs/order do not match the approved plan.")
    if sum(int(row["seconds"]) for row in shots) != 180:
        raise StopRun("The approved plan must total exactly 180 generated seconds.")
    for row in shots:
        if (row.get("model") != MODEL or row.get("size") != "720P" or
                row.get("aspect_ratio") != "16:9" or row.get("mode") != "text" or
                row.get("n") != 1 or not row.get("prompt")):
            raise StopRun(f"{row.get('id')}: request differs from approved API parameters.")
        if hashlib.sha256(row["prompt"].encode("utf-8")).hexdigest() != row.get("prompt_sha256"):
            raise StopRun(f"{row.get('id')}: approved prompt hash mismatch.")
    return plan, shots


def read_results() -> dict:
    if not RESULTS.exists():
        return {"project_id": "episode-42-wu-yitian", "model": MODEL, "shots": {}}
    doc = json.loads(RESULTS.read_text(encoding="utf-8"))
    if doc.get("model") != MODEL:
        raise StopRun("results.json model mismatch; refusing to continue.")
    return doc


def persist(doc: dict, message: str) -> None:
    doc["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    doc["run_id"] = os.getenv("GITHUB_RUN_ID")
    RESULTS.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if os.getenv("GITHUB_ACTIONS") == "true":
        subprocess.run(["git", "add", "--", str(RESULTS.relative_to(ROOT))], cwd=ROOT, check=True)
        changed = subprocess.run(["git", "diff", "--cached", "--quiet", "--", str(RESULTS.relative_to(ROOT))], cwd=ROOT)
        if changed.returncode == 0:
            return
        subprocess.run(["git", "config", "user.name", "github-actions[bot]"], cwd=ROOT, check=True)
        subprocess.run(["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"], cwd=ROOT, check=True)
        subprocess.run(["git", "commit", "-m", f"episode42: {message}", "--", str(RESULTS.relative_to(ROOT))], cwd=ROOT, check=True)
        for attempt in range(3):
            pushed = subprocess.run(["git", "push", "origin", f"HEAD:refs/heads/{BRANCH}"], cwd=ROOT)
            if pushed.returncode == 0:
                return
            if attempt == 2:
                raise StopRun("Could not persist checkpoint to the fixed branch; no new API request will follow this failure.")
            subprocess.run(["git", "fetch", "origin", BRANCH], cwd=ROOT, check=True)
            subprocess.run(["git", "pull", "--rebase", "origin", BRANCH], cwd=ROOT, check=True)


def request(method: str, url: str, key: str, payload: dict | None = None, timeout: int = 120) -> tuple[int, dict | None, str, str | None]:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    headers = {"Authorization": f"Bearer {key}", "Accept": "application/json", "User-Agent": "episode42-agnes-action/1.0"}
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


def video_id_from(body: dict) -> str:
    for key in ("video_id", "videoId"):
        if body.get(key):
            return str(body[key])
    data = body.get("data")
    if isinstance(data, dict):
        for key in ("video_id", "videoId"):
            if data.get(key):
                return str(data[key])
    return ""


def task_id_from(body: dict) -> str:
    for key in ("id", "task_id", "taskId"):
        if body.get(key):
            return str(body[key])
    data = body.get("data")
    if isinstance(data, dict):
        for key in ("id", "task_id", "taskId"):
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


def poll(key: str, video_id: str, row: dict) -> tuple[dict, str]:
    if not video_id:
        raise StopRun("Task has no video_id; refusing to create a replacement.")
    url = BASE_URL + "/agnesapi?" + urllib.parse.urlencode({"video_id": video_id, "model_name": MODEL})
    deadline = time.monotonic() + 2 * 60 * 60
    failures = 0
    while time.monotonic() < deadline:
        try:
            code, body, text, retry_after = request("GET", url, key, timeout=60)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            failures += 1
            if failures >= 20:
                raise StopRun(f"Polling could not confirm existing video task: {type(exc).__name__}.") from exc
            time.sleep(min(30, POLL_SECONDS * failures))
            continue
        if code == 429 or code >= 500:
            failures += 1
            if failures >= 20:
                raise StopRun(f"Polling rate/server errors persist (HTTP {code}); existing task retained.")
            try:
                wait = max(POLL_SECONDS, min(180, float(retry_after or 0)))
            except (TypeError, ValueError):
                wait = POLL_SECONDS
            time.sleep(wait)
            continue
        if code < 200 or code >= 300 or body is None:
            raise StopRun(f"Polling returned HTTP {code}; existing task retained. {text[:250]}")
        failures = 0
        status = str(body.get("status", "")).lower()
        print(f"{row['id']}: status={status or 'unknown'} progress={body.get('progress', '?')}", flush=True)
        if status in TERMINAL_BAD:
            row.update({"status": "failed", "provider_status": status, "error": str(body.get("error") or "provider task failed")[:300]})
            return body, ""
        video_url = video_url_from(body)
        if status in TERMINAL_OK and video_url:
            return body, video_url
        time.sleep(POLL_SECONDS)
    raise StopRun("Timed out polling; task ID is recorded, so rerun will resume polling, not create a duplicate.")


def file_digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def download(url: str, target: Path) -> tuple[str, int]:
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_suffix(target.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "episode42-agnes-action/1.0"})
    with urllib.request.urlopen(req, timeout=300) as response, part.open("wb") as stream:
        shutil.copyfileobj(response, stream, 1024 * 256)
    size = part.stat().st_size
    if size < 1024:
        part.unlink(missing_ok=True)
        raise StopRun(f"Downloaded clip is unexpectedly small ({size} bytes).")
    part.replace(target)
    return file_digest(target), size


def get_ffprobe_duration(path: Path) -> float:
    result = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)], check=True, capture_output=True, text=True)
    return float(result.stdout.strip())


def assemble(shots: list[dict]) -> None:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise StopRun("ffmpeg/ffprobe unavailable; clips are generated but no assembly was attempted.")
    inputs = []
    filters = []
    for i, shot in enumerate(shots):
        p = CLIPS / f"{shot['id']}.mp4"
        if not p.is_file():
            raise StopRun(f"Missing completed clip {p}.")
        inputs += ["-i", str(p)]
        filters.append(f"[{i}:v]trim=duration=5,setpts=PTS-STARTPTS,fps=24,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p[v{i}]")
    joined = "".join(f"[v{i}]" for i in range(len(shots)))
    filters.append(f"{joined}concat=n={len(shots)}:v=1:a=0[outv]")
    FINAL.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
           "-filter_complex", ";".join(filters), "-map", "[outv]", "-an", "-t", "180",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-movflags", "+faststart", str(FINAL)]
    subprocess.run(cmd, check=True)
    duration = get_ffprobe_duration(FINAL)
    if abs(duration - 180) > 0.2:
        raise StopRun(f"Assembled visual cut duration {duration:.3f}s differs from target 180s.")
    print(f"ASSEMBLED_VISUAL_CUT {FINAL} duration={duration:.3f}s", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true", help="validate approved plan without network/API calls")
    parser.add_argument("--execute", action="store_true", help="create approved video tasks; intended for the GitHub Action")
    args = parser.parse_args()
    plan, shots = load_plan()
    print(f"VALID_APPROVED_PLAN model={MODEL} shots={len(shots)} total_seconds=180 resolution=720P", flush=True)
    if args.validate_only:
        return 0
    if not args.execute:
        parser.error("pass --validate-only or --execute")
    if os.getenv("GITHUB_ACTIONS") != "true":
        raise StopRun("Actual generation is permitted only in the repository GitHub Action.")
    ref = os.getenv("GITHUB_REF", "")
    if ref != f"refs/heads/{BRANCH}":
        raise StopRun(f"Wrong ref {ref!r}; generation is restricted to {BRANCH}.")
    key = os.getenv("AGNES_API_KEY", "").strip()
    if not key:
        raise StopRun("AGNES_API_KEY secret is missing; no task was created.")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise StopRun("ffmpeg/ffprobe missing; no Agnes tasks were created.")

    marker = json.loads((HERE / "GEN_REQUEST").read_text(encoding="utf-8"))
    if marker.get("approval") != "approved" or marker.get("model") != MODEL:
        raise StopRun("GEN_REQUEST does not authorize this approved model batch.")
    resume_for = str(marker.get("resume_after_rate_limit_for") or "")
    resume_token = str(marker.get("resume_token") or "")
    if resume_for:
        if resume_for != "S17" or not resume_token:
            raise StopRun("Continuation marker is malformed; no API request will be made.")

    CLIPS.mkdir(parents=True, exist_ok=True)
    doc = read_results()
    used_resume_tokens = set(doc.get("used_resume_tokens", []))
    if resume_for:
        rejected = doc.get("shots", {}).get(resume_for, {})
        if rejected.get("status") != "create_rejected" or int(rejected.get("http_status", 0)) != 429:
            raise StopRun("Only the recorded, definitive HTTP 429 for S17 may be resumed by this marker.")
        if resume_token in used_resume_tokens:
            raise StopRun("This continuation authorization was already consumed; no repeat request will be sent.")
    last_create_at = float(doc.get("last_create_epoch", 0) or 0)
    if not last_create_at:
        submitted_times = []
        for old_row in doc.get("shots", {}).values():
            value = old_row.get("submitted_at")
            if value:
                try:
                    submitted_times.append(datetime.fromisoformat(str(value).replace("Z", "+00:00")).timestamp())
                except ValueError:
                    continue
        last_create_at = max(submitted_times, default=0.0)

    for shot in shots:
        sid = shot["id"]
        row = doc.setdefault("shots", {}).setdefault(sid, {"id": sid, "prompt_sha256": shot["prompt_sha256"]})
        if row.get("prompt_sha256") != shot["prompt_sha256"]:
            raise StopRun(f"{sid}: stored prompt digest differs from approved prompt; no replacement will be generated.")
        target = CLIPS / f"{sid}.mp4"
        if row.get("status") == "completed" and target.is_file() and file_digest(target) == row.get("sha256"):
            print(f"{sid}: verified existing output; reusing.", flush=True)
            continue
        if row.get("status") in {"creating", "unknown"} and not row.get("video_id"):
            raise StopRun(f"{sid}: prior create outcome is unresolved; refusing a duplicate task.")
        if row.get("status") == "create_rejected" and not (
            sid == resume_for and int(row.get("http_status", 0)) == 429
        ):
            raise StopRun(f"{sid}: rejected request is not covered by this continuation authorization.")

        video_id = row.get("video_id")
        task_id = row.get("task_id")
        if not video_id:
            if row.get("status") == "create_rejected":
                row["prior_rejected_attempt"] = {"http_status": row.get("http_status"), "error": row.get("error")}
                row.pop("http_status", None)
                row.pop("error", None)
            remaining = CREATE_GAP_SECONDS - (time.time() - last_create_at)
            if remaining > 0:
                print(f"{sid}: respecting Agnes create limit; waiting {remaining:.0f}s before request.", flush=True)
                time.sleep(remaining)
            row.update({"status": "creating", "seconds": 5, "size": "720P", "mode": "text", "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
            if sid == resume_for:
                doc.setdefault("used_resume_tokens", []).append(resume_token)
            persist(doc, f"pre-create checkpoint {sid}")
            payload = {k: shot[k] for k in ("model", "prompt", "seconds", "size", "aspect_ratio", "mode", "n")}
            try:
                code, body, text, _ = request("POST", BASE_URL + "/v1/videos", key, payload, timeout=120)
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                row.update({"status": "unknown", "error": f"POST outcome ambiguous: {type(exc).__name__}; no retry."})
                persist(doc, f"ambiguous create {sid}")
                raise StopRun(f"{sid}: POST outcome ambiguous; stopping to prevent duplicate creation.") from exc
            last_create = time.monotonic()
            if not 200 <= code < 300 or body is None:
                row.update({"status": "create_rejected" if code < 500 else "unknown", "http_status": code, "error": text[:300]})
                persist(doc, f"create stopped {sid}")
                raise StopRun(f"{sid}: create returned HTTP {code}; no retry; stopping batch.")
            video_id = video_id_from(body)
            task_id = task_id_from(body)
            if not video_id:
                row.update({"status": "unknown", "task_id": task_id or None, "error": "Create response omitted video_id; no retry."})
                persist(doc, f"unresolved create {sid}")
                raise StopRun(f"{sid}: create response lacks video_id; refusing replacement task.")
            submitted_at = time.time()
            last_create_at = submitted_at
            doc["last_create_epoch"] = submitted_at
            row.update({"status": "submitted", "video_id": video_id, "task_id": task_id or None, "submitted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(submitted_at))})
            persist(doc, f"submitted {sid}")

        if row.get("status") == "completed" and not target.is_file() and row.get("video_url"):
            digest, size = download(row["video_url"], target)
            row.update({"sha256": digest, "bytes": size})
            persist(doc, f"restored download {sid}")
            continue

        final, video_url = poll(key, str(video_id), row)
        if not video_url:
            row.update({"status": "failed", "final_status": final.get("status")})
            persist(doc, f"failed {sid}")
            raise StopRun(f"{sid}: provider task failed; no automatic replacement.")
        digest, size = download(video_url, target)
        row.update({"status": "completed", "video_url": video_url, "sha256": digest, "bytes": size,
                    "final_status": final.get("status"), "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        persist(doc, f"completed {sid}")
        print(f"{sid}: downloaded {size} bytes sha256={digest}", flush=True)

    if any(doc.get("shots", {}).get(shot["id"], {}).get("status") != "completed" for shot in shots):
        raise StopRun("Not all 36 clips are completed; not assembling a partial video.")
    assemble(shots)
    doc["phase"] = "visual_cut_ready"
    doc["visual_cut"] = {"path": str(FINAL.relative_to(ROOT)), "duration_seconds": 180, "audio": "muted; narration not yet added", "human_visual_review": "pending"}
    persist(doc, "visual cut ready")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except StopRun as exc:
        print(f"SAFE_STOP: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(2)
