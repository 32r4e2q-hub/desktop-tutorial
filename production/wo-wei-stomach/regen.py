#!/usr/bin/env python3
"""我是我的胃 · 全流程重做（Agnes 生图 -> Agnes 生视频 -> 下载 clips）。

阶段 A: 用 agnes-image-2.5-flash 文生图，为每镜生成"胃"参考图，返回公网 URL。
阶段 B: 用 agnes-video-2.5-flash + 该参考图 URL 生成每镜视频片段。
输出: clips/S01.mp4 ... S07.mp4
"""
import json, os, sys, time, glob, urllib.request, urllib.error, urllib.parse

API_KEY = os.environ["AGNES_API_KEY"]
BASE = "https://apihub.agnes-ai.com"
IMG_MODEL = "agnes-image-2.5-flash"
VID_MODEL = "agnes-video-2.5-flash"
SIZE = "720P"
ASPECT = "9:16"
CREATE_INTERVAL = 12.1
POLL_INTERVAL = 45

NEG = ("text, letters, words, watermark, subtitles, logo, deformed, distorted, "
       "extra organs, grotesque, testicle, testis, scrotum, gonad, oval, sphere, "
       "egg shape, male reproductive organ")

SHOTS_INPUT = os.environ.get("SHOTS_INPUT", "").strip()


def http(method, path, payload=None, timeout=120):
    url = BASE + path
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Accept": "application/json",
        "User-Agent": "wo-wei-stomach-regen/1.0",
    }
    if payload is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
        body = r.read()
        try:
            return r.status, json.loads(body) if body else {}, ""
        except json.JSONDecodeError:
            return r.status, {}, body.decode(errors="replace")
    except urllib.error.HTTPError as e:
        body = e.read()
        try:
            return e.code, json.loads(body) if body else {}, ""
        except json.JSONDecodeError:
            return e.code, {}, body.decode(errors="replace")
    except Exception as e:
        return None, {}, str(e)


def wait_429(text, attempt):
    import re
    m = re.search(r'(\d{2}):(\d{2}):(\d{2})', text or "")
    if m:
        h, mm, ss = map(int, m.groups())
        secs = h * 3600 + mm * 60 + ss
    else:
        m2 = re.search(r'(\d+)\s*秒', text or "")
        secs = int(m2.group(1)) if m2 else 300
    secs = min(max(secs, 60), 300)
    print(f"    429 限流，等待 {secs}s (第 {attempt} 次)", flush=True)
    time.sleep(secs)


def gen_reference_image(prompt, max_retries=12):
    """文生图，返回公网 URL。"""
    payload = {
        "model": IMG_MODEL,
        "prompt": prompt,
        "size": "1K",
        "ratio": ASPECT,
        "extra_body": {"response_format": "url"},
    }
    for attempt in range(1, max_retries + 1):
        code, body, text = http("POST", "/v1/images/generations", payload, timeout=180)
        if code is None:
            print(f"  生图网络错误: {text[:150]}", flush=True)
            time.sleep(20)
            continue
        if 200 <= code < 300:
            data = body.get("data") or []
            if data and data[0].get("url"):
                url = data[0]["url"]
                print(f"  生图成功: {url[:90]}", flush=True)
                return url
            print(f"  生图成功但无 url: {str(body)[:200]}", flush=True)
            time.sleep(10)
            continue
        if code == 429:
            wait_429(text, attempt)
            continue
        print(f"  生图 HTTP {code}: {str(body)[:150]} {text[:150]}", flush=True)
        time.sleep(15)
    raise RuntimeError("生图失败：超过最大重试次数")


def create_video(prompt, image_url, seconds=6, max_retries=15):
    payload = {
        "model": VID_MODEL,
        "prompt": prompt,
        "seconds": str(int(seconds)),
        "size": SIZE,
        "aspect_ratio": ASPECT,
        "mode": "reference",
        "n": 1,
        "seed": 20161017,
        "images": [image_url],
    }
    for attempt in range(1, max_retries + 1):
        code, body, text = http("POST", "/v1/videos", payload)
        if code is None:
            raise RuntimeError(f"网络错误: {text}")
        if 200 <= code < 300:
            vid = body.get("video_id") or body.get("task_id") or body.get("id")
            if not vid:
                raise RuntimeError(f"创建成功但无任务ID: {body}")
            return vid
        if code == 429:
            wait_429(text, attempt)
            continue
        raise RuntimeError(f"创建 HTTP {code}: {body} {text}")
    raise RuntimeError("创建视频超过最大重试次数")


def poll(video_id, timeout=1800):
    start = time.time()
    last_poll = 0
    while time.time() - start < timeout:
        now = time.time()
        if now - last_poll < POLL_INTERVAL:
            time.sleep(POLL_INTERVAL - (now - last_poll))
        last_poll = time.time()
        path = f"/agnesapi?{urllib.parse.urlencode({'video_id': video_id, 'model_name': VID_MODEL})}"
        code, body, text = http("GET", path, timeout=60)
        if code is None:
            time.sleep(45)
            continue
        if 200 <= code < 300:
            status = str(body.get("status") or "").lower()
            if status in ("completed", "complete", "succeeded", "success", "done", "finished"):
                url = None
                md = body.get("metadata") or {}
                for k in ("url", "video_url", "download_url"):
                    if md.get(k):
                        url = md[k]; break
                if not url:
                    for k in ("url", "video_url", "download_url"):
                        if body.get(k):
                            url = body[k]; break
                if not url:
                    raise RuntimeError(f"完成但无URL: {body}")
                return url
            elif status in ("failed", "failure", "error", "cancelled", "canceled", "expired", "rejected"):
                raise RuntimeError(f"任务失败: {body}")
            print(f"  poll {video_id}: status={status}", flush=True)
            time.sleep(45)
        else:
            print(f"  poll HTTP {code}: {text[:150]}", flush=True)
            time.sleep(45)
    raise RuntimeError(f"轮询超时: {video_id}")


def download(url, out_path):
    req = urllib.request.Request(url, headers={"User-Agent": "wo-wei-stomach-regen/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(out_path, "wb") as f:
        while True:
            chunk = r.read(1 << 16)
            if not chunk:
                break
            f.write(chunk)


def main():
    data = json.load(open("production/wo-wei-stomach/shots.json", encoding="utf-8"))
    sel = [s.strip() for s in SHOTS_INPUT.split(",") if s.strip()] if SHOTS_INPUT else [s["id"] for s in data["shots"]]
    shots = [s for s in data["shots"] if s["id"] in sel]
    print(f"待处理镜头: {[s['id'] for s in shots]}", flush=True)

    os.makedirs("production/wo-wei-stomach/clips", exist_ok=True)
    os.makedirs("production/wo-wei-stomach/qa", exist_ok=True)

    failed = []
    last_create = 0
    for shot in shots:
        sid = shot["id"]
        print(f"\n=== {sid} 开始 ===", flush=True)
        try:
            # 阶段 A: 生图
            print(f"[{sid}] 生成胃参考图...", flush=True)
            ref_url = gen_reference_image(shot["ref_prompt"])
            with open(f"production/wo-wei-stomach/qa/{sid}_ref_url.txt", "w") as f:
                f.write(ref_url + "\n")

            # 速率限制
            elapsed = time.time() - last_create
            if elapsed < CREATE_INTERVAL:
                time.sleep(CREATE_INTERVAL - elapsed)

            # 阶段 B: 生视频
            print(f"[{sid}] 创建视频任务...", flush=True)
            vid = create_video(shot["prompt"], ref_url, seconds=float(shot["duration"]))
            last_create = time.time()
            print(f"[{sid}] 任务 {vid}，轮询中...", flush=True)
            url = poll(vid)
            out = f"production/wo-wei-stomach/clips/{sid}.mp4"
            download(url, out)
            sz = os.path.getsize(out)
            print(f"[{sid}] 完成 ({sz} bytes)", flush=True)
        except Exception as e:
            print(f"[{sid}] 失败: {e}", flush=True)
            with open(f"production/wo-wei-stomach/qa/{sid}.log", "w") as lf:
                lf.write(str(e) + "\n")
            failed.append(sid)

    clips = glob.glob("production/wo-wei-stomach/clips/*.mp4")
    print(f"\n=== 共 {len(clips)} 个 clips ===", flush=True)
    for c in sorted(clips):
        print(f"  {c} ({os.path.getsize(c)} bytes)", flush=True)
    if failed:
        print("::warning::失败镜头: " + ", ".join(failed), flush=True)
    if not clips:
        sys.exit(1)


if __name__ == "__main__":
    main()
