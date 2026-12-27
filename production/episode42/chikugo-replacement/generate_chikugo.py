#!/usr/bin/env python3
"""One-shot, no-create-retry renderer for the approved Chikugo replacement case."""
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

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
BRANCH = "arena/315d3a6a-desktop-tutorial"
MODEL = "agnes-video-2.5-flash"
PLAN = HERE / "shots-v1.json"
APPROVAL = HERE / "approval-v1.json"
REQUEST = HERE / "GEN_REQUEST"
RESULTS = HERE / "results-v1.json"
WORK = ROOT / "work" / "episode42-chikugo-replacement"
CLIPS = WORK / "clips"
SILENT = WORK / "episode42-chikugo-visual-180s.mp4"
LABEL = "AI情景重现·非真实影像"
CREATE_GAP_SECONDS = 300
POLL_SECONDS = 15
TERMINAL_OK = {"completed", "complete", "succeeded", "success", "done", "finished"}
TERMINAL_BAD = {"failed", "failure", "error", "cancelled", "canceled", "expired", "rejected"}


class StopRun(RuntimeError):
    pass


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def payload_for(shot: dict) -> dict:
    return {
        "model": MODEL,
        "prompt": shot["prompt"],
        "seconds": "6",
        "size": "720P",
        "aspect_ratio": "16:9",
        "mode": "text",
        "n": 1,
    }


def read_approved() -> tuple[list[dict], dict]:
    approval_bytes = APPROVAL.read_bytes()
    plan_bytes = PLAN.read_bytes()
    approval = json.loads(approval_bytes)
    plan = json.loads(plan_bytes)
    marker = json.loads(REQUEST.read_text(encoding="utf-8"))
    if (approval.get("project_id") != "episode42-chikugo-recycling-shop-replacement"
            or approval.get("status") != "approved_by_user_for_single_generation_submission"
            or approval.get("execution_authorized") is not True
            or approval.get("single_submission_only") is not True
            or approval.get("auto_retry_create") is not False
            or approval.get("new_video_generation_seconds_requested") != 180
            or approval.get("voice_id_proposed") != "voice-11"):
        raise StopRun("New-case approval is incomplete or mismatched; no video task may be created.")
    if (marker.get("approval") != "approved"
            or marker.get("execution_authorized") is not True
            or marker.get("quota_confirmed_by_user") is not True
            or marker.get("quota_confirmed_seconds") != 180
            or marker.get("single_submission_only") is not True
            or marker.get("auto_retry_create") is not False
            or marker.get("request_version") != "chikugo-replacement-v1"):
        raise StopRun("GEN_REQUEST is not an exact, approved one-shot 180-second request.")
    if marker.get("plan_sha256") != sha256_text(plan_bytes.decode("utf-8")):
        raise StopRun("Approved shot plan changed after authorization; no generation request will be made.")
    if marker.get("approval_sha256") != sha256_text(approval_bytes.decode("utf-8")):
        raise StopRun("Approval record changed after request seal; no generation request will be made.")
    if plan.get("project_id") != approval.get("project_id") or plan.get("approval_status") != "approved_by_user":
        raise StopRun("Shot plan is not the approved plan for this case.")
    shots = plan.get("shots")
    expected = [f"S{i:02d}" for i in range(1, 31)]
    if not isinstance(shots, list) or [shot.get("id") for shot in shots] != expected:
        raise StopRun("Expected exactly the approved 30 shots in S01–S30 order.")
    if sum(shot.get("seconds", 0) for shot in shots) != 180 or marker.get("requested_seconds") != 180:
        raise StopRun("Shot durations do not total exactly 180 seconds.")
    for shot in shots:
        if (shot.get("seconds") != 6 or shot.get("model", MODEL) != MODEL
                or shot.get("size", "720P") != "720P"
                or shot.get("aspect_ratio", "16:9") != "16:9"
                or shot.get("mode", "text") != "text"
                or shot.get("n", 1) != 1 or not shot.get("prompt")):
            raise StopRun(f"{shot.get('id')}: invalid generation parameters.")
        prompt = shot["prompt"]
        if sha256_text(prompt) != shot.get("prompt_sha256"):
            raise StopRun(f"{shot['id']}: prompt hash mismatch.")
        payload_hash = hashlib.sha256(json.dumps(payload_for(shot), ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        if payload_hash != shot.get("request_sha256"):
            raise StopRun(f"{shot['id']}: request hash mismatch.")
        if "no readable text" not in prompt.lower() or "no violence" not in prompt.lower():
            raise StopRun(f"{shot['id']}: prompt is missing the approved safety constraints.")
        if shot.get("reference_image_urls") not in (None, []):
            raise StopRun(f"{shot['id']}: this replacement project may not reuse prior-case references.")
    return shots, marker


def request(method: str, url: str, key: str, payload: dict | None = None, timeout: int = 120):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    headers = {"Authorization": f"Bearer {key}", "Accept": "application/json", "User-Agent": "episode42-chikugo-replacement/1.0"}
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


def nested_id(body: dict, keys: tuple[str, ...]) -> str:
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
            candidates += [nested.get("url"), nested.get("video_url")]
    return next((url for url in candidates if isinstance(url, str) and url.startswith("https://")), "")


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
    subprocess.run(["git", "commit", "-m", f"episode42 Chikugo: {message}", "--", rel], cwd=ROOT, check=True)
    pushed = subprocess.run(["git", "push", "origin", f"HEAD:refs/heads/{BRANCH}"], cwd=ROOT)
    if pushed.returncode != 0:
        raise StopRun("Could not persist the generation checkpoint; stopping before any further create request.")


def poll(key: str, video_id: str, shot: dict, base_url: str) -> tuple[dict, str]:
    if not video_id:
        raise StopRun(f"{shot['id']}: no recorded video_id; refusing replacement task.")
    url = base_url + "/agnesapi?" + urllib.parse.urlencode({"video_id": video_id, "model_name": MODEL})
    deadline = time.monotonic() + 2 * 60 * 60
    failures = 0
    while time.monotonic() < deadline:
        try:
            code, body, text, retry_after = request("GET", url, key, timeout=60)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            failures += 1
            if failures >= 20:
                raise StopRun(f"{shot['id']}: polling could not confirm existing task; no create retry.") from exc
            time.sleep(min(30, POLL_SECONDS * failures))
            continue
        if code == 429 or code >= 500:
            failures += 1
            if failures >= 20:
                raise StopRun(f"{shot['id']}: persistent poll error HTTP {code}; task remains recorded.")
            try:
                delay = max(POLL_SECONDS, min(180, float(retry_after or 0)))
            except (TypeError, ValueError):
                delay = POLL_SECONDS
            time.sleep(delay)
            continue
        if code < 200 or code >= 300 or body is None:
            raise StopRun(f"{shot['id']}: poll returned HTTP {code}; task remains recorded. {text[:200]}")
        failures = 0
        status = str(body.get("status", "")).lower()
        print(f"{shot['id']}: status={status or 'unknown'} progress={body.get('progress', '?')}", flush=True)
        if status in TERMINAL_BAD:
            return body, ""
        url = video_url_from(body)
        if status in TERMINAL_OK and url:
            return body, url
        time.sleep(POLL_SECONDS)
    raise StopRun(f"{shot['id']}: status poll timed out; no replacement task will be created.")


def download(url: str, target: Path) -> tuple[str, int]:
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_suffix(target.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "episode42-chikugo-replacement/1.0"})
    with urllib.request.urlopen(req, timeout=300) as response, part.open("wb") as stream:
        shutil.copyfileobj(response, stream, 1024 * 256)
    size = part.stat().st_size
    if size < 1024:
        part.unlink(missing_ok=True)
        raise StopRun(f"{target.name}: clip download is unexpectedly small; no regeneration.")
    part.replace(target)
    return digest(target), size


def assemble_visual(shots: list[dict]) -> None:
    font = ROOT / "production/mystery-cover-template/NotoSerifCJKsc-Common.otf"
    if not font.is_file() or not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise StopRun("Renderer/font unavailable; completed source clips remain intact.")
    filters, inputs = [], []
    for index, shot in enumerate(shots):
        clip = CLIPS / f"{shot['id']}.mp4"
        if not clip.is_file():
            raise StopRun(f"Missing clip {clip.name}; no partial sequence will be assembled.")
        label_file = WORK / f"label-{shot['id']}.txt"
        label_file.write_text(shot.get("visual_label", LABEL), encoding="utf-8")
        inputs += ["-i", str(clip)]
        filters.append(
            f"[{index}:v:0]trim=duration=6,setpts=PTS-STARTPTS,fps=24,"
            "scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p,"
            f"drawbox=x=16:y=14:w=520:h=44:color=black@0.56:t=fill,"
            f"drawtext=fontfile='{font}':textfile='{label_file}':fontcolor=white:fontsize=26:x=28:y=20:shadowcolor=black@0.75:shadowx=1:shadowy=1[v{index}]"
        )
    joined = "".join(f"[v{i}]" for i in range(len(shots)))
    filters.append(f"{joined}concat=n=30:v=1:a=0[outv]")
    SILENT.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-filter_complex_threads", "1", *inputs,
               "-filter_complex", ";".join(filters), "-map", "[outv]", "-an", "-t", "180",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(SILENT)]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise StopRun(f"Silent assembly failed: {(result.stderr or '')[-3000:]}")
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(SILENT)], check=True, capture_output=True, text=True)
    seconds = float(probe.stdout.strip())
    if abs(seconds - 180) > 0.25:
        raise StopRun(f"Silent visual duration is {seconds:.3f}s, not 180s.")
    print(f"VISUAL_CUT_READY {SILENT} duration={seconds:.3f}s", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    shots, marker = read_approved()
    print(f"VALID_CHIKUGO_PLAN model={MODEL} shots=30 seconds=180 refs=none retries=0", flush=True)
    if args.validate_only:
        return 0
    if not args.execute:
        parser.error("pass --validate-only or --execute")
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("GITHUB_REF") != f"refs/heads/{BRANCH}":
        raise StopRun("Execution is restricted to the authorized GitHub Actions run on the fixed branch.")
    if os.getenv("GITHUB_RUN_ATTEMPT", "1") != "1":
        raise StopRun("A GitHub run rerun is not authorized; no additional video create requests.")
    if (HERE / "CANCEL_REQUEST").is_file():
        raise StopRun("CANCEL_REQUEST exists; stopping before any provider API call.")
    key = os.getenv("AGNES_API_KEY", "").strip()
    if not key:
        raise StopRun("AGNES_API_KEY unavailable; no create request sent.")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise StopRun("ffmpeg/ffprobe unavailable; no create request sent.")
    raw_base = os.getenv("AGNES_BASE_URL", "https://apihub.agnes-ai.com").strip() or "https://apihub.agnes-ai.com"
    base_url = raw_base.rstrip("/")
    if base_url.endswith("/v1"):
        base_url = base_url[:-3]
    run_id = os.getenv("GITHUB_RUN_ID", "")
    if not run_id.isdigit():
        raise StopRun("GitHub run ID missing; no create request sent.")

    CLIPS.mkdir(parents=True, exist_ok=True)
    doc = {"project_id": approval_project(), "model": MODEL, "request_id": marker["request_id"],
           "submission_run_id": run_id, "submission_run_attempt": "1", "shots": {}}
    if RESULTS.exists():
        prior = json.loads(RESULTS.read_text(encoding="utf-8"))
        if prior.get("submission_run_id"):
            raise StopRun("Single authorized submission has already been consumed; no rerun or replacement creates.")
    persist(doc, "lock one-shot 180-second submission")

    # Submit all 30 tasks once, with required spacing. No POST is issued from the polling loop.
    last_create = 0.0
    for shot in shots:
        sid = shot["id"]
        row = {"id": sid, "status": "creating", "seconds": 6, "prompt_sha256": shot["prompt_sha256"],
               "pre_create_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        doc["shots"][sid] = row
        persist(doc, f"pre-create checkpoint {sid}")
        if last_create:
            delay = CREATE_GAP_SECONDS - (time.time() - last_create)
            if delay > 0:
                print(f"{sid}: waiting {delay:.0f}s for create spacing.", flush=True)
                time.sleep(delay)
        try:
            code, body, text, _ = request("POST", base_url + "/v1/videos", key, payload_for(shot), timeout=120)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            row.update({"status": "unknown", "error": f"POST outcome ambiguous ({type(exc).__name__}); NO RETRY."})
            persist(doc, f"ambiguous create {sid}; no retry")
            raise StopRun(f"{sid}: POST outcome ambiguous; stopping the batch without retry.") from exc
        last_create = time.time()
        if not 200 <= code < 300 or body is None:
            row.update({"status": "create_rejected" if code < 500 else "unknown", "http_status": code, "error": text[:300]})
            persist(doc, f"create stopped {sid}; no retry")
            raise StopRun(f"{sid}: provider returned HTTP {code}; no retry or replacement.")
        video_id = nested_id(body, ("video_id", "videoId"))
        task_id = nested_id(body, ("id", "task_id", "taskId"))
        if not video_id:
            row.update({"status": "unknown", "task_id": task_id or None, "error": "No video_id in response; NO RETRY."})
            persist(doc, f"unresolved create {sid}; no retry")
            raise StopRun(f"{sid}: response did not include video_id; no replacement request.")
        row.update({"status": "submitted", "video_id": video_id, "task_id": task_id or None,
                    "submitted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        persist(doc, f"submitted {sid} once")
        print(f"{sid}: submitted once; task ID checkpointed.", flush=True)

    # Poll and download only the IDs recorded above. This phase cannot create a task.
    for shot in shots:
        sid = shot["id"]
        row = doc["shots"][sid]
        final, video_url = poll(key, str(row.get("video_id", "")), shot, base_url)
        if not video_url:
            row.update({"status": "failed", "provider_status": str(final.get("status", "failed"))})
            persist(doc, f"provider failed {sid}; no replacement")
            raise StopRun(f"{sid}: provider task failed; no automatic replacement task.")
        try:
            clip_hash, clip_bytes = download(video_url, CLIPS / f"{sid}.mp4")
        except (urllib.error.URLError, TimeoutError, OSError, StopRun) as exc:
            row.update({"status": "download_failed", "error": f"Download failed ({type(exc).__name__}); no regeneration."})
            persist(doc, f"download failed {sid}; no regeneration")
            raise StopRun(f"{sid}: result download failed; no new generation request.") from exc
        row.update({"status": "completed", "sha256": clip_hash, "bytes": clip_bytes,
                    "provider_status": str(final.get("status", "completed")),
                    "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        persist(doc, f"completed {sid}")
        print(f"{sid}: saved {clip_bytes} bytes sha256={clip_hash}", flush=True)

    if any(doc["shots"][shot["id"]]["status"] != "completed" for shot in shots):
        raise StopRun("Not all 30 approved clips completed; no partial film will be assembled.")
    assemble_visual(shots)
    doc["phase"] = "visual_cut_ready"
    doc["visual_cut"] = {"path": str(SILENT.relative_to(ROOT)), "duration_seconds": 180,
                         "ai_reenactment_label_burned_in": LABEL, "audio": "pending voice-11 mix", "human_review": "pending"}
    persist(doc, "all 30 clips ready; silent 180-second visual cut assembled")
    return 0


def approval_project() -> str:
    return json.loads(APPROVAL.read_text(encoding="utf-8"))["project_id"]


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except StopRun as exc:
        print(f"SAFE_STOP: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(2)
