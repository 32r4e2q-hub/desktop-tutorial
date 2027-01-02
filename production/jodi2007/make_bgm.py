#!/usr/bin/env python3
"""第56期原创程序化背景音乐（CI 内执行，零第三方版权，纯标准库）。

设计目标（抖音精选「感染力」＋完播率）：
  - D 小调低音悬疑氛围，六章各有和声推进，30/60/90/120/150 秒处有转场渐强；
  - 72 BPM 低频心跳脉冲从 30 秒进入，90–120 秒证据揭晓段最紧，150 秒后收束为余韵；
  - 全部能量集中在 40–1200 Hz，避开人声 1–4 kHz 清晰度区间，保障逐字听检 CER；
  - 依据 story.json 与 audio/manifest.json 的逐镜旁白实际时长，自动生成闪避包络：
    解说期间压低，镜头间隙与转场微抬，片尾渐弱；
  - 输出 24 kHz / 16-bit 立体声 WAV，由 film_finish.py 重采样至 48 kHz 并混入母版。

    python3 production/jodi2007/make_bgm.py --output work/jodi2007/bgm.wav
"""
from __future__ import annotations

import argparse
import json
import math
import struct
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RATE = 24_000
DURATION = 180.0
TABLE_SIZE = 4096
TWO_PI = 2.0 * math.pi

SIN = [math.sin(TWO_PI * i / TABLE_SIZE) for i in range(TABLE_SIZE)]


def sine(phase: float) -> float:
    """快速查表正弦，phase 为弧度。"""
    idx = (phase * (TABLE_SIZE / TWO_PI)) % TABLE_SIZE
    i = int(idx)
    frac = idx - i
    return SIN[i] + (SIN[(i + 1) % TABLE_SIZE] - SIN[i]) * frac


# 六章和声：根音、三/四度、五度、上方色彩音（Hz），均为 D 小调体系
CHAPTERS = [
    (0.0, 30.0, 73.42, 174.61, 110.00, 220.00),   # Dm
    (30.0, 60.0, 58.27, 146.83, 87.31, 174.61),   # Bb
    (60.0, 90.0, 49.00, 116.54, 73.42, 146.83),   # Gm
    (90.0, 120.0, 55.00, 146.83, 82.41, 164.81),  # Asus4
    (120.0, 150.0, 73.42, 103.83, 110.00, 220.00),  # Dm + b5 张力
    (150.0, 180.0, 87.31, 130.81, 174.61, 220.00),  # F / Dm 收束
]

TRANSITIONS = (0.0, 30.0, 60.0, 90.0, 120.0, 150.0)


def chord_at(t: float):
    for lo, hi, r, third, fifth, color in CHAPTERS:
        if lo <= t < hi:
            return r, third, fifth, color
    return CHAPTERS[-1][2:]


def speech_spans() -> list[tuple[float, float]]:
    """从旁白清单求每镜真实发声区间，用于自动闪避。"""
    story = json.loads((HERE / "story.json").read_text(encoding="utf-8"))
    manifest_path = HERE / "audio" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}
    rows = {r.get("id"): r for r in manifest.get("clips", [])}
    spans = []
    for shot in story["shots"]:
        sid = shot["id"]
        start = float(shot["start"])
        end = start + float(shot["duration"])
        row = rows.get(sid)
        if row:
            dur = float(row.get("source_duration", 0.0)) / max(1.0, float(row.get("atempo", 1.0)))
            spans.append((start, min(end, start + dur)))
        else:
            spans.append((start, end))
    return spans


def duck_envelope(spans: list[tuple[float, float]], step: float = 0.01) -> list[float]:
    """10ms 分辨率的闪避包络：0.24（解说中） / 0.60（间隙），余弦平滑。"""
    n = int(round(DURATION / step))
    raw = [0.60] * n
    for a, b in spans:
        lo = max(0, int(math.floor(a / step)) - 8)
        hi = min(n, int(math.ceil(b / step)) + 8)
        for i in range(lo, hi):
            raw[i] = 0.24
    # 首尾淡入淡出
    for i in range(n):
        t = i * step
        if t < 1.2:
            raw[i] *= 0.25 + 0.75 * (t / 1.2)
        if t > 171.0:
            raw[i] *= max(0.0, (179.6 - t) / 8.6)
    # 余弦平滑（约 0.16s 窗口），避免音量台阶
    radius = 8
    out = []
    weights = [0.5 - 0.5 * math.cos(math.pi * (k + radius) / (2 * radius + 1)) for k in range(-radius, radius + 1)]
    wsum = sum(weights)
    for i in range(n):
        acc = 0.0
        for k, w in enumerate(weights, start=-radius):
            j = min(n - 1, max(0, i + k))
            acc += raw[j] * w
        out.append(acc / wsum)
    return out


def build_wav(output: Path) -> dict:
    spans = speech_spans()
    env = duck_envelope(spans)
    step = DURATION / len(env)
    total = int(round(DURATION * RATE))
    pulse_period = 60.0 / 72.0  # 72 BPM

    # 第一遍：生成未归一化的立体声浮点样本
    left = [0.0] * total
    right = [0.0] * total
    lp_noise_l = lp_noise_r = 0.0
    seed = 20070105
    phase_drone_l = phase_drone_r = 0.0
    phase_third = phase_fifth = phase_color = phase_sub = 0.0

    for i in range(total):
        t = i / RATE
        root, third, fifth, color = chord_at(t)
        e = env[min(len(env) - 1, int(t / step))]

        # 1) 深低音持续层：根音 + 轻微失谐，左右声道微宽
        f_l = root
        f_r = root * 1.0016
        phase_drone_l += TWO_PI * f_l / RATE
        phase_drone_r += TWO_PI * f_r / RATE
        drone_l = sine(phase_drone_l) + 0.16 * sine(phase_drone_l * 2.0)
        drone_r = sine(phase_drone_r) + 0.16 * sine(phase_drone_r * 2.0)

        # 2) 三声部和声铺底：慢速呼吸，避免抢人声
        phase_third += TWO_PI * third / RATE
        phase_fifth += TWO_PI * fifth / RATE
        phase_color += TWO_PI * color / RATE
        breath = 0.72 + 0.28 * sine(TWO_PI * 0.075 * t)
        pad = (0.30 * sine(phase_third) + 0.24 * sine(phase_fifth) +
               0.12 * sine(phase_color) * (0.5 + 0.5 * sine(TWO_PI * 0.11 * t))) * breath

        # 3) 72 BPM 心跳脉冲：30–150s，按章节递强
        pulse = 0.0
        if 30.0 <= t < 150.0:
            pos = t % pulse_period
            if pos < 0.28:
                if t < 60.0:
                    strength = 0.30
                elif t < 90.0:
                    strength = 0.42
                elif t < 120.0:
                    strength = 0.58
                else:
                    strength = 0.44
                env_p = (1.0 - pos / 0.28) ** 2.2
                phase_sub += TWO_PI * 58.0 / RATE
                pulse = strength * env_p * sine(phase_sub)

        # 4) 调查段极轻的高频钟摆点（1.15kHz，60–150s，只作节奏暗示）
        tick = 0.0
        if 60.0 <= t < 150.0:
            pos = (t + pulse_period * 0.5) % pulse_period
            if pos < 0.035:
                tick = 0.035 * (1.0 - pos / 0.035) * sine(TWO_PI * 1150.0 * pos)

        # 5) 章节转场渐强：1.4s 低五度上扬
        swell = 0.0
        for start in TRANSITIONS:
            dt = t - start
            if 0.0 <= dt < 1.4:
                rise = dt / 1.4
                swell += 0.20 * math.sin(math.pi * rise) * sine(phase_drone_l * 1.5)
                break

        # 6) 磁带底噪（确定性 LCG + 一阶低通，≤400Hz）
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        white = (seed / 0x3FFFFFFF) - 1.0
        lp_noise_l += 0.018 * (white - lp_noise_l)
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        white_r = (seed / 0x3FFFFFFF) - 1.0
        lp_noise_r += 0.018 * (white_r - lp_noise_r)

        base_l = 0.36 * drone_l + 0.34 * pad + pulse + swell + tick + 0.20 * lp_noise_l
        base_r = 0.36 * drone_r + 0.34 * pad + pulse + swell + tick + 0.20 * lp_noise_r
        left[i] = base_l * e
        right[i] = base_r * e

    # 归一化到目标 RMS -33 dBFS，保证混音后仍明显低于旁白
    rms = math.sqrt(sum(x * x for x in left) / total)
    target_rms = 10 ** (-33.0 / 20.0)
    scale = target_rms / max(rms, 1e-9)
    peak = max(max(abs(x) for x in left), max(abs(x) for x in right)) * scale
    if peak > 0.35:
        scale *= 0.35 / peak

    output.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(RATE)
        buf = bytearray()
        for i in range(total):
            l = max(-32767, min(32767, int(left[i] * scale * 32767)))
            r = max(-32767, min(32767, int(right[i] * scale * 32767)))
            buf += struct.pack("<hh", l, r)
            if len(buf) >= 1 << 20:
                wf.writeframesraw(bytes(buf))
                buf.clear()
        if buf:
            wf.writeframesraw(bytes(buf))

    report = {
        "status": "BGM_GENERATED",
        "policy": "original procedural D-minor suspense score; no third-party copyright audio; "
                  "auto-ducked under narration; resampled to 48kHz and mixed in film_finish.py",
        "sample_rate": RATE,
        "channels": 2,
        "duration_seconds": DURATION,
        "target_rms_dbfs": -33.0,
        "peak_after_scale": round(peak, 5),
        "duck_gain_speech": 0.24,
        "duck_gain_gap": 0.60,
        "speech_spans": len(spans),
        "file": str(output.relative_to(ROOT)) if output.is_relative_to(ROOT) else str(output),
    }
    qa_dir = HERE / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)
    (qa_dir / "bgm-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"BGM_OK {output} ({output.stat().st_size}B) rms={20*math.log10(max(rms*scale,1e-9)):.1f}dBFS "
          f"speech_spans={len(spans)}", flush=True)
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate original ducked suspense BGM for episode 56")
    ap.add_argument("--output", default=str(ROOT / "work" / "jodi2007" / "bgm.wav"))
    args = ap.parse_args()
    build_wav(Path(args.output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
