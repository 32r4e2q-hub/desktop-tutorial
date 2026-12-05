"""视频上传区接收服务：分片上传、字节一致、Range 播放、越界与非法输入。

在临时目录里起一个真的 HTTP 服务（端口 0 自动分配），不碰仓库的 incoming_uploads/。
"""
from __future__ import annotations

import hashlib
import http.client
import importlib.util
import json
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SERVER = ROOT / "production" / "video-upload-area" / "server.py"

spec = importlib.util.spec_from_file_location("upload_server", SERVER)
server_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server_mod)


@pytest.fixture()
def live(tmp_path, monkeypatch):
    monkeypatch.setattr(server_mod, "UPLOAD_DIR", tmp_path / "incoming_uploads")
    monkeypatch.setattr(server_mod, "TMP_DIR", tmp_path / "incoming_uploads" / ".tmp")
    server_mod.UPLOAD_DIR.mkdir(parents=True)
    server_mod.TMP_DIR.mkdir(parents=True)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server_mod.Handler)
    httpd.daemon_threads = True
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield httpd.server_address[1]
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join(timeout=5)


def request(port, method, path, body=None, headers=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        conn.request(method, path, body=body, headers=headers or {})
        response = conn.getresponse()
        return response.status, dict(response.getheaders()), response.read()
    finally:
        conn.close()


def post_json(port, path, payload):
    status, _, body = request(port, "POST", path, json.dumps(payload).encode(),
                              {"Content-Type": "application/json"})
    return status, json.loads(body)


def test_pages_and_health_are_served(live):
    for path in ("/", "/preflight", "/health", "/api/list"):
        status, headers, body = request(live, "GET", path)
        assert status == 200, path
    status, _, body = request(live, "GET", "/")
    assert "视频上传区" in body.decode("utf8")
    assert 'action="/upload' not in body.decode("utf8")  # 用 fetch 分片，不是整表单
    status, _, body = request(live, "GET", "/health")
    assert json.loads(body)["dir"] == "incoming_uploads"


def test_chunked_upload_round_trip_keeps_bytes(live, tmp_path):
    payload = bytes(range(256)) * 4000  # 1.0 MB of non-text bytes
    source = tmp_path / "参考视频.mp4"
    source.write_bytes(payload)
    sha = hashlib.sha256(payload).hexdigest()

    status, init = post_json(live, "/upload/init", {"name": "参考视频.mp4", "size": len(payload)})
    assert status == 200 and init["ok"] and init["chunk_limit"] > 0
    chunk = init["chunk_limit"]
    offset = 0
    while offset < len(payload):
        piece = payload[offset:offset + chunk]
        status, _, body = request(live, "POST", f"/upload/chunk?id={init['id']}&offset={offset}",
                                  piece, {"Content-Type": "application/octet-stream"})
        assert status == 200, body
        offset = json.loads(body)["received"]
    status, _, body = request(live, "POST", f"/upload/finish?id={init['id']}")
    result = json.loads(body)
    assert status == 200 and result["ok"]
    assert result["name"] == "参考视频.mp4"
    assert result["path"] == "incoming_uploads/参考视频.mp4" or result["path"].endswith("参考视频.mp4")
    saved = server_mod.UPLOAD_DIR / result["name"]
    assert hashlib.sha256(saved.read_bytes()).hexdigest() == sha


def test_duplicate_names_do_not_overwrite(live):
    payload = b"x" * 1000
    for _ in range(2):
        _, init = post_json(live, "/upload/init", {"name": "same.mp4", "size": len(payload)})
        request(live, "POST", f"/upload/chunk?id={init['id']}&offset=0", payload,
                {"Content-Type": "application/octet-stream"})
        request(live, "POST", f"/upload/finish?id={init['id']}")
    names = sorted(p.name for p in server_mod.UPLOAD_DIR.iterdir() if p.is_file())
    assert names == ["same-2.mp4", "same.mp4"]


def test_wrong_offset_and_oversized_chunk_are_rejected(live):
    payload = b"a" * 100
    _, init = post_json(live, "/upload/init", {"name": "offset.mp4", "size": 200})
    status, _, body = request(live, "POST", f"/upload/chunk?id={init['id']}&offset=50", payload,
                              {"Content-Type": "application/octet-stream"})
    assert status == 409 and json.loads(body)["expected_offset"] == 0

    status, _, body = request(live, "POST", f"/upload/chunk?id={init['id']}&offset=0", b"b" * 300,
                              {"Content-Type": "application/octet-stream"})
    assert status == 400
    # 声明 200 B 却超发，服务端必须拒绝
    _, init2 = post_json(live, "/upload/init", {"name": "over.mp4", "size": 10})
    status, _, _ = request(live, "POST", f"/upload/chunk?id={init2['id']}&offset=0", b"c" * 20,
                           {"Content-Type": "application/octet-stream"})
    assert status == 400


def test_finish_requires_complete_file(live):
    _, init = post_json(live, "/upload/init", {"name": "part.mp4", "size": 500})
    request(live, "POST", f"/upload/chunk?id={init['id']}&offset=0", b"d" * 100,
            {"Content-Type": "application/octet-stream"})
    status, _, body = request(live, "POST", f"/upload/finish?id={init['id']}")
    assert status == 400
    assert "不完整" in json.loads(body)["error"]
    assert not any(p.suffix == ".mp4" for p in server_mod.UPLOAD_DIR.iterdir() if p.is_file())


def test_bad_ids_and_missing_sessions(live):
    assert request(live, "POST", "/upload/chunk?id=../../etc/passwd&offset=0", b"x", {})[0] == 400
    assert request(live, "POST", "/upload/chunk?id=" + "a" * 32 + "&offset=0", b"x", {})[0] == 404
    assert request(live, "POST", "/upload/finish?id=" + "b" * 32)[0] == 404
    assert request(live, "GET", "/files/..%2Fserver.py")[0] in (400, 404)


def test_range_requests_serve_video_for_playback(live, tmp_path):
    payload = bytes(range(256)) * 2000
    _, init = post_json(live, "/upload/init", {"name": "range.mp4", "size": len(payload)})
    offset = 0
    while offset < len(payload):
        piece = payload[offset:offset + init["chunk_limit"]]
        status, _, body = request(live, "POST", f"/upload/chunk?id={init['id']}&offset={offset}",
                                  piece, {"Content-Type": "application/octet-stream"})
        offset = json.loads(body)["received"]
    _, _, body = request(live, "POST", f"/upload/finish?id={init['id']}")
    url = json.loads(body)["url"]

    status, headers, part = request(live, "GET", url, headers={"Range": "bytes=100-199"})
    assert status == 206
    assert headers["Content-Range"] == f"bytes 100-199/{len(payload)}"
    assert part == payload[100:200]
    status, headers, whole = request(live, "GET", url)
    assert status == 200 and whole == payload and headers["Content-Type"] == "video/mp4"


def test_name_sanitising():
    assert server_mod.safe_name("../../etc/passwd") == "passwd.mp4"
    assert server_mod.safe_name("..\\..\\win.mp4") == "win.mp4"
    assert server_mod.safe_name("") == "upload.mp4"
    assert server_mod.safe_name("第20期 成片.mp4") == "第20期 成片.mp4"
    assert server_mod.safe_name("a\x00b.mp4") == "ab.mp4"


def test_duplicate_chunk_is_acknowledged(live):
    """代理重试 / 客户端重发同一片时，不能把整次上传判死。"""
    payload = b"z" * 1000
    _, init = post_json(live, "/upload/init", {"name": "dup.mp4", "size": len(payload)})
    for _ in range(3):
        status, _, body = request(live, "POST", f"/upload/chunk?id={init['id']}&offset=0", payload,
                                  {"Content-Type": "application/octet-stream"})
        assert status == 200, body
        result = json.loads(body)
        assert result["received"] == len(payload)
    status, _, body = request(live, "POST", f"/upload/finish?id={init['id']}")
    assert status == 200 and json.loads(body)["bytes"] == len(payload)


def test_init_recommends_a_small_chunk_and_rejects_empty(live):
    _, init = post_json(live, "/upload/init", {"name": "small.mp4", "size": 10})
    assert init["recommended_chunk"] <= 1024 * 1024
    status, body = post_json(live, "/upload/init", {"name": "empty.mp4", "size": 0})
    assert status == 400 and "空" in body["error"]


def test_upload_area_ignored_by_git():
    ignore = (ROOT / ".gitignore").read_text(encoding="utf8")
    assert "incoming_uploads/" in ignore
