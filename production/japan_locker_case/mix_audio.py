#!/usr/bin/env python3
"""旁白 + 音效混音，并给字幕算出逐字对齐的时间。

- 每条旁白已由 make_vo.py 切掉头尾静音；在本镜窗口里前后各留一点呼吸，装不下才加速（上限 1.55 倍）。
- 供述女声加一点小房间混响，和男声旁白分开。
- 旁白说话时音效自动让位；总线用前瞻限幅器压峰，按 volumedetect 口径对准交付指标
  （平均约 -14 dB、峰值 -3～-6 dB）。全片没有音乐。
"""
from __future__ import annotations

import json
from pathlib import Path
import subprocess

import numpy as np

SR = 48_000
MAX_SPEED = 1.55
LEAD, TAIL = 0.16, 0.14          # 本镜里旁白前后至少留的秒数（装得下时）
ONSET_LAG = 0.09                 # edge-tts 的词起点比真正出声早这么多（107 处实测，中位 0.098 秒，最小 0.04）
MEAN_DB, PEAK_DB = -14.7, -3.8   # 混音目标；AAC 编码后峰值会略微上冲，所以多留一点
BLOCK = 48                       # 1 毫秒
FX_TOP_DB, FX_GAIN = -21.0, 1.35


def decode(path: Path, speed: float = 1.0) -> np.ndarray:
    af = [] if abs(speed - 1) < 1e-6 else ["-af", f"atempo={speed:.6f}"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), *af, "-ar", str(SR), "-ac", "1",
                          "-f", "f32le", "pipe:1"], check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def eq(x: np.ndarray, points: list[tuple[float, float]]) -> np.ndarray:
    """按 (频率, 分贝) 折线做零相位均衡。"""
    n = len(x) + 4096
    f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1.0)
    gain = np.interp(np.log10(f), [np.log10(p[0]) for p in points], [p[1] for p in points])
    return np.fft.irfft(np.fft.rfft(x, n) * 10 ** (gain / 20), n)[: len(x)]


def blocks(x: np.ndarray, reduce) -> np.ndarray:
    n = -(-len(x) // BLOCK)
    pad = np.zeros(n * BLOCK)
    pad[: len(x)] = x
    return reduce(pad.reshape(n, BLOCK), axis=1)


def spread(env: np.ndarray, length: int) -> np.ndarray:
    centre = (np.arange(len(env)) + .5) * BLOCK
    return np.interp(np.arange(length), centre, env)


def follow(level: np.ndarray, attack: float, release: float) -> np.ndarray:
    """一阶包络跟随（毫秒），level 每格 1 毫秒。"""
    a, r = np.exp(-1 / attack), np.exp(-1 / release)
    out, y = np.empty_like(level), float(level[0])
    for i, v in enumerate(level):
        k = a if v > y else r
        y = k * y + (1 - k) * v
        out[i] = y
    return out


def rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x ** 2)) + 1e-12)


def speech_level(x: np.ndarray) -> float:
    """只在说话的 20 毫秒格子上量 RMS，避免停顿把读数拉低。"""
    n = len(x) // 960
    e = np.sqrt((x[: n * 960].reshape(n, 960) ** 2).mean(1))
    loud = e[e > .12 * np.percentile(e, 95)]
    return float(np.sqrt(np.mean(loud ** 2)) + 1e-12)


def compress(x: np.ndarray, threshold: float, ratio: float) -> np.ndarray:
    level = np.sqrt(blocks(x ** 2, np.mean) + 1e-12)
    env = 20 * np.log10(follow(level, 4, 90) + 1e-9)
    over = np.maximum(0, env - threshold)
    return x * 10 ** (spread(-over * (1 - 1 / ratio), len(x)) / 20)


def room(x: np.ndarray, wet: float) -> np.ndarray:
    rng = np.random.default_rng(11)
    n = int(.7 * SR)
    ir = rng.standard_normal(n) * 10 ** (-3 * np.arange(n) / SR / .55)
    ir[: int(.009 * SR)] = 0
    ir = eq(ir, [(20, -30), (220, -6), (600, 0), (3500, -2), (9000, -14), (20000, -30)])
    ir /= np.sqrt(np.sum(ir ** 2))
    size = len(x) + n
    return x + wet * np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]


def limit(x: np.ndarray, ceiling: float) -> np.ndarray:
    """前瞻 5 毫秒限幅；x 为 [n, 2]。"""
    peak = blocks(np.abs(x).max(1), np.max)
    need = np.minimum(1, ceiling / np.maximum(peak, 1e-9))
    w = 5
    padded = np.pad(need, w + 1, mode="edge")
    low = np.min(np.lib.stride_tricks.sliding_window_view(padded, 2 * w + 3), axis=1)
    kernel = np.hanning(2 * w + 1)[1:-1]
    kernel /= kernel.sum()
    half = len(kernel) // 2
    smooth = np.convolve(np.pad(low, half, mode="edge"), kernel, mode="valid")
    held = smooth.copy()                         # 放手慢一点，避免低频被调制
    r = np.exp(-1 / 60)
    for i in range(1, len(held)):
        held[i] = min(held[i], 1 - (1 - held[i - 1]) * r)
    return np.clip(x * spread(held, len(x))[:, None], -ceiling, ceiling)


def phone_bass(x: np.ndarray, amount: float) -> np.ndarray:
    """手机喇叭放不出 150Hz 以下：把心跳、铁门、嗡鸣的低频削平，借它的谐波让小喇叭也听得见。"""
    low = eq(x, [(20, -20), (38, 0), (150, 0), (230, -24), (20000, -80)])
    env = spread(follow(blocks(np.abs(low), np.max), 2, 60), len(x)) + 1e-5
    drive = np.tanh(3.2 * low / env) * env
    return x + amount * eq(drive, [(20, -60), (120, -30), (210, 0), (700, -3), (1400, -18), (20000, -60)])


def lift_quiet(x: np.ndarray, top_db: float, ratio: float, most_db: float) -> np.ndarray:
    """向上压缩：把轻的环境声托起来，响的声音不动；静音处不托底噪。x 为 [n, 2]。"""
    mono = eq(x.mean(1), [(20, -40), (130, -12), (260, 0), (20000, 0)])
    level = 20 * np.log10(follow(np.sqrt(blocks(mono ** 2, np.mean)), 12, 260) + 1e-7)
    gain = np.clip((top_db - level) * (1 - 1 / ratio), 0, most_db)
    gain *= np.clip((level + 78) / 14, 0, 1)
    return x * 10 ** (spread(gain, len(x)) / 20)[:, None]


def place(target: float, raw: float) -> tuple[float, float, float]:
    """返回 (起点偏移, 加速倍数, 说话秒数)。"""
    speed = max(1.0, raw / (target - .10))
    if speed > MAX_SPEED + 1e-9:
        raise RuntimeError(f"旁白 {raw:.2f}s 装不进 {target:.1f}s（需 {speed:.2f} 倍）")
    spoken = raw / speed
    spare = target - spoken
    return min(LEAD, max(.04, spare - TAIL)) if spare < LEAD + TAIL else LEAD, speed, spoken


def build(story: dict, audio: Path, sfx: Path, out: Path, stems: Path | None = None) -> dict:
    total = int(story["target_duration"] * SR)
    voice, rows = np.zeros(total), []
    for shot in story["shots"]:
        sid, target = shot["id"], float(shot["duration"])
        meta = json.loads((audio / f"{sid}.words.json").read_text(encoding="utf-8"))
        if meta["text"] != shot["narration"]:
            raise RuntimeError(f"{sid}: 配音文字和脚本不一致，先重新配音")
        clean = decode(audio / f"{sid}.mp3")
        lead, speed, spoken = place(target, len(clean) / SR)
        x = clean if speed == 1.0 else decode(audio / f"{sid}.mp3", speed)
        if shot["voice_role"] == "woman":
            x = eq(x, [(20, -40), (90, -12), (160, 0), (400, -1), (2500, 1), (6000, 2), (12000, 0), (20000, -6)])
        else:
            x = eq(x, [(20, -40), (55, -14), (90, 1), (150, 2), (420, -2), (2200, 1), (4200, 2.5), (9000, 1.5), (20000, -4)])
        x = x * (.12 / speech_level(x))
        x = compress(x, -23, 3.2)
        x = x * (.16 / speech_level(x))
        if shot["voice_role"] == "woman":
            x = room(np.concatenate([x, np.zeros(int(.45 * SR))]), .30)
        i = int(round((shot["start"] + lead) * SR))
        end = min(total, int((shot["start"] + target) * SR) if shot["voice_role"] != "woman" else total)
        x = x[: end - i]
        voice[i:i + len(x)] += x
        words = [{"w": w["w"], "t": round(shot["start"] + lead + (w["t"] + ONSET_LAG) / speed, 3),
                  "e": round(shot["start"] + lead + (w["t"] + w["d"]) / speed, 3)} for w in meta["words"]]
        rows.append({"id": sid, "start": shot["start"], "end": shot["start"] + target, "lead": round(lead, 3),
                     "atempo": round(speed, 4), "spoken": round(spoken, 3), "voice_id": meta["voice_id"], "words": words})

    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(sfx), "-ar", str(SR), "-ac", "2", "-f", "f32le", "pipe:1"],
                         check=True, stdout=subprocess.PIPE).stdout
    fx = np.frombuffer(raw, np.float32).reshape(-1, 2)[:total].astype(np.float64)
    fx = np.vstack([fx, np.zeros((total - len(fx), 2))])
    fx = np.stack([phone_bass(eq(fx[:, c], [(20, -14), (45, -2), (90, 0), (20000, 0)]), .55) for c in (0, 1)], 1)
    fx = lift_quiet(fx, FX_TOP_DB, 1.9, 11)
    talk = np.clip(follow(np.sqrt(blocks(voice ** 2, np.mean)), 25, 260) / .10, 0, 1)
    fx *= (FX_GAIN * (1 - .45 * spread(talk, total)))[:, None]

    bus = fx + voice[:, None]
    ceiling, gain = 10 ** (PEAK_DB / 20), 1.0
    for _ in range(8):
        done = limit(np.tanh(bus * gain * .82) / .82, ceiling)
        got = 20 * np.log10(rms(done))
        if abs(got - MEAN_DB) < .05:
            break
        gain *= 10 ** ((MEAN_DB - got) / 20)
    pcm = (done * 32767).round().astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "pipe:0",
                    "-c:a", "pcm_s16le", str(out)], input=pcm, check=True)
    if stems:                                    # 只给调试用：按成片增益分开存旁白和音效
        np.savez(stems, voice=(voice * gain).astype(np.float32), fx=(fx.mean(1) * gain).astype(np.float32),
                 mix=done.mean(1).astype(np.float32))
    quiet = np.repeat(talk < .30, BLOCK)[:total]
    db = lambda v: round(20 * np.log10(v), 2)
    stats = {"mean_db": db(rms(done)), "peak_db": db(np.abs(done).max()), "bus_gain_db": round(20 * np.log10(gain), 2),
             "voice_speech_db": db(speech_level(voice) * gain),
             "sfx_under_voice_db": db(rms(fx[: len(quiet)][~quiet]) * gain), "sfx_in_pauses_db": db(rms(fx[: len(quiet)][quiet]) * gain),
             "talk_ratio": round(float((~quiet).mean()), 3), "max_atempo": max(r["atempo"] for r in rows)}
    return {"rows": rows, "stats": stats}


def encode_aac(mix: Path, out: Path, seconds: float, peak_db: float = -3.35) -> dict:
    """编成 AAC，并保证解码后的峰值不超标。

    ffmpeg 自带的 AAC 编码器会在个别帧上冲出 1～2 dB 的尖刺。TNS/PNS/强度立体声关掉后只剩零星几处；
    剩下的按解码结果定位，在那 40 毫秒里把原声压低一点再编，直到达标。不动整体响度。
    """
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mix), "-t", str(seconds), "-ar", str(SR), "-ac", "2",
                          "-f", "f32le", "pipe:1"], check=True, stdout=subprocess.PIPE).stdout
    pcm = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    gain, top = np.ones(-(-len(pcm) // BLOCK) + 1), 10 ** (peak_db / 20)
    for attempt in range(1, 13):
        data = (np.clip(pcm * spread(gain, len(pcm))[:, None], -1, 1) * 32767).round().astype("<i2").tobytes()
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "pipe:0",
                        "-c:a", "aac", "-b:a", "256k", "-aac_tns", "0", "-aac_pns", "0", "-aac_is", "0", str(out)],
                       input=data, check=True)
        back = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out), "-ar", str(SR), "-ac", "2", "-f", "f32le", "pipe:1"],
                              check=True, stdout=subprocess.PIPE).stdout
        level = blocks(np.abs(np.frombuffer(back, np.float32).reshape(-1, 2)).max(1).astype(np.float64), np.max)
        hot = np.flatnonzero(level > top)
        peak = 20 * np.log10(level.max())
        if not len(hot):
            return {"aac_passes": attempt, "aac_peak_db": round(float(peak), 2)}
        for i in hot:
            if i >= len(gain):
                continue
            w = np.arange(max(0, i - 20), min(len(gain), i + 21))
            dip = 1 - (1 - .97 * top / level[i]) * (.5 + .5 * np.cos(np.pi * (w - i) / 21))
            gain[w] = np.minimum(gain[w], gain[w] * dip)
    raise RuntimeError(f"AAC 峰值压不下来：{peak:.2f} dB")


if __name__ == "__main__":
    import sys
    here = Path(__file__).resolve().parent
    info = build(json.loads((here / "story.json").read_text(encoding="utf-8")), here / "audio", Path(sys.argv[1]), Path(sys.argv[2]))
    print(json.dumps(info["stats"], ensure_ascii=False))
    print(encode_aac(Path(sys.argv[2]), Path(sys.argv[2]).with_suffix(".m4a"), 180))
