# -*- coding: utf-8 -*-
"""云端（GitHub Actions runner）生成静冈法拍房案 30 段 Agnes 动画视频片段。
- 走默认 .com 端点（云端可达，队列畅通）；本机 .cn 端点队列持续满
- 复用 production/agnes_video.py 的 legacy payload（text mode）
- 密钥从 AGNES_API_KEY 环境变量读取，绝不打印、不落盘
- 断点续传：已存在的 clip_NN.mp4 跳过
"""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
AGNES = os.path.join(HERE, "agnes_video.py")
CLIPS = os.path.join(HERE, "clips")
os.makedirs(CLIPS, exist_ok=True)

with open(os.path.join(HERE, "prompts_en.json"), encoding="utf-8") as f:
    PROMPTS = json.load(f)


def valid(path):
    return os.path.isfile(path) and os.path.getsize(path) > 20000


def gen_one(sid):
    out = os.path.join(CLIPS, f"clip_{sid:02d}.mp4")
    if valid(out):
        print(f"[cloud {sid:02d}] exists, skip", flush=True)
        return True
    prompt = PROMPTS[sid - 1]
    cmd = [sys.executable, AGNES,
           "--prompt", prompt, "--seconds", "6", "--aspect", "16:9",
           "--resolution", "720p", "--model", "agnes-video-2.5-flash",
           "--legacy", "--output", out, "--retry-delay", "8",
           "--timeout", "1800", "--poll-interval", "6"]
    env = dict(os.environ)
    env.pop("AGNES_BASE_URL", None)  # 用默认 .com 端点
    r = subprocess.run(cmd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=env)
    if r.returncode == 0 and valid(out):
        print(f"[cloud {sid:02d}] OK {os.path.getsize(out)} bytes", flush=True)
        return True
    tail = (r.stderr or "")[-300:].replace("\n", " | ")
    print(f"[cloud {sid:02d}] FAILED: {tail}", flush=True)
    return False


def main():
    args = sys.argv[1:]
    canary = "canary" in args
    only = [int(a) for a in args if a.isdigit()]
    targets = only or list(range(1, 31))
    if canary:
        targets = [1]
    print(f"[cloud] targets {len(targets)}: {targets}", flush=True)
    ok = 0
    for sid in targets:
        if gen_one(sid):
            ok += 1
            time.sleep(1)
        else:
            time.sleep(10)
    print(f"[cloud] done {ok}/{len(targets)}", flush=True)
    return 0 if ok == len(targets) else 1


if __name__ == "__main__":
    raise SystemExit(main())
