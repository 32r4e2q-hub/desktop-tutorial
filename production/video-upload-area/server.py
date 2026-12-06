#!/usr/bin/env python3
"""视频上传区 · 本地接收服务（只用标准库，无第三方依赖）

用途：主创把参考视频 / 成片拖进浏览器页面，文件落到仓库的 incoming_uploads/
（已在 .gitignore 里，不会被提交），Agent 之后抽帧看片、对节奏和画面风格。

    python3 production/video-upload-area/server.py           # http://localhost:8767
    PORT=9000 python3 production/video-upload-area/server.py

接口（分片上传，避免大文件一次塞进代理）：
    POST /upload/init        {"name": "参考.mp4", "size": 123456}   → {"ok":true,"id":"..."}
    POST /upload/chunk?id=..&offset=..   raw bytes                  → {"ok":true,"received":N}
    POST /upload/finish?id=..                                      → {"ok":true,"name":..,"bytes":..,"url":..}
    GET  /api/list                                                  → {"ok":true,"files":[...]}
    GET  /files/<name>        支持 Range，可直接在浏览器里拖动播放
    GET  /                    上传页面
    GET  /preflight           之前的「本机预检」单文件页（可选）
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
UPLOAD_DIR = ROOT / "incoming_uploads"
TMP_DIR = UPLOAD_DIR / ".tmp"
MAX_BYTES = 4 * 1024**3          # 4 GiB 上限，足够一次成片或参考片
CHUNK_LIMIT = 32 * 1024**2       # 单次分片上限
DEFAULT_CHUNK = 1024 * 1024      # 默认 1 MiB：预览代理对大请求体不友好，小片最稳
ID_RE = re.compile(r"^[0-9a-f]{32}$")
PORT = int(os.getenv("PORT", "8767"))
HOST = os.getenv("HOST", "0.0.0.0")

MIME = {
    ".mp4": "video/mp4", ".m4v": "video/mp4", ".mov": "video/quicktime",
    ".webm": "video/webm", ".mkv": "video/x-matroska", ".avi": "video/x-msvideo",
    ".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8",
    ".md": "text/markdown; charset=utf-8",
}


def safe_name(raw: str) -> str:
    """保留中文和常规字符，去掉路径分隔符与控制字符。"""
    name = unquote(raw or "").replace("\\", "/").split("/")[-1]
    name = re.sub(r"[\x00-\x1f\x7f]", "", name).strip().strip(".")
    name = name.replace("/", "_")
    if not name:
        name = "upload"
    if not Path(name).suffix:
        name += ".mp4"
    return name[:180]


def unique_path(name: str) -> Path:
    target = UPLOAD_DIR / name
    if not target.exists():
        return target
    stem, suffix = Path(name).stem, Path(name).suffix
    for n in range(2, 1000):
        candidate = UPLOAD_DIR / f"{stem}-{n}{suffix}"
        if not candidate.exists():
            return candidate
    return UPLOAD_DIR / f"{stem}-{int(time.time())}{suffix}"


def human(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1000 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1000
    return f"{n:.1f} GB"


class Handler(BaseHTTPRequestHandler):
    server_version = "VideoUploadArea/1.0"
    protocol_version = "HTTP/1.1"

    # ---------- 基础响应 ----------
    def _headers(self, status: int, ctype: str, length: int | None = None, extra=None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        if length is not None:
            self.send_header("Content-Length", str(length))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()

    def _json(self, payload: dict, status: int = 200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._headers(status, "application/json; charset=utf-8", len(body))
        if self.command != "HEAD":
            self.wfile.write(body)

    def _file(self, path: Path, download: bool = False):
        if not path.is_file():
            self._json({"ok": False, "error": "文件不存在"}, 404)
            return
        size = path.stat().st_size
        ctype = MIME.get(path.suffix.lower(), "application/octet-stream")
        start, end = 0, size - 1
        status = 200
        range_header = self.headers.get("Range")
        if range_header and range_header.startswith("bytes="):
            try:
                spec = range_header[len("bytes="):].split(",")[0].strip()
                left, _, right = spec.partition("-")
                left, right = left.strip(), right.strip()
                if left:
                    start = int(left)
                    end = int(right) if right else size - 1
                elif right:  # 后缀范围：最后 N 字节
                    start = max(0, size - int(right))
                end = min(end, size - 1)
                if start > end or start >= size:
                    self._headers(416, ctype, 0, {"Content-Range": f"bytes */{size}"})
                    return
                status = 206
            except ValueError:
                start, end, status = 0, size - 1, 200
        length = end - start + 1
        extra = {"Accept-Ranges": "bytes"}
        if status == 206:
            extra["Content-Range"] = f"bytes {start}-{end}/{size}"
        if download:
            extra["Content-Disposition"] = f'attachment; filename="{path.name}"'
        self._headers(status, ctype, length, extra)
        if self.command == "HEAD":
            return
        # 单独捕获写失败：客户端中途关页 / 拖动进度不该在 stderr 里刷异常栈。
        try:
            self._stream(path, start, length)
        except (BrokenPipeError, ConnectionResetError):
            return

    def _stream(self, path: Path, start: int, length: int):
        with path.open("rb") as f:
            f.seek(start)
            remaining = length
            while remaining > 0:
                block = f.read(min(1024 * 512, remaining))
                if not block:
                    break
                self.wfile.write(block)
                remaining -= len(block)

    # ---------- 路由 ----------
    def do_OPTIONS(self):
        self._headers(204, "text/plain", 0)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        # 浏览器会给中文文件名做百分号编码，但命令行 / 旧客户端可能直接发原始字节。
        raw = self.path.encode("latin-1", "surrogateescape")
        parts = urlsplit(raw.decode("utf-8", "surrogateescape"))
        path = unquote(parts.path)
        if path in ("/", "/index.html"):
            self._file(HERE / "upload.html")
        elif path == "/preflight":
            self._file(HERE / "video-upload.html")
        elif path == "/api/list":
            self._json({"ok": True, "files": list_uploads(), "max_bytes": MAX_BYTES})
        elif path == "/health":
            self._json({"ok": True, "dir": "incoming_uploads", "max_bytes": MAX_BYTES,
                        "root": str(UPLOAD_DIR)})
        elif path.startswith("/files/"):
            name = path[len("/files/"):]
            target = (UPLOAD_DIR / Path(name).name).resolve()
            if UPLOAD_DIR.resolve() not in target.parents:
                self._json({"ok": False, "error": "路径不合法"}, 400)
            else:
                self._file(target)
        else:
            self._json({"ok": False, "error": "没有这个页面"}, 404)

    def do_POST(self):
        parts = urlsplit(self.path)
        query = parse_qs(parts.query)
        try:
            if parts.path == "/upload/init":
                return self._upload_init()
            if parts.path == "/upload/chunk":
                return self._upload_chunk(query)
            if parts.path == "/upload/finish":
                return self._upload_finish(query)
        except (BrokenPipeError, ConnectionResetError):
            return
        except Exception as exc:  # 不让单次异常打死服务
            self.log_error("upload failed: %r", exc)
            try:
                self._json({"ok": False, "error": f"服务器错误：{exc}"}, 500)
            except Exception:
                pass
            return
        self._json({"ok": False, "error": "没有这个接口"}, 404)

    # ---------- 上传 ----------
    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > 2 * 1024**2:
            raise ValueError("请求体不合法")
        return json.loads(self.rfile.read(length).decode("utf-8") or "{}")

    def _upload_init(self):
        data = self._read_json()
        declared = data.get("size")
        if not isinstance(declared, int) or declared < 0:
            return self._json({"ok": False, "error": "缺少文件大小"}, 400)
        if declared > MAX_BYTES:
            return self._json({"ok": False, "error": f"文件超过 {human(MAX_BYTES)} 上限"}, 413)
        if declared == 0:
            return self._json({"ok": False, "error": "文件是空的（0 字节）"}, 400)
        upload_id = os.urandom(16).hex()
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        TMP_DIR.mkdir(parents=True, exist_ok=True)
        meta = {"id": upload_id, "name": safe_name(data.get("name", "")),
                "size": declared, "created": time.time()}
        (TMP_DIR / f"{upload_id}.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        (TMP_DIR / f"{upload_id}.part").write_bytes(b"")
        self.log_message("init %s (%s, %s)", meta["name"], upload_id[:8], human(declared))
        self._json({"ok": True, "id": upload_id, "chunk_limit": CHUNK_LIMIT,
                    "recommended_chunk": DEFAULT_CHUNK, "name": meta["name"]})

    def _drain(self, length: int):
        """拒绝分片前先把请求体读完，否则残留字节会被当成下一个请求。"""
        remaining = length
        while remaining > 0:
            block = self.rfile.read(min(1024 * 512, remaining))
            if not block:
                break
            remaining -= len(block)

    def _reject_chunk(self, length: int, payload: dict, status: int = 400):
        self._drain(length)
        return self._json(payload, status)

    def _upload_chunk(self, query):
        upload_id = (query.get("id") or [""])[0]
        length = int(self.headers.get("Content-Length") or 0)
        if not ID_RE.match(upload_id):
            return self._reject_chunk(length, {"ok": False, "error": "上传 id 不合法"})
        part = TMP_DIR / f"{upload_id}.part"
        meta_path = TMP_DIR / f"{upload_id}.json"
        if not part.is_file() or not meta_path.is_file():
            return self._reject_chunk(length, {"ok": False, "error": "上传会话不存在或已过期"}, 404)
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        try:
            offset = int((query.get("offset") or [0])[0])
        except ValueError:
            return self._reject_chunk(length, {"ok": False, "error": "offset 不合法"})
        if length <= 0 or length > CHUNK_LIMIT:
            return self._reject_chunk(length, {"ok": False, "error": f"分片大小不合法（≤ {human(CHUNK_LIMIT)}）"})
        current = part.stat().st_size
        if offset < current:
            # 客户端把服务器其实已收下的片重发了一次（网络抖动 / 代理重试）：
            # 读掉请求体，按已确认的偏移回一句 ok，别让整次上传失败。
            self._drain(length)
            return self._json({"ok": True, "received": current, "duplicate": True})
        if offset > current:
            return self._reject_chunk(length, {"ok": False, "error": f"分片错位：期望 {current}，收到 {offset}",
                                               "expected_offset": current}, 409)
        if current + length > meta["size"]:
            return self._reject_chunk(length, {"ok": False, "error": "上传超过声明的文件大小"})
        remaining = length
        with part.open("ab") as f:
            while remaining > 0:
                block = self.rfile.read(min(1024 * 512, remaining))
                if not block:
                    return self._json({"ok": False, "error": "连接提前中断"}, 400)
                f.write(block)
                remaining -= len(block)
        self._json({"ok": True, "received": part.stat().st_size})

    def _upload_finish(self, query):
        upload_id = (query.get("id") or [""])[0]
        length = int(self.headers.get("Content-Length") or 0)
        if not ID_RE.match(upload_id):
            return self._reject_chunk(length, {"ok": False, "error": "上传 id 不合法"})
        part = TMP_DIR / f"{upload_id}.part"
        meta_path = TMP_DIR / f"{upload_id}.json"
        if not part.is_file() or not meta_path.is_file():
            return self._json({"ok": False, "error": "上传会话不存在或已过期"}, 404)
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        actual = part.stat().st_size
        if actual != meta["size"]:
            return self._json({"ok": False, "error": f"文件不完整：{human(actual)} / {human(meta['size'])}",
                               "received": actual}, 400)
        target = unique_path(safe_name(meta["name"]))
        shutil.move(str(part), str(target))
        meta_path.unlink(missing_ok=True)
        url = "/files/" + target.name
        try:
            shown = str(target.relative_to(ROOT))
        except ValueError:
            shown = str(target)
        self.log_message("saved %s (%s)", target.name, human(actual))
        self._json({"ok": True, "name": target.name, "bytes": actual,
                    "human": human(actual), "url": url, "path": shown})

    # ---------- 日志 ----------
    def log_message(self, fmt, *args):
        sys.stdout.write("[%s] %s\n" % (time.strftime("%H:%M:%S"), fmt % args))
        sys.stdout.flush()


def list_uploads():
    files = []
    if UPLOAD_DIR.is_dir():
        for path in sorted(UPLOAD_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
            if not path.is_file() or path.name.startswith("."):
                continue
            stat = path.stat()
            files.append({"name": path.name, "bytes": stat.st_size, "human": human(stat.st_size),
                          "mtime": int(stat.st_mtime), "url": "/files/" + path.name})
    return files


def main() -> int:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    for part in TMP_DIR.glob("*.part"):
        if part.stat().st_size == 0 and part.with_suffix(".json").exists():
            part.with_suffix(".json").unlink(missing_ok=True)
            part.unlink(missing_ok=True)
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    server.daemon_threads = True
    print(f"视频上传区已启动： http://{HOST}:{PORT}/", flush=True)
    print(f"视频保存到： {UPLOAD_DIR}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nbye", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
