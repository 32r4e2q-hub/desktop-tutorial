#!/usr/bin/env python3
"""把 Agnes 的 720P 源片用 FSRCNN 神经网络放大到 1080P（手册 §7：源片 ≤720P 不得直接拉伸）。

亮度走 FSRCNN ×2（models/fsrcnn_x2.onnx，由 Saafke/FSRCNN_Tensorflow 的 FSRCNN_x2.pb 转换，
Apache-2.0，逐像素核对过），再缩到 1920×1080；色度用双三次。画幅不是 16:9 时居中裁切，不压扁。

只放大成片用得到的帧（trim_in 起、duration 长），放大过的按源片 SHA-256 复用。

    python3 upscale.py --sources work/.../sources --out work/.../upscaled
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

import cv2
import numpy as np
import onnxruntime as ort

HERE = Path(__file__).resolve().parent
MODEL = HERE / "models" / "fsrcnn_x2.onnx"
W, H, FPS = 1920, 1080, 24


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def geometry(path: Path) -> tuple[int, int, int, int]:
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height", "-of", "json", str(path)], text=True)
    s = json.loads(raw)["streams"][0]
    w, h = int(s["width"]), int(s["height"])
    cw, ch = (w, h) if w * 9 <= h * 16 else (round(h * 16 / 9 / 2) * 2, h)
    if w * 9 < h * 16:
        ch = round(w * 9 / 16 / 2) * 2
    return w, h, cw, ch


def window(w: int, h: int, cw: int, ch: int, reframe) -> tuple[int, int, int, int]:
    """剪辑时的推近构图 reframe=[倍数, 中心x, 中心y]：先在源片上裁，再放大，不对放大结果二次拉伸。"""
    zoom, cx, cy = reframe or (1.0, .5, .5)
    vw, vh = round(cw / zoom / 2) * 2, round(ch / zoom / 2) * 2
    x = (w - cw) / 2 + min(max(cx * cw - vw / 2, 0), cw - vw)
    y = (h - ch) / 2 + min(max(cy * ch - vh / 2, 0), ch - vh)
    return vw, vh, int(x // 2 * 2), int(y // 2 * 2)


def upscale(source: Path, dest: Path, need: int, trim: float, threads: int, reframe=None) -> dict:
    stamp = dest.with_suffix(".json")
    w, h, cw, ch = geometry(source)
    cw, ch, x0, y0 = window(w, h, cw, ch, reframe)
    meta = {"source_sha256": digest(source), "model_sha256": digest(MODEL), "frames": need, "trim_in": trim,
            "source_size": [w, h], "crop": [cw, ch, x0, y0]}
    if dest.is_file() and stamp.is_file():
        old = json.loads(stamp.read_text())
        if {k: old.get(k) for k in meta} == meta:
            return {"id": source.stem, "cached": True}
    started = time.time()
    options = ort.SessionOptions()
    options.intra_op_num_threads = threads
    net = ort.InferenceSession(str(MODEL), options, providers=["CPUExecutionProvider"])
    # 轻度时域降噪只为压住压缩噪点，免得被超分放大。
    reader = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{trim:.3f}", "-i", str(source), "-an", "-vf",
                               f"fps={FPS},crop={cw}:{ch}:{x0}:{y0},hqdn3d=1.2:1.2:3:3,format=yuv420p",
                               "-f", "rawvideo", "pipe:1"], stdout=subprocess.PIPE)
    temporary = dest.with_name(dest.stem + ".part.mp4")
    writer = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p",
                               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-c:v", "libx264",
                               "-preset", "veryfast", "-crf", "11", "-pix_fmt", "yuv420p", str(temporary)],
                              stdin=subprocess.PIPE)
    size, frames, last = cw * ch * 3 // 2, 0, b""
    while frames < need:
        raw = reader.stdout.read(size)
        if len(raw) < size:
            break
        buf = np.frombuffer(raw, np.uint8)
        y = buf[: cw * ch].reshape(ch, cw).astype(np.float32)
        u = buf[cw * ch: cw * ch * 5 // 4].reshape(ch // 2, cw // 2)
        v = buf[cw * ch * 5 // 4:].reshape(ch // 2, cw // 2)
        big = net.run(None, {"y": ((y - 16) / 219)[None, None]})[0][0, 0]
        big = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA)
        last = np.clip(big * 219 + 16, 0, 255).round().astype(np.uint8).tobytes() + b"".join(
            cv2.resize(plane, (W // 2, H // 2), interpolation=cv2.INTER_CUBIC).tobytes() for plane in (u, v))
        writer.stdin.write(last)
        frames += 1
    reader.kill()
    reader.wait()
    held = need - frames
    if held > FPS // 2:
        writer.kill()
        raise RuntimeError(f"{source.name}: 源片短了 {held} 帧，不用静帧顶替")
    for _ in range(held):
        writer.stdin.write(last)
    writer.stdin.close()
    if writer.wait():
        raise RuntimeError(f"{source.name}: 超分编码失败")
    temporary.replace(dest)
    stamp.write_text(json.dumps({**meta, "held_frames": held}) + "\n")
    return {"id": source.stem, "source": [w, h], "crop": meta["crop"], "frames": need, "held": held,
            "seconds": round(time.time() - started)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    shots = json.loads((HERE / "story.json").read_text(encoding="utf-8"))["shots"]
    threads = max(1, (os.cpu_count() or 2) // args.workers)
    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        for row in pool.map(lambda s: upscale(args.sources / f"{s['id']}.mp4", args.out / f"{s['id']}.mp4",
                                              round(float(s["duration"]) * FPS), float(s.get("trim_in", 0)), threads,
                                              s.get("reframe")),
                            shots):
            print("UPSCALE", json.dumps(row), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
