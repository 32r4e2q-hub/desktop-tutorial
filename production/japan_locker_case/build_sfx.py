#!/usr/bin/env python3
"""《藏在储物柜里的人》音效轨：全部由代码合成，没有采样素材，也没有音乐。

整条 180 秒一次合成（不再逐镜切断），铁门的回响可以跨过剪辑点。
结构上的听觉记号：每打开一扇门，都是同一记铁门声。

    python3 build_sfx.py --output work/japan_locker_case/edit/sfx
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 48_000
TOTAL = 180.0
SEED = 20261222
# S29 三盏灯亮、S30 三盏灯灭的时刻（秒，相对本镜；顺序：左、中、右）。render.py 按同一组数打光。
LAMPS_ON = (2.2, 3.95, 5.42)      # 跟着旁白「一个…一个…一个…」
LAMPS_OFF = (4.8, 4.25, 3.7)      # 提问说完才开始灭，片名压在黑场上


# ------------------------------------------------------------------ 基础件
def band(rng, n: int, lo: float, hi: float) -> np.ndarray:
    """带限噪声，RMS 归一。"""
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    shape = 1 / (1 + (np.maximum(f, 1e-3) / hi) ** 6) * (1 - 1 / (1 + (np.maximum(f, 1e-3) / lo) ** 4))
    x = np.fft.irfft(spec * shape, n)
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-9)


def secs(d: float) -> int:
    return max(2, int(round(d * SR)))


def decay(n: int, t60: float) -> np.ndarray:
    return 10 ** (-3 * np.arange(n) / SR / t60)


def modal(rng, freqs, amps, t60s, dur: float) -> np.ndarray:
    """金属/木头的共振：一组各自衰减的正弦。"""
    n = secs(dur)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f, a, d in zip(freqs, amps, t60s):
        out += a * np.sin(2 * np.pi * f * (1 + rng.uniform(-.004, .004)) * t + rng.uniform(0, 6.28)) * decay(n, d)
    out[:24] *= np.linspace(0, 1, 24)
    return out


def swell(n: int, attack: float = .35, release: float = .35) -> np.ndarray:
    e = np.ones(n)
    a, r = max(1, int(n * attack)), max(1, int(n * release))
    e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    e[-r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return e


def wobble(rng, n: int, rate: float, depth: float) -> np.ndarray:
    k = max(4, int(n / SR * rate) + 3)
    pts = 1 - depth * rng.random(k)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), pts)


def thump(f0: float, f1: float, dur: float, t60: float) -> np.ndarray:
    n = secs(dur)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 22)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * decay(n, t60)
    x[:48] *= np.linspace(0, 1, 48)
    return np.tanh(2.2 * x) * .8      # 轻微削波给手机喇叭听得见的泛音


class Track:
    def __init__(self) -> None:
        self.dry = np.zeros((secs(TOTAL) + SR * 5, 2))
        self.wet = np.zeros_like(self.dry)
        self.rng = np.random.default_rng(SEED)

    def put(self, t: float, x: np.ndarray, gain: float, pan: float = 0.0, room: float = 0.0) -> None:
        i = max(0, int(t * SR))
        x = x[: len(self.dry) - i]
        lr = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * np.sqrt(2)
        st = x[:, None] * lr * gain
        self.dry[i:i + len(x)] += st
        if room:
            self.wet[i:i + len(x)] += st * room

    def bed(self, t0: float, t1: float, lo: float, hi: float, gain: float, depth: float = .35,
            rate: float = .6, edge: float = .25) -> None:
        n = secs(t1 - t0)
        for pan in (-.8, .8):          # 左右各一条不相关的噪声，才有空间感
            x = band(self.rng, n, lo, hi) * wobble(self.rng, n, rate, depth)
            e = min(int(edge * SR), n // 2)
            x[:e] *= np.linspace(0, 1, e)
            x[-e:] *= np.linspace(1, 0, e)
            self.put(t0, x, gain * .7, pan)

    def render(self) -> np.ndarray:
        n = secs(2.4)
        ir = np.stack([band(self.rng, n, 90, 5200) * decay(n, 2.1) for _ in range(2)], 1)
        ir[: int(.012 * SR)] = 0
        ir /= np.sqrt((ir ** 2).sum(0))
        size = len(self.wet) + n
        rev = np.fft.irfft(np.fft.rfft(self.wet, size, axis=0) * np.fft.rfft(ir, size, axis=0), size, axis=0)
        out = (self.dry + rev[: len(self.dry)])[: secs(TOTAL)]
        tail = SR // 2
        out[-tail:] *= np.linspace(1, 0, tail)[:, None]
        return out


# ------------------------------------------------------------------ 声音
def drone(k: Track, t0: float, t1: float, g: float = 1.0) -> None:
    """低频嗡鸣：几个靠得很近的低音互相拍频，不成调。"""
    n = secs(t1 - t0)
    t = np.arange(n) / SR
    for pan, fs in ((-.4, (47.3, 71.2, 143.0)), (.4, (48.1, 72.6, 145.1))):
        x = sum(a * np.sin(2 * np.pi * f * t + k.rng.uniform(0, 6)) for f, a in zip(fs, (1, .6, .28)))
        k.put(t0, x * wobble(k.rng, n, .5, .45) * swell(n, .25, .3), .020 * g, pan)
    k.bed(t0, t1, 110, 420, .0045 * g, .5, .4, .8)


def slam(k: Track, t: float, g: float = 1.0) -> None:
    """铁门声：三扇门共用的记号。"""
    r = k.rng
    k.put(t, thump(120, 46, .8, .55), .34 * g, 0, .35)
    k.put(t, band(r, secs(.25), 120, 1500) * decay(secs(.25), .16), .055 * g, 0, .8)
    k.put(t, modal(r, (166, 288, 433, 641, 907, 1343, 2110), (.9, .8, .7, .5, .4, .28, .15),
                   (1.1, .9, .8, .6, .5, .35, .22), 1.3), .055 * g, 0, 1.0)
    k.put(t + .11, modal(r, (520, 1190, 2380), (.6, .5, .3), (.12, .09, .06), .2), .05 * g, .1, .6)


def soft_close(k: Track, t: float, g: float = 1.0, pan: float = 0.0) -> None:
    r = k.rng
    k.put(t, thump(95, 55, .35, .22), .16 * g, pan, .3)
    k.put(t, modal(r, (232, 407, 655, 1120), (.8, .6, .4, .3), (.35, .3, .2, .12), .5), .035 * g, pan, .7)
    k.put(t + .07, modal(r, (1480, 2950, 4100), (.6, .4, .3), (.05, .04, .03), .1), .05 * g, pan, .3)


def creak(k: Track, t: float, dur: float, g: float = 1.0, f0: float = 34, f1: float = 78, pan: float = 0.0) -> None:
    """生锈铰链：一粘一滑的脉冲串打在几个共振峰上。"""
    r = k.rng
    n = secs(dur)
    pulse = np.zeros(n)
    at = 0.0
    while at < dur - .02:
        u = at / dur
        rate = (f0 + (f1 - f0) * u) * r.uniform(.78, 1.25)
        pulse[int(at * SR)] = r.uniform(.4, 1.0)
        at += 1 / rate
    body = np.zeros(n)
    for f, a, d in ((410, .9, .05), (770, 1, .045), (1240, .8, .035), (1980, .5, .025), (3050, .3, .018)):
        m = secs(.09)
        ring = np.sin(2 * np.pi * f * np.arange(m) / SR) * decay(m, d)
        size = n + m
        body += a * np.fft.irfft(np.fft.rfft(pulse, size) * np.fft.rfft(ring, size), size)[:n]
    k.put(t, body * wobble(r, n, 7, .85) * swell(n, .2, .3), .034 * g, pan, .6)


def coin(k: Track, t: float, g: float = 1.0, pan: float = .1) -> None:
    r = k.rng
    k.put(t - .16, band(r, secs(.15), 3200, 9000) * swell(secs(.15), .7, .2), .010 * g, pan, .1)
    for dt, a in ((0, 1), (.075, .62), (.165, .48), (.225, .3), (.262, .2)):
        k.put(t + dt, modal(r, (2640, 4130, 5940, 7430, 9660), (.7, 1, .8, .5, .3), (.30, .26, .2, .14, .09), .4),
              .075 * a * g, pan, .35)
    k.put(t + .43, modal(r, (285, 540, 960, 1720), (1, .8, .6, .4), (.09, .07, .05, .04), .16), .15 * g, pan, .4)
    k.put(t + .43, thump(140, 80, .12, .08), .12 * g, pan, .2)


def heartbeat(k: Track, t: float, g: float = 1.0) -> None:
    k.put(t, thump(96, 52, .2, .13), .30 * g)
    k.put(t + .27, thump(84, 48, .17, .10), .20 * g)


def steps(k: Track, t: float, count: int, gap: float = .52, g: float = 1.0, pan0: float = 0., pan1: float = 0.,
          fade: float = 1.0, room: float = .5) -> None:
    r = k.rng
    for i in range(count):
        u = i / max(1, count - 1)
        a = g * (1 + (fade - 1) * u) * r.uniform(.85, 1.1)
        at, pan = t + i * gap * r.uniform(.96, 1.04), pan0 + (pan1 - pan0) * u
        k.put(at, thump(170, 92, .09, .06), .085 * a, pan, room)
        k.put(at + .008, band(r, secs(.045), 1300, 5200) * decay(secs(.045), .04), .020 * a, pan, room)


def rain(k: Track, t0: float, t1: float, g: float = 1.0) -> None:
    k.bed(t0, t1, 1100, 8500, .010 * g, .3, 1.2, .4)
    k.bed(t0, t1, 300, 1100, .0045 * g, .3, .8, .4)
    r = k.rng
    for _ in range(int((t1 - t0) * 16)):
        f = r.uniform(1800, 5200)
        k.put(r.uniform(t0, t1 - .05), modal(r, (f, f * 1.7), (1, .4), (.03, .02), .05), .010 * g * r.uniform(.3, 1), r.uniform(-.9, .9), .2)


def train(k: Track, t: float, dur: float, g: float = 1.0, pan0: float = -.8, pan1: float = .8) -> None:
    r = k.rng
    n = secs(dur)
    e = np.sin(np.linspace(0, np.pi, n)) ** 1.6
    k.put(t, band(r, n, 45, 420) * e, .042 * g, 0, .35)
    k.put(t, band(r, n, 700, 3200) * e, .009 * g, 0, .3)
    at = .25
    while at < dur - .3:
        u = at / dur
        a = np.sin(np.pi * u) ** 1.6
        for off in (0, .115):
            k.put(t + at + off, thump(210, 120, .08, .05), .10 * a * g, pan0 + (pan1 - pan0) * u, .4)
        at += .47


def crowd(k: Track, t0: float, t1: float, g: float = 1.0) -> None:
    r = k.rng
    n = secs(t1 - t0)
    for _ in range(12):
        x = band(r, n, 260, 900) + .5 * band(r, n, 1000, 2300)
        gate = np.clip(wobble(r, n, r.uniform(5, 8), 1.0) * 1.7 - .75, 0, 1)
        k.put(t0, x * gate * swell(n, .08, .08), .0036 * g, r.uniform(-1, 1), 1.0)
    for _ in range(int((t1 - t0) * 3.2)):
        steps(k, r.uniform(t0, t1 - .2), 1, g=.25 * g, pan0=r.uniform(-1, 1), room=1.0)


def hum(k: Track, t0: float, t1: float, g: float = 1.0) -> None:
    """日光灯：关东 50Hz 市电的 100Hz 嗡声。"""
    n = secs(t1 - t0)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((100, 1), (200, .55), (300, .35), (500, .22), (1100, .08)))
    k.put(t0, x * swell(n, .08, .08), .0060 * g)


def flicker(k: Track, t: float, g: float = 1.0) -> None:
    for dt, d in ((0, .05), (.09, .03), (.17, .11)):
        n = secs(d)
        x = np.sign(np.sin(2 * np.pi * 100 * np.arange(n) / SR)) * .5 + .4 * band(k.rng, n, 2000, 7000)
        k.put(t + dt, x * swell(n, .1, .3), .020 * g, .1, .4)


def drag(k: Track, t: float, dur: float, g: float = 1.0) -> None:
    r = k.rng
    n = secs(dur)
    k.put(t, band(r, n, 140, 1300) * wobble(r, n, 24, .8) * swell(n, .15, .2), .034 * g, -.1, .5)
    k.put(t, band(r, n, 2000, 4600) * wobble(r, n, 31, .95) * swell(n, .2, .3), .009 * g, -.1, .5)
    k.put(t + dur - .06, thump(130, 58, .4, .25), .30 * g, 0, .5)
    k.put(t + dur - .06, band(r, secs(.12), 200, 1700) * decay(secs(.12), .1), .045 * g, 0, .5)


def latch(k: Track, t: float, g: float = 1.0, pan: float = 0.) -> None:
    r = k.rng
    k.put(t, modal(r, (1760, 3270, 5100, 760), (1, .8, .5, .5), (.10, .08, .05, .07), .16), .13 * g, pan, .45)
    k.put(t, band(r, secs(.02), 1500, 9000) * decay(secs(.02), .02), .06 * g, pan, .3)


def gasp(k: Track, t: float, g: float = 1.0) -> None:
    n = secs(.55)
    x = band(k.rng, n, 900, 2600) + .7 * band(k.rng, n, 2800, 6200)
    k.put(t, x * np.linspace(0, 1, n) ** 1.8 * swell(n, .05, .12), .026 * g, 0, .3)


def clock(k: Track, t0: float, t1: float, g: float = 1.0) -> None:
    for i, at in enumerate(np.arange(t0, t1, 1.0)):
        fs = (2210, 3420, 5200) if i % 2 == 0 else (1840, 2960, 4700)
        k.put(at, modal(k.rng, fs, (1, .6, .3), (.035, .03, .02), .06), .045 * g, -.35, .5)


def cloth(k: Track, t: float, dur: float = .45, g: float = 1.0) -> None:
    n = secs(dur)
    k.put(t, band(k.rng, n, 1600, 6500) * wobble(k.rng, n, 14, .8) * swell(n, .4, .5), .011 * g, 0, .2)


def pachinko(k: Track, t0: float, t1: float, g: float = 1.0) -> None:
    r = k.rng
    k.bed(t0, t1, 500, 6500, .006 * g, .4, 3, .2)
    for _ in range(int((t1 - t0) * 75)):
        f = r.uniform(3400, 8200)
        k.put(r.uniform(t0, t1 - .05), modal(r, (f, f * 1.43), (1, .5), (.028, .02), .045),
              .030 * g * r.uniform(.15, 1), r.uniform(-1, 1), .4)


def static(k: Track, t0: float, t1: float, g: float = 1.0) -> None:
    n = secs(t1 - t0)
    k.put(t0, band(k.rng, n, 1400, 11000) * wobble(k.rng, n, 18, .5) * swell(n, .05, .05), .015 * g, 0, .1)


def screen_off(k: Track, t: float, g: float = 1.0, pan: float = 0.) -> None:
    n = secs(.09)
    f = np.geomspace(7800, 260, n)
    k.put(t, np.sin(2 * np.pi * np.cumsum(f) / SR) * decay(n, .09), .030 * g, pan, .3)
    k.put(t, thump(150, 70, .15, .1), .12 * g, pan, .4)


def wind(k: Track, t0: float, t1: float, g: float = 1.0) -> None:
    k.bed(t0, t1, 160, 820, .012 * g, .75, .7, .6)
    k.bed(t0, t1, 2200, 6000, .0024 * g, .9, 1.6, .5)


def leaves(k: Track, t0: float, t1: float, g: float = 1.0) -> None:
    r = k.rng
    for _ in range(int((t1 - t0) * 13)):
        n = secs(r.uniform(.01, .04))
        k.put(r.uniform(t0, t1 - .05), band(r, n, 2400, 8000) * decay(n, .03), .012 * g * r.uniform(.2, 1), r.uniform(-.9, .9), .15)


def bell(k: Track, t: float, g: float = 1.0, pan: float = .5) -> None:
    for dt in (0, .13):
        k.put(t + dt, modal(k.rng, (2350, 2381, 4720, 6930), (1, .8, .4, .2), (1.0, .9, .5, .3), 1.1), .022 * g, pan, .8)


def bucket(k: Track, t: float, g: float = 1.0) -> None:
    k.put(t, modal(k.rng, (516, 1132, 1764, 2890), (1, .7, .5, .3), (.25, .18, .12, .08), .35), .045 * g, .2, .6)
    k.put(t + .19, modal(k.rng, (498, 1090, 1810), (1, .6, .4), (.2, .15, .1), .3), .028 * g, .2, .6)


def pour(k: Track, t: float, dur: float, g: float = 1.0) -> None:
    r = k.rng
    n = secs(dur)
    k.put(t, band(r, n, 600, 3400) * wobble(r, n, 17, .8) * swell(n, .1, .15), .015 * g, -.1, .3)
    for at in np.arange(0, dur - .06, .045):
        f = 480 + 620 * at / dur + r.uniform(-90, 90)
        k.put(t + at, modal(r, (f,), (1,), (.05,), .06), .018 * g * r.uniform(.3, 1), -.1, .3)


def lamp(k: Track, t: float, on: bool = True, g: float = 1.0, pan: float = 0.) -> None:
    r = k.rng
    k.put(t, thump(118, 50, .45, .32), .30 * g, pan, .7)
    k.put(t, modal(r, (840, 1650, 3100), (1, .6, .4), (.05, .04, .03), .1), .07 * g, pan, .7)
    if on:
        hum(k, t + .05, t + 1.6, 1.2 * g)


def boom(k: Track, t: float, g: float = 1.0) -> None:
    """揭示用的一记低沉下坠。"""
    k.put(t, thump(74, 31, 1.5, 1.1), .42 * g, 0, .35)
    k.put(t, band(k.rng, secs(.6), 60, 260) * decay(secs(.6), .5), .05 * g, 0, .5)


def keys(k: Track, t: float, g: float = 1.0) -> None:
    r = k.rng
    for dt in (0, .06, .1, .19, .25):
        f = r.uniform(3100, 5200)
        k.put(t + dt * r.uniform(.8, 1.2), modal(r, (f, f * 1.52, f * 2.1), (1, .7, .4), (.12, .09, .06), .16), .030 * g, -.4, .3)


def ventilation(k: Track, t0: float, t1: float, g: float = 1.0) -> None:
    k.bed(t0, t1, 70, 360, .010 * g, .25, .5, .4)


# ------------------------------------------------------------------ 逐镜编排（秒数相对本镜开头）
def score(k: Track, s: dict[str, float]) -> None:
    a = s["S01"]
    drone(k, a, a + 6.4, 1.1); [heartbeat(k, a + x, .95) for x in (.15, 1.35, 2.5, 3.6)]
    creak(k, a + 2.6, 2.3, .8, 26, 52); soft_close(k, a + 5.45, 1.2)
    a = s["S02"]
    hum(k, a, a + 6, .7); coin(k, a + 1.15, 1.15); heartbeat(k, a + 4.55, .6); heartbeat(k, a + 5.45, .6)
    a = s["S03"]
    crowd(k, a, a + 6.1, 1.0); steps(k, a + .3, 9, .55, .7, .1, .8, .25); creak(k, a + 2.9, 1.7, .75, 30, 60, -.4)
    a = s["S04"]
    drone(k, a, a + 6.2, .9); creak(k, a + .35, 3.4, 1.5, 24, 82); boom(k, a + 3.75, .7); wind(k, a + 2.5, a + 6.2, .7)

    a = s["S05"]
    slam(k, a + .02, 1.0); rain(k, a + .1, a + 13.2, 1.0); train(k, a + 2.6, 3.9, 1.0)
    a = s["S06"]
    coin(k, a + .9, 1.0, .25); steps(k, a + 3.1, 3, .6, .35, -.8, -.5); hum(k, a, a + 6, .5)
    a = s["S07"]
    rain(k, a, a + 6, .45); steps(k, a + .4, 3, .4, .5, .4, .5); slam(k, a + 2.75, .75); keys(k, a + 3.55, 1.0); clock(k, a + 4.3, a + 6, .7)
    a = s["S08"]
    wind(k, a, a + 6, .5); steps(k, a + 1.3, 6, .72, .9, 0, 0, .8, .3)
    a = s["S09"]
    rain(k, a, a + 7, .55); clock(k, a + .45, a + 7, .9); cloth(k, a + 2.9, .7, 1.0)
    a = s["S10"]
    coin_free = a + .3
    ventilation(k, a, a + 6, .55); latch(k, coin_free, .8, .2); creak(k, a + .5, 1.5, 1.1, 30, 70); boom(k, a + 4.4, 1.0); heartbeat(k, a + 5.4, .7)
    a = s["S11"]
    hum(k, a, a + 6, 1.0); clock(k, a + .6, a + 6, .45); latch(k, a + 3.2, .18, .3)

    a = s["S12"]
    slam(k, a + .02, 1.0); crowd(k, a + .2, a + 6, .45); drag(k, a + 1.2, 1.9, 1.1); hum(k, a, a + 6, .7)
    a = s["S13"]
    ventilation(k, a, a + 6.2, 1.0); slam(k, a + 1.35, .7); steps(k, a + 1.9, 7, .56, .75, .2, .7, .12, .9); drone(k, a + 2, a + 6.4, .8)
    a = s["S14"]
    ventilation(k, a, a + 6, .7); latch(k, a + .35, 1.1, -.3); latch(k, a + .82, 1.1, .3); creak(k, a + 1.1, .8, .6, 40, 60)
    gasp(k, a + 2.0, 1.2); boom(k, a + 2.6, 1.1); flicker(k, a + 3.5, 1.0); hum(k, a + 3.7, a + 6, .9)
    a = s["S15"]
    wind(k, a, a + 6, .55); train(k, a + 1.9, 3.8, .55, .8, -.6); steps(k, a + .4, 4, 1.05, .45, 0, 0, .9, .1)
    a = s["S16"]
    hum(k, a, a + 5, .8); cloth(k, a + .9, .6, 1.4); cloth(k, a + 2.3, .4, 1.0); latch(k, a + 3.55, .25)
    a = s["S17"]
    pachinko(k, a, a + 6, 1.0); hum(k, a, a + 6, .5)
    a = s["S18"]
    static(k, a, a + 4.6, .8)
    [screen_off(k, a + x, 1.0, p) for x, p in ((2.4, -.7), (3.0, -.3), (3.55, .1), (4.05, .45), (4.55, .75))]
    drone(k, a + 3, a + 6.2, .7)
    a = s["S19"]
    ventilation(k, a, a + 6, .6); cloth(k, a + 1.1, .9, .8); cloth(k, a + 3.2, .8, .7); clock(k, a + .5, a + 6, .35)
    a = s["S20"]
    drone(k, a, a + 5.2, 1.0); creak(k, a + .5, 1.6, .7, 24, 40, -.5); steps(k, a + .3, 7, .6, .8, .1, .5, .15, 1.0); boom(k, a + 3.0, .7)

    a = s["S21"]
    slam(k, a + .02, 1.0); wind(k, a, a + 6.2, .9); leaves(k, a, a + 6, 1.0); bell(k, a + 3.1, .5, -.6)
    a = s["S22"]
    creak(k, a + .1, 1.4, 1.3, 26, 70); bucket(k, a + 2.0, .8); drone(k, a + 2, a + 6.3, .9); bucket(k, a + 4.3, 1.0); heartbeat(k, a + 5.0, .8)
    a = s["S23"]
    drone(k, a, a + 6.2, 1.1); boom(k, a + 1.5, .9); wind(k, a, a + 6, .25)
    a = s["S24"]
    wind(k, a, a + 5.1, .8); creak(k, a + 2.8, 1.1, .45, 22, 34, .5)
    a = s["S25"]
    hum(k, a, a + 6, .35); pour(k, a + 1.1, 2.6, 1.1); wind(k, a, a + 6, .25)
    a = s["S26"]
    creak(k, a + .5, 3.0, 1.0, 60, 26); soft_close(k, a + 3.75, 1.5); latch(k, a + 4.15, .7); drone(k, a + 3.2, a + 6.3, .8)
    a = s["S27"]
    ventilation(k, a, a + 6, .5); steps(k, a + .3, 5, .56, 1.0, -.9, .1, 1, .6); steps(k, a + 3.7, 4, .56, .8, .2, .9, .3, .6); bell(k, a + 1.9, .7, .6)
    a = s["S28"]
    rain(k, a, a + 6.1, .6); cloth(k, a + 1.3, .5, 1.0); cloth(k, a + 3.6, .6, .9)

    a = s["S29"]
    drone(k, a, a + 7, .7); [lamp(k, a + x, True, .9, p) for x, p in zip(LAMPS_ON, (-.55, 0., .55))]
    a = s["S30"]
    drone(k, a, a + 5.6, .9); [lamp(k, a + x, False, .8, p) for x, p in zip(LAMPS_OFF, (-.55, 0., .55))]
    soft_close(k, a + 5.2, 1.6)


def build(output: Path) -> dict:
    story = json.loads((HERE / "story.json").read_text(encoding="utf-8"))
    output.mkdir(parents=True, exist_ok=True)
    track = Track()
    score(track, {shot["id"]: float(shot["start"]) for shot in story["shots"]})
    mix = track.render()
    peak = float(np.abs(mix).max())
    if peak > .7:
        mix *= .7 / peak
    path = output / "sfx.wav"
    with wave.open(str(path), "wb") as stream:
        stream.setnchannels(2)
        stream.setsampwidth(2)
        stream.setframerate(SR)
        stream.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
    manifest = {
        "file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "sample_rate": SR, "seconds": TOTAL, "peak": round(peak, 3),
        "policy": "procedural ambience and Foley only; no BGM",
        "generation": f"build_sfx.py deterministic seed {SEED}",
    }
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"SFX {path} peak={peak:.3f}")
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    build(ap.parse_args().output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
