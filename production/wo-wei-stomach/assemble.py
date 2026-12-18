#!/usr/bin/env python3
"""我是我的胃 · 片段合成：拼接 Agnes 镜头 + edge-tts 配音 + 烧录字幕/免责声明/水印。

依赖：ffmpeg（含 libass/subtitles 滤镜）、edge-tts、中文字体。
输入：clips/S01.mp4 ... S12.mp4（Agnes 生成）、shots.json
输出：交付/我是我的胃.mp4
"""
from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent  # repo root
CLIPS = HERE / "clips"
DELIVERY = HERE / "交付"
WORK = HERE / "work"
DATA = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))


def run(cmd: list[str], *, capture: bool = False) -> str:
    print("$ " + " ".join(str(x) for x in cmd), flush=True)
    if capture:
        return subprocess.run(cmd, check=True, text=True, capture_output=True).stdout.strip()
    subprocess.run(cmd, check=True)
    return ""


def duration(path: Path) -> float:
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "default=nw=1:nk=1", str(path)], capture=True))


def find_font() -> str:
    import glob, sys
    candidates = [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        str(Path.home() / ".local/share/fonts/NotoSansCJKsc-Regular.otf"),
        # Windows 字体
        "/c/Windows/Fonts/msyh.ttc",
        "/c/Windows/Fonts/simhei.ttf",
        "/c/Windows/Fonts/simsun.ttc",
        "C:\\Windows\\Fonts\\msyh.ttc",
        "C:\\Windows\\Fonts\\simhei.ttf",
        "C:\\Windows\\Fonts\\simsun.ttc",
    ]
    candidates += glob.glob("/usr/share/fonts/**/*CJK*.ttc", recursive=True)
    candidates += glob.glob("/usr/share/fonts/**/*CJK*.otc", recursive=True)
    for c in candidates:
        if Path(c).exists():
            return c
    raise SystemExit("No CJK font found; install fonts-noto-cjk or provide via FONT_PATH")


def build_narration() -> None:
    """edge-tts 逐镜生成旁白 wav（离线失败则静音兜底由调用方处理）。"""
    WORK.mkdir(parents=True, exist_ok=True)
    voice = DATA["voice"]

    async def synth_one(shot):
        text = shot["narration"].strip()
        out = WORK / f"{shot['id']}.mp3"
        if out.exists() and out.stat().st_size > 1000:
            print(f"tts {shot['id']}: skipped (existing MP3)", flush=True)
            return
        if not text:
            # 无旁白镜头生成极短静音
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                 "-t", "0.1", str(out)])
            return
        import edge_tts
        comm = edge_tts.Communicate(text, voice, rate="+0%")
        await comm.save(str(out))

    async def main():
        for shot in DATA["shots"]:
            await synth_one(shot)
            print(f"tts {shot['id']}: {shot['narration'][:20]}", flush=True)

    asyncio.run(main())


def build_clips() -> None:
    """把每段 Agnes 视频裁剪/拉伸到目标镜头时长，转统一规格，无音频。"""
    WORK.mkdir(parents=True, exist_ok=True)
    fps = DATA["frame_rate"]
    for shot in DATA["shots"]:
        sid, target = shot["id"], float(shot["duration"])
        src = CLIPS / f"{sid}.mp4"
        if not src.exists():
            raise SystemExit(f"Missing clip {src}")
        # 取前 target 秒，缩放到 720x1280，24fps，去音频
        out = WORK / f"{sid}_v.mp4"
        run(["ffmpeg", "-y", "-i", str(src), "-t", f"{target}",
             "-vf", f"scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps={fps}",
             "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
             "-pix_fmt", "yuv420p", str(out)])


def concat_video() -> Path:
    WORK.mkdir(parents=True, exist_ok=True)
    lines = []
    for shot in DATA["shots"]:
        lines.append(f"file '{WORK / (shot['id'] + '_v.mp4')}'")
    lst = WORK / "concat.txt"
    lst.write_text("\n".join(lines), encoding="utf-8")
    out = WORK / "video_only.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
         "-c", "copy", str(out)])
    return out


def build_audio_track() -> Path:
    """按镜头起点把旁白放到时间轴对应位置，混成一条音轨。"""
    WORK.mkdir(parents=True, exist_ok=True)
    # 生成一条 39 秒静音底
    total = float(DATA["shots"][-1]["start"]) + float(DATA["shots"][-1]["duration"])
    base = WORK / "silence.wav"
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
         "-t", f"{total}", str(base)])
    # 逐镜按 atempo 适配后，delay 到 start
    inputs, filters = [], []
    for i, shot in enumerate(DATA["shots"]):
        mp3 = WORK / f"{shot['id']}.mp3"
        if not mp3.exists():
            continue
        inputs += ["-i", str(mp3)]
        src_dur = duration(mp3)
        target = float(shot["duration"])
        speed = max(1.0, src_dur / target) if src_dur > 0 else 1.0
        speed = min(speed, 1.6)
        start_ms = int(float(shot["start"]) * 1000)
        filters.append(
            f"[{i+1}]atempo={speed:.4f},aresample=24000,"
            f"adelay={start_ms}|{start_ms}[a{i}]"
        )
    mix_inputs = "[0:a]" + "".join(f"[a{i}]" for i in range(len(inputs) - 1))
    fc = ";".join(filters) + ";" + mix_inputs + f"amix=inputs={len(inputs)}:duration=first:dropout_transition=0[out]"
    out = WORK / "narration.wav"
    cmd = ["ffmpeg", "-y", "-i", str(base)] + inputs + ["-filter_complex", fc, "-map", "[out]", str(out)]
    run(cmd)
    return out


def build_subtitle() -> Path:
    """生成 ASS：字幕 + 顶部免责声明 + 右上水印。"""
    WORK.mkdir(parents=True, exist_ok=True)
    font = find_font()
    font_name = Path(font).stem.replace(" ", "")
    ass = WORK / "subtitle.ass"
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font_name},44,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,2,2,40,40,90,1
Style: Disc,{font_name},22,&H00E8E8E8,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,1,1,1,20,20,1210,1
Style: Mark,{font_name},22,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,1,1,3,20,20,1210,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []

    def ts(sec: float) -> str:
        h = int(sec // 3600)
        m = int((sec % 3600) // 60)
        s = sec % 60
        return f"{h:d}:{m:02d}:{s:05.2f}"

    # 字幕逐镜：按标点断句，一句一句依次出现（不同时挤成一排）
    import re

    def split_caption(text: str):
        # 按中英文标点断句，保留标点；过滤空白
        parts = re.split(r"(?<=[，。！？；、：,.!?;:])", text)
        return [p.strip() for p in parts if p.strip()]

    for shot in DATA["shots"]:
        st = float(shot["start"])
        en = st + float(shot["duration"])
        cap = shot["caption"].strip()
        sentences = split_caption(cap)
        if not sentences:
            sentences = [cap]
        # 按每句字数比例分配该镜头内的时间，句间留 0.12s 空隙
        weights = [len(s) for s in sentences]
        total_w = sum(weights) or 1
        span = en - st
        gap = 0.12
        usable = span - gap * (len(sentences) - 1)
        cursor = st
        for s, w in zip(sentences, weights):
            seg = usable * w / total_w
            seg_end = cursor + seg
            txt = s.replace("\n", "\\N")
            events.append(f"Dialogue: 0,{ts(cursor)},{ts(seg_end)},Cap,,0,0,0,,{txt}")
            cursor = seg_end + gap
    # 免责声明常驻（顶部两行）
    disc = DATA["disclaimer"].replace("\n", "\\N")
    events.append(f"Dialogue: 0,{ts(0)},{ts(999)},Disc,,0,0,0,,{disc}")
    # 右上水印
    events.append(f"Dialogue: 0,{ts(0)},{ts(999)},Mark,,0,0,0,,{DATA['account']}")
    ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return ass


def burn_in(video: Path, audio: Path, ass: Path) -> Path:
    DELIVERY.mkdir(parents=True, exist_ok=True)
    out = DELIVERY / "我是我的胃.mp4"
    font_path = Path(find_font())
    # 将字体复制到工作目录，避免 Windows 路径冒号与 ffmpeg filter 解析器冲突
    font_dir = WORK / "fonts"
    font_dir.mkdir(parents=True, exist_ok=True)
    import shutil
    shutil.copy2(font_path, font_dir / font_path.name)
    fontsdir = str(font_dir)
    run(["ffmpeg", "-y", "-i", str(video), "-i", str(audio),
         "-vf", f"subtitles={str(ass)}:fontsdir={fontsdir}",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-c:a", "aac", "-b:a", "192k", "-shortest",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)])
    return out


def main() -> None:
    build_narration()
    build_clips()
    video = concat_video()
    audio = build_audio_track()
    ass = build_subtitle()
    final = burn_in(video, audio, ass)
    print(f"FINAL: {final} ({duration(final)}s)", flush=True)


if __name__ == "__main__":
    main()
