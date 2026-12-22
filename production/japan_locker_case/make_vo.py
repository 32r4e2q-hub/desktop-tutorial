#!/usr/bin/env python3
"""用 edge-tts 生成 30 条逐镜旁白，并保存逐字时间戳。

- 声线按 audio/voice.json 的 roles 取：旁白是男声，S09/S11 两句供述是女声；
- 每条同时写 Sxx.words.json（秒），字幕按它对齐，不再按字数摊时间；
- edge-tts 的 mp3 前后各带一段静音（尾部约 1 秒）。这里按时间戳切掉，
  后面量时长、算加速、混音用的都是真正有声的部分。

文字、声线、语速都没变的镜头直接沿用已有音频，不重复合成。
沙箱连不上微软语音服务，在 CI runner 上执行（workflow 的 voice / clips / render 模式）。
"""
import asyncio
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "audio"
TICKS = 10_000_000          # edge-tts 的时间单位是 100 纳秒
HEAD, TAIL = 0.05, 0.16     # 第一个字之前、最后一个字之后保留的秒数


async def synthesize(text: str, role: dict) -> tuple[bytes, list[dict]]:
    import edge_tts

    comm = edge_tts.Communicate(text, role["voice"], rate=role["rate"], pitch=role["pitch"],
                                boundary="WordBoundary")
    audio, words = bytearray(), []
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio += chunk["data"]
        elif chunk["type"] == "WordBoundary":
            words.append({"w": chunk["text"], "t": chunk["offset"] / TICKS, "d": chunk["duration"] / TICKS})
    if len(audio) < 3000 or not words:
        raise RuntimeError(f"返回不完整：{len(audio)} 字节，{len(words)} 个词")
    return bytes(audio), words


def trim(raw: Path, dest: Path, words: list[dict]) -> list[dict]:
    begin = max(0.0, words[0]["t"] - HEAD)
    end = words[-1]["t"] + words[-1]["d"] + TAIL
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
                    f"atrim=start={begin:.4f}:end={end:.4f},asetpts=PTS-STARTPTS,"
                    f"afade=t=in:d=0.01,afade=t=out:st={end - begin - 0.05:.4f}:d=0.05",
                    "-ar", "48000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "192k", str(dest)], check=True)
    return [{"w": w["w"], "t": round(w["t"] - begin, 4), "d": round(w["d"], 4)} for w in words]


async def main() -> None:
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        sys.exit("edge_tts 未安装：pip install edge-tts")
    story = json.loads((HERE / "story.json").read_text(encoding="utf-8"))
    roles = json.loads((AUDIO / "voice.json").read_text(encoding="utf-8"))["roles"]
    raw_dir = HERE.parents[1] / "work" / "japan_locker_case" / "tts"
    raw_dir.mkdir(parents=True, exist_ok=True)
    for shot in story["shots"]:
        sid, text = shot["id"], shot["narration"]
        role = roles[shot["voice_role"]]
        want = {"text": text, "voice_id": role["voice_id"], "voice": role["voice"], "rate": role["rate"], "pitch": role["pitch"]}
        meta = AUDIO / f"{sid}.words.json"
        if meta.is_file() and (AUDIO / f"{sid}.mp3").is_file():
            old = json.loads(meta.read_text(encoding="utf-8"))
            if {k: old.get(k) for k in want} == want:
                print(f"KEEP {sid}", flush=True)
                continue
        for attempt in range(1, 6):
            try:
                audio, words = await synthesize(text, role)
                raw = raw_dir / f"{sid}.mp3"
                raw.write_bytes(audio)
                shifted = trim(raw, AUDIO / f"{sid}.mp3", words)
                meta.write_text(
                    json.dumps({"id": sid, **want, "words": shifted},
                               ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                print(f"OK {sid} {role['voice_id']} {shifted[-1]['t'] + shifted[-1]['d']:.2f}s :: {text}", flush=True)
                break
            except Exception as exc:  # noqa: BLE001
                print(f"RETRY {sid} #{attempt}: {type(exc).__name__}: {exc}", flush=True)
                await asyncio.sleep(3 * attempt)
        else:
            sys.exit(f"FAILED {sid}")


if __name__ == "__main__":
    asyncio.run(main())
