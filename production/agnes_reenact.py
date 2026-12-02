#!/usr/bin/env python3
"""Person reenactment with the Agnes Video 2.5 reference API.

What this does
--------------
Give it a portrait photo (the person you want on screen) plus a short
source video (the action / scene / camera you want to copy). Agnes
Video 2.5 in ``reference`` mode re-performs the source video's motion
with the photo person as the subject and returns a new short clip.

This is **not** a pixel-exact face swap. The API docs state that
``reference`` media are treated as content / style / motion / rhythm
references and the result "may recompose or retime". Expect the
background details, clothing and camera path to drift, and the face
to be a likeness of the photo rather than a guaranteed identity match.
For a scene that must stay frame-identical, use a dedicated face-swap
pipeline (e.g. InsightFace / FaceFusion) instead.

Why a separate script
---------------------
* ``agnes_video.py`` speaks the retired V2.0 shape (width/height/
  num_frames) and only sends images. It cannot send a video.
* ``agnes-video-2.5-flash`` explicitly rejects non-empty ``videos``
  (HTTP 400: ``videos is not supported``). Only ``agnes-video-2.5``
  accepts a reference video.
* The per-project ``generate.py`` files pin the Flash payload shape
  (``ALLOWED_PAYLOAD_FIELDS``) and would reject a ``videos`` field.
  This script therefore builds the 2.5 reference payload on its own
  and reuses only the transport helpers (create / poll / download)
  from ``agnes_video.py``.

Agnes Video 2.5 reference limits (docs: agnes-video-25)
--------------------------------------------------------
* Output ``seconds``: ``"4"``–``"12"`` (string). Source video: 2–12 s,
  < 50 MB, 24–60 fps, at most 1 video.
* ``images``: at most 8, each < 15 MB, total request < 50 MB,
  each dimension 256–5760 px. Total reference files <= 12.
* ``size``: ``720P`` / ``1080P`` / ``1K`` / ``2K``;
  ``aspect_ratio``: ``21:9`` / ``16:9`` / ``4:3`` / ``1:1`` / ``3:4`` / ``9:16``.
* Prompt must name the placeholders: ``<Picture N>``, ``<Video N>``
  (numbered independently from 1). This script injects them if missing.
* All media URLs must be publicly reachable until the task completes.
  Local files must be uploaded first (e.g. commit to this public repo
  and use a ``raw.githubusercontent.com`` URL, or a Release asset URL).
* Billing: (output seconds + input video seconds) x output-resolution
  unit price (720P $0.025/s, 1080P/1K $0.040/s, 2K $0.055/s).
  A 5 s output from a 5 s source at 720P costs about $0.25.

Consent / safety
----------------
Only reenact a photo of yourself or of someone who explicitly agreed.
Do not impersonate real people, and do not use this to fabricate
identifiable victims / suspects for the crime-reconstruction series
(the repo rule is fictional actors only). The API may also refuse
requests on content-policy grounds; that refusal is final.

Examples
--------
  # inspect the request without calling the API (no key needed)
  python production/agnes_reenact.py --dry-run \\
      --photo https://example.com/portrait.png \\
      --video https://example.com/source.mp4 --seconds 5

  # real generation (needs AGNES_API_KEY)
  AGNES_API_KEY=... python production/agnes_reenact.py \\
      --photo https://raw.githubusercontent.com/<owner>/<repo>/<rev>/portrait.png \\
      --video https://raw.githubusercontent.com/<owner>/<repo>/<rev>/source.mp4 \\
      --prompt "Use <Picture 1> as the character. Follow the action and camera movement of <Video 1>." \\
      --seconds 5 --output output/reenact.mp4

  # check local files before uploading them
  python production/agnes_reenact.py --local-photo portrait.png --local-video source.mp4
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agnes_video as agnes  # noqa: E402

DEFAULT_MODEL = "agnes-video-2.5"
SUPPORTED_SIZES = ("720P", "1080P", "1K", "2K")
SUPPORTED_ASPECTS = ("21:9", "16:9", "4:3", "1:1", "3:4", "9:16")
UNIT_PRICE_PER_SECOND = {"720P": 0.025, "1080P": 0.040, "1K": 0.040, "2K": 0.055}
MAX_PHOTOS = 8
MAX_VIDEO_BYTES = 50 * 1024 * 1024
MAX_PHOTO_BYTES = 15 * 1024 * 1024

DEFAULT_PROMPT = (
    "Use <Picture 1> as the character reference (face, hairstyle and appearance). "
    "Follow the action, pose, camera movement, scene composition and timing of "
    "<Video 1>, with the <Picture 1> person performing the same actions in the same "
    "setting. Keep the shot continuous with natural motion, consistent identity "
    "across frames and cinematic lighting."
)


def log(message: str) -> None:
    print(time.strftime("[%H:%M:%S] ") + message, file=sys.stderr, flush=True)


def normalize_base_url(base_url: str) -> str:
    """Accept both ``https://apihub.agnes-ai.com`` and the docs' ``.../v1`` form."""
    base = (base_url or "").strip().rstrip("/")
    if base.endswith("/v1"):
        base = base[: -len("/v1")]
    return base or agnes.DEFAULT_BASE_URL


def validate_public_url(url: str, label: str) -> str:
    value = (url or "").strip()
    if not value.startswith(("http://", "https://")):
        raise agnes.Fatal(
            f"{label} must be a publicly reachable http(s) URL, got: {value[:80]!r}. "
            "Upload the file first (e.g. commit it to this public repo and use a "
            "raw.githubusercontent.com URL); local paths are not accepted by Agnes."
        )
    return value


def ensure_placeholders(prompt: str, n_photos: int) -> str:
    """Make sure the prompt names <Picture N> / <Video 1> so the model knows the roles."""
    text = " ".join((prompt or "").split())
    if not text:
        return DEFAULT_PROMPT
    if "<Picture" not in text:
        refs = ", ".join(f"<Picture {i}>" for i in range(1, n_photos + 1))
        text = f"Use {refs} as the character reference. " + text
    if "<Video" not in text:
        text = text + " Follow the action, pose and camera movement of <Video 1>."
    return text


def build_payload(args: argparse.Namespace) -> dict:
    model = (args.model or "").strip()
    if model != DEFAULT_MODEL:
        raise agnes.Fatal(
            f"person reenactment needs model {DEFAULT_MODEL!r} (reference video input); "
            f"got {model!r}. agnes-video-2.5-flash rejects videos input "
            "(HTTP 400: videos is not supported) and agnes-video-v2.0 is retired."
        )
    seconds = int(args.seconds)
    if not 4 <= seconds <= 12:
        raise agnes.Fatal(f"--seconds must be 4-12 for Agnes Video 2.5, got {seconds}")
    size = (args.size or "").strip()
    if size not in SUPPORTED_SIZES:
        raise agnes.Fatal(f"--size must be one of {SUPPORTED_SIZES}, got {size!r}")
    aspect = (args.aspect or "").strip()
    if aspect not in SUPPORTED_ASPECTS:
        raise agnes.Fatal(f"--aspect must be one of {SUPPORTED_ASPECTS}, got {aspect!r}")

    photos = [validate_public_url(u, f"--photo #{i}") for i, u in enumerate(args.photo or [], start=1)]
    if not photos:
        raise agnes.Fatal("at least one --photo URL is required (the person to put on screen)")
    if len(photos) > MAX_PHOTOS:
        raise agnes.Fatal(f"at most {MAX_PHOTOS} --photo URLs are allowed, got {len(photos)}")
    if not args.video:
        raise agnes.Fatal("exactly one --video URL is required (the source action/scene to copy)")
    video_url = validate_public_url(args.video, "--video")
    if len(photos) + 1 > 12:
        raise agnes.Fatal("total reference files must not exceed 12")

    start_seconds = float(args.start_seconds)
    if start_seconds < 0:
        raise agnes.Fatal(f"--start-seconds must be >= 0, got {start_seconds}")
    # Keep ints as ints in JSON (docs show 0 / 35); floats stay floats.
    start_value: Any = int(start_seconds) if float(start_seconds).is_integer() else start_seconds

    prompt = ensure_placeholders(args.prompt or "", len(photos))
    payload: dict[str, Any] = {
        "model": model,
        "prompt": prompt,
        "seconds": str(seconds),
        "size": size,
        "aspect_ratio": aspect,
        "mode": "reference",
        "n": 1,
        "images": photos,
        "videos": [
            {
                "url": video_url,
                "start_seconds": start_value,
                "require_audio": bool(args.require_audio),
            }
        ],
    }
    if args.seed is not None:
        payload["seed"] = int(args.seed)
    return payload


def estimate_cost(payload: dict) -> str:
    """Lower-bound estimate (output seconds only); input video seconds are added by Agnes."""
    unit = UNIT_PRICE_PER_SECOND.get(str(payload.get("size")), 0.025)
    output_seconds = int(str(payload.get("seconds", "5")))
    return (
        f"~${output_seconds * unit:.2f} for {output_seconds}s output at {payload.get('size')} "
        f"(plus input-video seconds at the same rate; 720P = $0.025/s)"
    )


def check_local_file(path: Path, max_bytes: int, label: str) -> None:
    if not path.is_file():
        raise agnes.Fatal(f"{label} not found: {path}")
    size = path.stat().st_size
    if size == 0:
        raise agnes.Fatal(f"{label} is empty: {path}")
    if size > max_bytes:
        raise agnes.Fatal(
            f"{label} is {size / 1e6:.1f} MB; Agnes allows at most {max_bytes / 1e6:.0f} MB "
            f"for this input. Compress / trim it first: {path}"
        )
    log(f"{label} OK: {path} ({size / 1e6:.2f} MB)")


def run_local_check(args: argparse.Namespace) -> int:
    """Validate local files and print upload guidance; never calls the API."""
    for raw in args.local_photo or []:
        check_local_file(Path(raw), MAX_PHOTO_BYTES, "photo")
    if args.local_video:
        check_local_file(Path(args.local_video), MAX_VIDEO_BYTES, "source video")
    log(
        "Next step: upload these files to a publicly reachable URL that stays valid "
        "until the task completes (e.g. commit them to this public repo and use "
        "https://raw.githubusercontent.com/<owner>/<repo>/<commit>/<path>), then "
        "re-run with --photo <URL> --video <URL>. "
        "Source video must be 2-12 s at 24-60 fps; trim longer clips with ffmpeg first."
    )
    return 0


def report_to_github(payload: dict, final: dict, video_url: str, dest: Path, size_bytes: int) -> None:
    size = str(final.get("size") or payload.get("size") or "")
    seconds = str(final.get("seconds") or payload.get("seconds") or "")
    output_file = os.environ.get("GITHUB_OUTPUT")
    if output_file:
        with open(output_file, "a", encoding="utf-8") as handle:
            handle.write(f"video_url={video_url}\n")
            handle.write(f"video_path={dest}\n")
            handle.write(f"size={size}\n")
            handle.write(f"seconds={seconds}\n")
    summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_file:
        prompt = " ".join(str(payload.get("prompt", "")).split()).replace("|", "\\|")[:500]
        rows = [
            ("Prompt", prompt),
            ("Output", f"`{dest}` ({size_bytes / 1e6:.2f} MB)"),
            ("Size", size),
            ("Duration", f"{seconds} s"),
            ("Task", str(final.get("task_id") or final.get("id") or "")),
            ("Video URL", video_url),
        ]
        with open(summary_file, "a", encoding="utf-8") as handle:
            handle.write("## Agnes person reenactment (2.5 reference)\n\n| | |\n|---|---|\n")
            for key, value in rows:
                handle.write(f"| {key} | {value} |\n")
            handle.write("\n")


def parse_args(argv: Optional[list] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Re-perform a source video with a photo person (Agnes Video 2.5 reference mode).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
        epilog=(
            "Source video: 2-12 s, <50 MB, 24-60 fps, public URL. "
            "Output: 4-12 s. This reinterprets the scene; it is not a frame-exact swap."
        ),
    )
    content = parser.add_argument_group("inputs")
    content.add_argument(
        "--photo", action="append", metavar="URL",
        help="public portrait URL (repeatable, 1-8; first = main character reference)",
    )
    content.add_argument("--video", metavar="URL", help="public source-video URL (exactly one)")
    content.add_argument(
        "--prompt", default="",
        help="what to do; <Picture N>/<Video 1> placeholders are added automatically if missing",
    )
    content.add_argument("--seed", type=int, help="fixed seed for reproducibility")
    content.add_argument(
        "--start-seconds", type=float, default=0.0,
        help="offset into the source video (videos[].start_seconds)",
    )
    content.add_argument(
        "--require-audio", action="store_true",
        help="fail if the source video has no audio track (default: audio is optional)",
    )

    shape = parser.add_argument_group("output shape")
    shape.add_argument("--seconds", type=int, default=5, help="output duration, 4-12")
    shape.add_argument("--size", choices=list(SUPPORTED_SIZES), default="720P")
    shape.add_argument("--aspect", choices=list(SUPPORTED_ASPECTS), default="16:9")

    runtime = parser.add_argument_group("runtime")
    runtime.add_argument("--output", type=Path, default=Path("output/reenact.mp4"))
    runtime.add_argument("--model", default=DEFAULT_MODEL)
    runtime.add_argument(
        "--base-url",
        default=os.environ.get("AGNES_BASE_URL", agnes.DEFAULT_BASE_URL),
        help="API gateway (env AGNES_BASE_URL; a trailing /v1 is stripped)",
    )
    runtime.add_argument("--poll-interval", type=agnes.positive_float, default=5.0)
    runtime.add_argument("--timeout", type=agnes.positive_float, default=1800.0)
    runtime.add_argument("--max-poll-failures", type=int, default=24)
    runtime.add_argument("--retry-delay", type=agnes.positive_float, default=5.0)
    runtime.add_argument("--dry-run", action="store_true", help="print the request payload and exit")

    local = parser.add_argument_group("local preflight (no API call)")
    local.add_argument("--local-photo", action="append", metavar="PATH",
                       help="check a local photo file, then exit with upload guidance")
    local.add_argument("--local-video", metavar="PATH",
                       help="check a local source-video file, then exit with upload guidance")
    return parser.parse_args(argv)


def main(argv: Optional[list] = None) -> int:
    args = parse_args(argv)
    try:
        if args.local_photo or args.local_video:
            return run_local_check(args)
        payload = build_payload(args)
        log("request payload: " + json.dumps(payload, ensure_ascii=False))
        log(f"estimated cost: {estimate_cost(payload)}")
        if args.dry_run:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0

        api_key = os.environ.get("AGNES_API_KEY", "").strip()
        if not api_key:
            raise agnes.Fatal("AGNES_API_KEY is not set (create one at https://platform.agnes-ai.com/settings/apiKeys)")
        base_url = normalize_base_url(args.base_url)
        dest: Path = args.output
        if dest.suffix.lower() != ".mp4":
            dest = dest.with_suffix(".mp4")

        created = agnes.create_task(base_url, api_key, payload, retries=4, retry_delay=args.retry_delay)
        video_id = created.get("video_id") or created.get("id") or created.get("task_id")
        task_id = created.get("task_id") or created.get("id")
        if not video_id:
            raise agnes.Fatal("create response has no video_id/task_id: " + json.dumps(created, ensure_ascii=False)[:500])
        log(
            f"task created: video_id={video_id} task_id={task_id} status={created.get('status')} "
            f"size={created.get('size')} seconds={created.get('seconds')}"
        )
        final, video_url = agnes.poll_task(
            base_url, api_key, args.model, str(video_id),
            str(task_id) if task_id else None,
            interval=args.poll_interval, timeout=args.timeout,
            max_failures=args.max_poll_failures,
        )
        log(f"video ready: {video_url}")
        size_bytes = agnes.download(video_url, dest, retries=4, retry_delay=args.retry_delay)
        log(f"saved {dest} ({size_bytes / 1e6:.2f} MB)")
        sidecar = agnes.write_sidecar(dest, payload, created, final, video_url, size_bytes)
        log(f"task details written to {sidecar}")
        report_to_github(payload, final, video_url, dest, size_bytes)
        print(dest)
        return 0
    except agnes.Fatal as exc:
        log(f"error: {exc}")
        if os.environ.get("GITHUB_ACTIONS"):
            print(f"::error::{exc}")
        return 1
    except KeyboardInterrupt:
        log("interrupted")
        return 130


if __name__ == "__main__":
    sys.exit(main())
