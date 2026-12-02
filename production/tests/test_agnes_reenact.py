#!/usr/bin/env python3
"""Offline tests for production/agnes_reenact.py (Agnes 2.5 reference mode).

A small in-process HTTP server imitates the Agnes gateway (create task,
poll, video download), so the CLI flow can be exercised without network
access or an API key. The mock returns the 2.5 completed shape
(top-level ``url``), which differs from the V2.0 shape.

Run:  python3 -m pytest production/tests/test_agnes_reenact.py -q
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

PRODUCTION_DIR = Path(__file__).resolve().parents[1]
SCRIPT = PRODUCTION_DIR / "agnes_reenact.py"
sys.path.insert(0, str(PRODUCTION_DIR))

import agnes_reenact  # noqa: E402

API_KEY = "test-key"
FAKE_VIDEO = b"\x00\x00\x00\x18ftypmp42" + bytes(range(256)) * 32  # 8 KB, > the 1 KB sanity floor
PHOTO = "https://example.com/portrait.png"
SOURCE = "https://example.com/source.mp4"


class MockAgnes25(BaseHTTPRequestHandler):
    """Scriptable stand-in for apihub.agnes-ai.com (2.5 reference shape)."""

    poll_script: list = []
    requests: list = []

    def log_message(self, *_args):  # keep test output clean
        pass

    def _send(self, code, body=None, raw=None, ctype="application/json"):
        data = raw if raw is not None else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _authorized(self):
        return self.headers.get("Authorization") == f"Bearer {API_KEY}"

    def completed_body(self):
        host, port = self.server.server_address[:2]
        return {
            "id": "task_1",
            "task_id": "task_1",
            "video_id": "video_1",
            "object": "video",
            "model": "agnes-video-2.5",
            "status": "completed",
            "progress": 100,
            "seconds": "5",
            "size": "720P",
            "url": f"http://{host}:{port}/out.mp4",  # 2.5: top-level url
        }

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        payload = json.loads(self.rfile.read(length) or b"{}")
        type(self).requests.append(("POST", self.path, payload))
        if not self._authorized():
            return self._send(401, {"error": {"message": "invalid api key", "code": "unauthorized"}})
        if self.path != "/v1/videos":
            return self._send(404, {"error": "not found"})
        if payload.get("mode") != "reference":
            return self._send(400, {"error": {"message": "mode must be reference"}})
        if not isinstance(payload.get("seconds"), str):
            return self._send(400, {"error": {"message": "seconds must be a string"}})
        if not payload.get("videos"):
            return self._send(400, {"error": {"message": "videos is required"}})
        return self._send(200, {
            "id": "task_1", "task_id": "task_1", "video_id": "video_1",
            "object": "video", "model": payload.get("model"),
            "status": "queued", "progress": 0, "created_at": 1,
            "seconds": payload.get("seconds"), "size": payload.get("size"),
        })

    def do_GET(self):
        type(self).requests.append(("GET", self.path, None))
        parsed = urlparse(self.path)
        if parsed.path == "/out.mp4":
            return self._send(200, raw=FAKE_VIDEO, ctype="video/mp4")
        if not self._authorized():
            return self._send(401, {"error": {"message": "invalid api key"}})
        if parsed.path == "/agnesapi":
            query = parse_qs(parsed.query)
            if query.get("video_id") != ["video_1"]:
                return self._send(404, {"error": {"message": "unknown video_id"}})
            if query.get("model_name") != ["agnes-video-2.5"]:
                return self._send(400, {"error": {"message": "model_name required for reference"}})
            if type(self).poll_script:
                code, body = type(self).poll_script.pop(0)
            else:
                code, body = 200, self.completed_body()
            if body == "COMPLETED":
                body = self.completed_body()
            return self._send(code, body)
        return self._send(404, {"error": "not found"})


def run_cli(*args, base_url=None, api_key=API_KEY):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GITHUB_")}
    env.pop("AGNES_BASE_URL", None)
    if api_key is not None:
        env["AGNES_API_KEY"] = api_key
    else:
        env.pop("AGNES_API_KEY", None)
    cmd = [sys.executable, str(SCRIPT), *args]
    if base_url:
        cmd += ["--base-url", base_url, "--poll-interval", "0.02", "--retry-delay", "0.02"]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=60, env=env)


class PayloadTests(unittest.TestCase):
    def payload(self, *args):
        result = run_cli("--dry-run", "--photo", PHOTO, "--video", SOURCE, *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_reference_payload_shape(self):
        payload = self.payload()
        self.assertEqual(payload["model"], "agnes-video-2.5")
        self.assertEqual(payload["mode"], "reference")
        self.assertEqual(payload["seconds"], "5")  # string, not int
        self.assertEqual(payload["size"], "720P")
        self.assertEqual(payload["aspect_ratio"], "16:9")
        self.assertEqual(payload["n"], 1)
        self.assertEqual(payload["images"], [PHOTO])
        self.assertEqual(payload["videos"], [{"url": SOURCE, "start_seconds": 0, "require_audio": False}])
        self.assertIn("<Picture 1>", payload["prompt"])
        self.assertIn("<Video 1>", payload["prompt"])
        # 2.5 rejects V2.0 fields
        for forbidden in ("width", "height", "num_frames", "frame_rate", "negative_prompt"):
            self.assertNotIn(forbidden, payload)

    def test_custom_prompt_gets_placeholders(self):
        payload = self.payload("--prompt", "She waves at the camera")
        self.assertIn("<Picture 1>", payload["prompt"])
        self.assertIn("<Video 1>", payload["prompt"])
        self.assertIn("She waves", payload["prompt"])

    def test_multiple_photos_and_options(self):
        payload = self.payload(
            "--photo", "https://example.com/second.png",
            "--seconds", "8", "--size", "1080P", "--aspect", "9:16",
            "--seed", "42", "--start-seconds", "2.5", "--require-audio",
        )
        self.assertEqual(payload["images"], [PHOTO, "https://example.com/second.png"])
        self.assertEqual(payload["seconds"], "8")
        self.assertEqual(payload["size"], "1080P")
        self.assertEqual(payload["aspect_ratio"], "9:16")
        self.assertEqual(payload["seed"], 42)
        self.assertEqual(payload["videos"][0]["start_seconds"], 2.5)
        self.assertTrue(payload["videos"][0]["require_audio"])

    def test_flash_model_is_rejected(self):
        result = run_cli("--dry-run", "--photo", PHOTO, "--video", SOURCE, "--model", "agnes-video-2.5-flash")
        self.assertEqual(result.returncode, 1)
        self.assertIn("videos is not supported", result.stderr)

    def test_invalid_inputs_are_rejected(self):
        self.assertEqual(run_cli("--dry-run", "--photo", PHOTO, "--video", SOURCE, "--seconds", "3").returncode, 1)
        self.assertEqual(run_cli("--dry-run", "--photo", PHOTO, "--video", SOURCE, "--seconds", "13").returncode, 1)
        self.assertEqual(run_cli("--dry-run", "--video", SOURCE).returncode, 1)  # missing photo
        self.assertEqual(run_cli("--dry-run", "--photo", PHOTO).returncode, 1)  # missing video
        self.assertEqual(run_cli("--dry-run", "--photo", "/local/a.png", "--video", SOURCE).returncode, 1)
        self.assertEqual(run_cli("--dry-run", "--photo", PHOTO, "--video", "/local/a.mp4").returncode, 1)
        too_many = ["--photo", PHOTO] + sum([["--photo", f"https://example.com/p{i}.png"] for i in range(8)], [])
        self.assertEqual(run_cli("--dry-run", "--video", SOURCE, *too_many).returncode, 1)


class HelperTests(unittest.TestCase):
    def test_normalize_base_url(self):
        self.assertEqual(agnes_reenact.normalize_base_url("https://apihub.agnes-ai.com/v1"), "https://apihub.agnes-ai.com")
        self.assertEqual(agnes_reenact.normalize_base_url("https://apihub.agnes-ai.com/v1/"), "https://apihub.agnes-ai.com")
        self.assertEqual(agnes_reenact.normalize_base_url("https://apihub.agnes-ai.com"), "https://apihub.agnes-ai.com")

    def test_estimate_cost(self):
        text = agnes_reenact.estimate_cost({"size": "720P", "seconds": "5"})
        self.assertIn("$0.12", text)  # 5 * 0.025, lower bound only

    def test_local_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            photo = Path(tmp) / "p.png"
            photo.write_bytes(b"\x89PNG" + b"0" * 100)
            result = run_cli("--local-photo", str(photo))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("publicly reachable", result.stderr)
            missing = run_cli("--local-photo", str(Path(tmp) / "nope.png"))
            self.assertEqual(missing.returncode, 1)


class EndToEndTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), MockAgnes25)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        host, port = cls.server.server_address[:2]
        cls.base_url = f"http://{host}:{port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        MockAgnes25.poll_script = []
        MockAgnes25.requests = []
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "reenact.mp4"

    def tearDown(self):
        self.tmp.cleanup()

    def test_happy_path(self):
        MockAgnes25.poll_script = [(200, {"status": "in_progress", "progress": 50}), (200, "COMPLETED")]
        result = run_cli("--photo", PHOTO, "--video", SOURCE, "--output", str(self.out), base_url=self.base_url)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), str(self.out))
        self.assertEqual(self.out.read_bytes(), FAKE_VIDEO)

        sidecar = json.loads(self.out.with_suffix(".json").read_text())
        self.assertEqual(sidecar["request"]["mode"], "reference")
        self.assertEqual(sidecar["request"]["videos"][0]["url"], SOURCE)
        self.assertEqual(sidecar["final_response"]["status"], "completed")

        posts = [r for r in MockAgnes25.requests if r[0] == "POST"]
        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0][2]["images"], [PHOTO])
        polls = [r[1] for r in MockAgnes25.requests if r[0] == "GET" and r[1].startswith("/agnesapi")]
        self.assertTrue(all("video_id=video_1" in p and "model_name=agnes-video-2.5" in p for p in polls))
        self.assertNotIn(API_KEY, result.stderr + result.stdout)

    def test_missing_api_key(self):
        result = run_cli("--photo", PHOTO, "--video", SOURCE, "--output", str(self.out),
                         base_url=self.base_url, api_key=None)
        self.assertEqual(result.returncode, 1)
        self.assertIn("AGNES_API_KEY", result.stderr)
        self.assertEqual(MockAgnes25.requests, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
