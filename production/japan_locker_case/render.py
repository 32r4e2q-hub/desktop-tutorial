#!/usr/bin/env python3
"""《藏在储物柜里的人》180 秒成片。

只接受 results.json 里登记过、SHA-256 对得上的 Agnes 片段；缺一镜就报错，不用静帧顶替。

    源片 720P → upscale.py（FSRCNN 放大到 1080P）→ 逐镜调色 → 拼接 → 烧字幕 → 两次编码
    旁白 + build_sfx.py 音效 → mix_audio.py（逐字对齐、让位、响度）→ 同一条音轨配两个版本

输出：审阅版（<95 MB，进 Git）、15 Mbps 母版（走 Release）、封面、SRT、技术报告。
字幕样式用仓库共享的 gwangju_style.py，位置和配色不变，只在本片的 ASS 里放大字号。
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "production")]
from gwangju_style import ass_escape, write_ass  # noqa: E402
import build_sfx  # noqa: E402
import generate  # noqa: E402
import mix_audio  # noqa: E402

W, H, FPS, SECONDS = 1920, 1080, 24, 180
# 手机竖着看横屏片，共享模板的字偏小：位置（MarginV）不动，只在本片放大字号。
SIZES = {"Caption": 64, "Hook": 104, "Explainer": 42, "Label": 28}
KEYWORD_SIZE, HOOK_KEYWORD_SIZE = 76, 116
# 每扇门讲完，画面暗下去一瞬，下一扇门由铁门声打开；S30 收黑。
END_FADES = {"S04": .3, "S11": .35, "S20": .3, "S28": .35, "S30": .8}
# 本来就该黑的镜头少提亮一点。
MAX_GAMMA = {"S01": 1.12, "S23": 1.15, "S27": 1.25, "S29": 1.0, "S30": 1.0}
LUMA_TARGET = 40.0
CAPTION_BREAKS = "，。！？；：、"


def run(args: list[object], **kw) -> subprocess.CompletedProcess:
    return subprocess.run([str(x) for x in args], check=True, **kw)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def probe(path: Path) -> dict:
    return json.loads(run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path],
                          text=True, capture_output=True).stdout)


def esc(path: Path) -> str:
    return str(path.resolve()).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


# ------------------------------------------------------------------ 字幕
def srt_time(seconds: float) -> str:
    ms = max(0, round(seconds * 1000))
    return f"{ms // 3_600_000:02}:{ms // 60_000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def split_caption(text: str) -> list[tuple[int, int]]:
    """按标点切成一口气一条，返回 [起, 止) 字符下标；只剩一两个字的碎片并进旁边。"""
    cuts, i = [], 0
    for m in re.finditer(r"[，。！？；：、]+|……+|——+", text):
        cuts.append((i, m.end()))
        i = m.end()
    if i < len(text):
        cuts.append((i, len(text)))
    size = lambda c: len(re.sub(r"[，。！？；：、…—]", "", text[c[0]:c[1]]))
    out: list[tuple[int, int]] = []
    for c in cuts:
        if out and (size(out[-1]) < 2 or size(c) < 2):
            out[-1] = (out[-1][0], c[1])
        else:
            out.append(c)
    return out


def captions(shot: dict, row: dict) -> list[tuple[float, float, str]]:
    """用逐字时间戳给每条字幕定起止，不按字数摊。"""
    text = shot["narration"]
    start, end = np.full(len(text), np.nan), np.full(len(text), np.nan)
    pos = 0
    for w in row["words"]:
        at = text.find(w["w"], pos)
        if at < 0:
            continue
        start[at:at + len(w["w"])], end[at:at + len(w["w"])] = w["t"], w["e"]
        pos = at + len(w["w"])
    spans = [(a, b) for a, b in split_caption(text) if not np.isnan(start[a:b]).all()]
    if np.isnan(start).mean() > .5 or not spans:
        raise RuntimeError(f"{shot['id']}: 时间戳和旁白文字对不上")
    begins = [float(np.nanmin(start[a:b])) for a, b in spans]
    finals = [float(np.nanmax(end[a:b])) for a, b in spans]
    cues = []
    for i, (a, b) in enumerate(spans):
        t0 = max(row["start"], begins[i] - .05)
        limit = begins[i + 1] - .05 if i + 1 < len(spans) else row["end"] - .02
        t1 = min(limit, finals[i] + .45)
        shown = text[a:b].rstrip("，。、；：")
        if shot["voice_role"] == "woman":            # 供述译文加引号
            shown = ("“" if i == 0 else "") + shown + ("”" if i + 1 == len(spans) else "")
        cues.append((round(t0, 3), round(t1, 3), shown))
    return cues


def write_subtitles(path: Path, cues: list, pres: dict) -> None:
    write_ass(path, cues, pres["highlight_phrases"],
              (pres["end_title"], pres["end_subtitle"], float(pres["title_start"]), float(pres["title_end"])),
              pres["onscreen_label"], pres["hooks"], pres["explainers"])
    ass = path.read_text(encoding="utf-8")
    for style, size in SIZES.items():
        ass, n = re.subn(rf"(?m)^(Style: {style},Noto Sans CJK SC,)\d+,", rf"\g<1>{size},", ass)
        if n != 1:
            raise RuntimeError(f"字幕样式 {style} 没有改到，共享模板可能变了")
    ass = ass.replace(",1,2.8,0.8,2,120,120,62,1", ",1,3.4,1.0,2,120,120,62,1")       # 字大了，描边跟着加粗
    ass = ass.replace(",1,2.2,0.5,2,120,120,200,1", ",1,3.0,0.8,2,120,120,200,1")
    ass = ass.replace(r"\fs50}", rf"\fs{KEYWORD_SIZE}}}").replace(r"\fs86}", rf"\fs{HOOK_KEYWORD_SIZE}}}")
    # 共享模板把 AI 标注停在 176 秒；本片片尾也留着。
    ass = re.sub(r"(Dialogue: 0,0:00:00\.80,)0:02:56\.00(,Label)", r"\g<1>0:03:00.00\2", ass)
    path.write_text(ass, encoding="utf-8")


def write_cover_ass(path: Path, title: str, subtitle: str, label: str) -> None:
    fmt = ("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
           "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
           "MarginR, MarginV, Encoding")
    font = "Noto Sans CJK SC"
    path.write_text("\n".join([
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2",
        "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "", "[V4+ Styles]", fmt,
        f"Style: Title,{font},236,&H0000C8FF,&H00FFFFFF,&H00000000,&HAA000000,-1,0,0,0,100,100,6,0,1,10,3,2,60,60,96,1",
        f"Style: Sub,{font},60,&H00FFFFFF,&H00FFFFFF,&H00000000,&HAA000000,-1,0,0,0,100,100,2,0,1,4,1,8,60,60,70,1",
        f"Style: Label,{font},28,&H60FFFFFF,&H00FFFFFF,&H00000000,&HAA000000,0,0,0,0,100,100,0,0,1,1.6,0.5,7,34,34,26,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 1,0:00:00.00,0:00:05.00,Sub,,0,0,0,,{ass_escape(subtitle)}",
        f"Dialogue: 2,0:00:00.00,0:00:05.00,Title,,0,0,0,,{ass_escape(title)}",
        f"Dialogue: 3,0:00:00.00,0:00:05.00,Label,,0,0,0,,{ass_escape(label)}",
    ]) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ 画面
def frames_of(path: Path):
    size = W * H * 3 // 2
    reader = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-an", "-f", "rawvideo",
                               "-pix_fmt", "yuv420p", "pipe:1"], stdout=subprocess.PIPE)
    while len(raw := reader.stdout.read(size)) == size:
        yield np.frombuffer(raw, np.uint8)
    reader.wait()


def gamma_for(sid: str, clip: Path) -> tuple[float, float]:
    """手机上看偏暗的镜头提一点中间调；量的是整镜平均亮度。"""
    raw = run(["ffmpeg", "-v", "error", "-i", clip, "-vf", "fps=2,scale=320:180:flags=area,format=gray",
               "-f", "rawvideo", "pipe:1"], capture_output=True).stdout
    luma = np.frombuffer(raw, np.uint8).astype(float)
    mean = float(luma.mean())
    top = MAX_GAMMA.get(sid, 1.32)
    lo, hi = 1.0, top
    lift = lambda g: float((255 * (luma / 255) ** (1 / g)).mean())
    if mean >= LUMA_TARGET or lift(top) <= LUMA_TARGET:
        return (1.0 if mean >= LUMA_TARGET else top), round(mean, 1)
    for _ in range(12):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if lift(mid) < LUMA_TARGET else (lo, mid)
    return round(hi, 3), round(mean, 1)


# 三扇门各自的开场：画面像柜门一样从中间向两侧拉开，和铁门声同步（秒）。
DOOR_OPEN = {"S05": .42, "S12": .42, "S21": .42}
# 揭示点的快速推近：(时刻, 幅度)。时刻跟着旁白和 build_sfx.py 里的低音走。
PUNCH = {"S10": (4.42, .075), "S14": (2.62, .07), "S20": (3.02, .055), "S22": (4.98, .08)}
LAMP_SHOTS = ("S29", "S30")


def ease(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def lamp_level(sid: str, t: float, i: int) -> float:
    if sid == "S29":
        d = t - build_sfx.LAMPS_ON[i]
        if d < 0:
            return .13                       # 点名之前只剩轮廓
        return 1.0 if d > .22 else (.9 if d < .06 else .35 if d < .12 else .75)
    d = t - build_sfx.LAMPS_OFF[i]
    return 1.0 if d < 0 else max(.0, 1 - d / .16)


def treat(sid: str, seconds: float, source: Path, dest: Path) -> None:
    """逐帧处理：门缝转场、快速推近，以及 S29/S30 按旁白逐盏亮灭的三盏灯（机位固定，才能分区打光）。"""
    x = np.linspace(0, 1, W, dtype=np.float32)
    edge = lambda c: np.clip((x - c) / .05 + .5, 0, 1)
    zones = [1 - edge(.345), edge(.345) * (1 - edge(.65)), edge(.65)]
    writer = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "pipe:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "11",
                               "-pix_fmt", "yuv420p", str(dest)], stdin=subprocess.PIPE)
    for n, raw in enumerate(frames_of(source)):
        t, u = n / FPS, n / (seconds * FPS)
        zoom, dx, dy, gain = 1.0, 0.0, 0.0, None
        if sid in LAMP_SHOTS:
            zoom = 1 + .06 * u if sid == "S29" else 1.10 - .10 * u
            gain = sum(z * lamp_level(sid, t, i) for i, z in enumerate(zones))
        if sid in PUNCH and t >= PUNCH[sid][0]:
            d = t - PUNCH[sid][0]
            zoom *= 1 + PUNCH[sid][1] * ease((d + 1 / FPS) / .17) + .012 * d
            shake = 7 * np.exp(-d / .09)
            dx, dy = shake * np.sin(2 * np.pi * 11 * d + .6), shake * np.cos(2 * np.pi * 9 * d)
        if sid in DOOR_OPEN and t < DOOR_OPEN[sid]:
            half = .5 * ease((t + .5 / FPS) / DOOR_OPEN[sid]) ** 1.4
            gain = np.clip((half - np.abs(x - .5)) / .006 + .5, 0, 1)
        if zoom == 1.0 and gain is None:
            writer.stdin.write(raw.tobytes())
            continue
        planes = [raw[: W * H].reshape(H, W), raw[W * H: W * H * 5 // 4].reshape(H // 2, W // 2),
                  raw[W * H * 5 // 4:].reshape(H // 2, W // 2)]
        out = []
        for k, plane in enumerate(planes):
            h, w = plane.shape
            lit, black, half_res = plane.astype(np.float32), 16.0 if k == 0 else 128.0, 1 if k == 0 else 2
            door = sid in DOOR_OPEN
            if gain is not None and not door:                     # 灯跟着画面一起推，先打光再缩放
                lit = (lit - black) * gain[::half_res][None, :] + black
            if zoom != 1.0:
                m = np.float32([[zoom, 0, w * .5 * (1 - zoom) + dx / half_res],
                                [0, zoom, h * .46 * (1 - zoom) + dy / half_res]])
                lit = cv2.warpAffine(lit, m, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            if gain is not None and door:
                lit = (lit - black) * gain[::half_res][None, :] + black
            out.append(np.clip(lit, 0, 255).round().astype(np.uint8).tobytes())
        writer.stdin.write(b"".join(out))
    writer.stdin.close()
    if writer.wait():
        raise RuntimeError(f"{sid}: 逐帧处理失败")


def segment(shot: dict, clip: Path, work: Path) -> tuple[Path, dict]:
    sid, target = shot["id"], float(shot["duration"])
    frames = round(target * FPS)
    if sid in LAMP_SHOTS or sid in PUNCH or sid in DOOR_OPEN:
        treated = work / f"{sid}.treated.mp4"
        treat(sid, target, clip, treated)
        clip = treated
    gamma, luma = gamma_for(sid, clip)
    vf = (f"eq=gamma={gamma}:contrast=1.03:saturation=1.03,unsharp=5:5:0.45:5:5:0,noise=alls=3:allf=t,"
          "setsar=1,format=yuv420p")
    fade = END_FADES.get(sid)
    if fade:
        vf += f",fade=t=out:st={target - fade:.3f}:d={fade:.3f}"
    out = work / f"{sid}.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", clip, "-vf", vf, "-an", "-frames:v", frames, "-r", FPS, "-vsync", "cfr",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-g", "24", "-pix_fmt", "yuv420p", out])
    got = int(json.loads(run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                              "stream=nb_read_packets", "-of", "json", out], text=True, capture_output=True).stdout)
              ["streams"][0]["nb_read_packets"])
    if got != frames:
        raise RuntimeError(f"{sid}: 剪出 {got} 帧，应为 {frames} 帧")
    return out, {"gamma": gamma, "mean_luma_before": luma}


def volume(path: Path) -> tuple[float, float]:
    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "volumedetect", "-f", "null", "-"],
              text=True, capture_output=True).stderr
    return tuple(float(re.search(rf"{k}_volume: (-?[\d.]+) dB", err).group(1)) for k in ("mean", "max"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    story = json.loads((HERE / "story.json").read_text(encoding="utf-8"))
    results = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    manifest = {r["id"]: r for r in json.loads((HERE / "audio" / "manifest.json").read_text(encoding="utf-8"))["clips"]}
    pres, shots = story["presentation"], story["shots"]
    for d in (args.work, args.work / "segments", args.output.parent):
        d.mkdir(parents=True, exist_ok=True)

    for shot in shots:                       # 先把所有凭据核完，再花时间渲染
        sid, record, source = shot["id"], results["shots"].get(shot["id"], {}), args.sources / f"{shot['id']}.mp4"
        if record.get("status") != "completed" or not source.is_file():
            raise RuntimeError(f"{sid}: 没有完成的 Agnes 源片，不用静帧顶替")
        if record.get("request_hash") != generate.request_hash(story, shot):
            raise RuntimeError(f"{sid}: 源片不是按当前分镜生成的")
        if record.get("sha256") != digest(source) or record.get("bytes") != source.stat().st_size:
            raise RuntimeError(f"{sid}: 源片校验和与凭据不符")
        voice, mp3 = manifest.get(sid, {}), HERE / "audio" / f"{sid}.mp3"
        if voice.get("text") != shot["narration"] or voice.get("sha256") != digest(mp3) \
                or voice.get("voice_id") != story["narration_spec"]["role_voice_ids"][shot["voice_role"]]:
            raise RuntimeError(f"{sid}: 旁白的文字、声线或校验和不符")

    upscaled = ROOT / "work" / "japan_locker_case" / "upscaled"
    run([sys.executable, HERE / "upscale.py", "--sources", args.sources, "--out", upscaled])
    build_sfx.build(args.work / "sfx")
    mix = args.work / "audio-mix.wav"
    audio = mix_audio.build(story, HERE / "audio", args.work / "sfx" / "sfx.wav", mix)
    rows = {r["id"]: r for r in audio["rows"]}
    print("MIX", json.dumps(audio["stats"], ensure_ascii=False), flush=True)

    cues, technical, listing = [], [], []
    for shot in shots:
        sid = shot["id"]
        path, grade = segment(shot, upscaled / f"{sid}.mp4", args.work / "segments")
        listing.append(f"file '{path.resolve()}'")
        cues += captions(shot, rows[sid])
        technical.append({"id": sid, "target_seconds": shot["duration"], "source_sha256": results["shots"][sid]["sha256"],
                          "upscale": json.loads((upscaled / f"{sid}.json").read_text()), **grade,
                          "narration": {k: rows[sid][k] for k in ("lead", "atempo", "spoken", "voice_id")}})
        print(f"SEG {sid} gamma={grade['gamma']} luma={grade['mean_luma_before']}", flush=True)

    srt = args.output.with_suffix(".srt")
    srt.write_text("\n".join(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n" for i, (a, b, t) in enumerate(cues, 1)),
                   encoding="utf-8")
    ass = args.work / "subtitles.ass"
    write_subtitles(ass, cues, pres)
    (args.work / "concat.txt").write_text("\n".join(listing) + "\n", encoding="utf-8")
    silent = args.work / "picture-only.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", args.work / "concat.txt", "-c", "copy", silent])

    base = ["ffmpeg", "-y", "-v", "error", "-i", silent, "-vf", f"subtitles='{esc(ass)}'", "-an", "-frames:v",
            SECONDS * FPS, "-r", FPS, "-vsync", "cfr", "-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-g", "48", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
    # 审阅版要小于 95 MB 才能进 Git；母版要不低于 15 Mbps，只给 CRF 会掉到 13，所以两遍 ABR。
    review, master = args.work / "picture-review.mp4", args.work / "picture-master.mp4"
    run([*base, "-crf", "20", "-maxrate", "3700k", "-bufsize", "7400k", review])
    log = args.work / "x264pass"
    run([*base, "-b:v", "17M", "-pass", "1", "-passlogfile", log, "-f", "null", "-"])
    run([*base, "-b:v", "17M", "-minrate", "15M", "-maxrate", "20M", "-bufsize", "34M", "-pass", "2",
         "-passlogfile", log, master])
    # 画面和声音分开编码再合流：runner 的旧 ffmpeg 一次编两路会吞掉最后两秒声音。
    aac = args.work / "audio.m4a"
    audio["stats"].update(mix_audio.encode_aac(mix, aac, SECONDS))
    master_out = args.output.with_name(args.output.stem + "_15Mbps母版.mp4")
    for picture, dest in ((review, args.output), (master, master_out)):
        run(["ffmpeg", "-y", "-v", "error", "-i", picture, "-i", aac, "-map", "0:v:0", "-map", "1:a:0", "-c", "copy",
             "-t", SECONDS, "-movflags", "+faststart", dest])

    problems, measured = [], {}
    for name, path in (("review", args.output), ("master", master_out)):
        info = probe(path)
        sound = next(s for s in info["streams"] if s["codec_type"] == "audio")
        mean, peak = volume(path)
        measured[name] = {"mb": round(path.stat().st_size / 2 ** 20, 1), "mbps": round(float(info["format"]["bit_rate"]) / 1e6, 2),
                          "audio_seconds": round(float(sound["duration"]), 3), "mean_db": mean, "peak_db": peak}
        if abs(float(sound["duration"]) - SECONDS) > .06:
            problems.append(f"{name}: 音轨 {sound['duration']}s")
        if not -15 <= mean <= -13 or not -6 <= peak <= -3:
            problems.append(f"{name}: 平均 {mean} dB / 峰值 {peak} dB，不在交付范围")
    if measured["review"]["mb"] > 95:
        problems.append("审阅版超过 95 MB")
    if measured["master"]["mbps"] < 15:
        problems.append("母版不足 15 Mbps")
    print("DELIVERY", json.dumps(measured, ensure_ascii=False), flush=True)
    if problems:
        raise RuntimeError("；".join(problems))

    stem = args.output.stem.replace("_三分钟_带声音", "")
    cover, cover_ass = args.output.parent / f"{stem}_Cover.jpg", args.work / "cover.ass"
    write_cover_ass(cover_ass, pres["cover_text"], pres["end_title"], pres["onscreen_label"])
    run(["ffmpeg", "-y", "-v", "error", "-ss", "2", "-i", silent, "-vf", f"setpts=PTS-STARTPTS,subtitles='{esc(cover_ass)}'",
         "-frames:v", 1, "-q:v", 2, cover])
    report = {"film": args.output.name, "duration_seconds": SECONDS, "width": W, "height": H, "fps": FPS,
              "frames": SECONDS * FPS, "measured": measured, "mix": audio["stats"], "subtitle_cues": len(cues),
              "upscaler": "FSRCNN x2 (models/fsrcnn_x2.onnx)", "cover": cover.name, "cover_sha256": digest(cover),
              "cover_source": "成片第 2 秒画面 + 后期标题", "audio": "旁白 + 代码合成音效，无音乐", "shots": technical}
    (args.work / "technical-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("FIRST_CUT_READY", args.output, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
