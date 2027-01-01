#!/usr/bin/env python3
"""用 edge-tts 生成 30 条逐镜旁白（悬疑纪录片向低沉男声）。
CI 上生成 S01.mp3..S30.mp3，配合 build_audio_manifest.py 建立 shot-locked manifest。
"""
import asyncio
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "audio"
VOICE = "zh-CN-YunjianNeural"
RATE = "-8%"   # 略放慢，留白更足、更沉


async def main():
    try:
        import edge_tts
    except ImportError:
        sys.exit("edge_tts 未安装：pip install edge-tts")
    story = json.loads((HERE / "story.json").read_text(encoding="utf-8"))
    AUDIO.mkdir(parents=True, exist_ok=True)
    for shot in story["shots"]:
        sid = shot["id"]
        text = shot["narration"]
        out = AUDIO / f"{sid}.mp3"
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(text, VOICE, rate=RATE)
                await comm.save(str(out))
                size = out.stat().st_size
                if size > 3000:
                    print(f"OK {sid} {size}B :: {text[:20]}", flush=True)
                    break
            except Exception as e:
                print(f"RETRY {sid} attempt{attempt+1}: {type(e).__name__}: {e}", flush=True)
                await asyncio.sleep(2)
        else:
            sys.exit(f"FAILED {sid}")


if __name__ == "__main__":
    asyncio.run(main())
