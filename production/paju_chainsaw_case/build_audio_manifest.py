#!/usr/bin/env python3
"""Bind selected-voice MP3s to the shot-locked narration and report safe fit rates.
Run after all 30 S01.mp3..S30.mp3 files exist; never silently invent missing audio.
"""
from __future__ import annotations
import hashlib, json, subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent

def digest(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def duration(path: Path) -> float:
    """Read duration with ffprobe when available, otherwise count MPEG audio frames."""
    try:
        raw=subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(path)],text=True)
        return float(raw.strip())
    except (FileNotFoundError, subprocess.CalledProcessError, ValueError):
        data=path.read_bytes()
        pos=0
        # Skip ID3v2 metadata (synchsafe size; optional v2.4 footer).
        if data[:3] == b'ID3' and len(data) >= 10:
            size=sum((data[i] & 0x7f) << shift for i,shift in zip(range(6,10),(21,14,7,0)))
            pos=10+size+(10 if data[5] & 0x10 else 0)
        br_v1={1:[0,32,40,48,56,64,80,96,112,128,160,192,224,256,320,0],
               2:[0,32,48,56,64,80,96,112,128,160,192,224,256,320,384,0],
               3:[0,32,64,96,128,160,192,224,256,288,320,352,384,416,448,0]}
        br_v2={1:[0,8,16,24,32,40,48,56,64,80,96,112,128,144,160,0],
               2:[0,8,16,24,32,40,48,56,64,80,96,112,128,144,160,0],
               3:[0,32,48,56,64,80,96,112,128,144,160,176,192,224,256,0]}
        rates={3:[44100,48000,32000],2:[22050,24000,16000],0:[11025,12000,8000]}
        total_samples=0; frames=0
        while pos+4 <= len(data):
            h=int.from_bytes(data[pos:pos+4],'big')
            if h >> 21 != 0x7ff:
                pos+=1; continue
            version=(h>>19)&3; layer=(h>>17)&3; bi=(h>>12)&15; si=(h>>10)&3; pad=(h>>9)&1
            if version==1 or layer==0 or bi in (0,15) or si==3:
                pos+=1; continue
            layer_num=4-layer
            table=br_v1 if version==3 else br_v2
            bitrate=table[layer_num][bi]*1000
            rate=rates[version][si]
            if layer_num==1:
                frame_len=(12*bitrate//rate+pad)*4; samples=384
            else:
                factor=144 if version==3 or layer_num==2 else 72
                frame_len=factor*bitrate//rate+pad
                samples=1152 if version==3 or layer_num==2 else 576
            if frame_len < 4 or pos+frame_len > len(data):
                pos+=1; continue
            total_samples+=samples; frames+=1; pos+=frame_len
        if not frames:
            raise RuntimeError(f"Could not determine MP3 duration: {path}")
        return total_samples / rate

def main() -> None:
    story=json.loads((HERE/'story.json').read_text(encoding='utf-8'))
    voice=story['narration_spec']['voice_id']
    clips=[]; missing=[]
    for shot in story['shots']:
        path=HERE/'audio'/f"{shot['id']}.mp3"
        if not path.is_file():
            missing.append(shot['id']);continue
        source=duration(path); target=float(shot['duration'])
        speed=max(1.0,source/target)
        if speed>1.55+1e-9:
            raise SystemExit(f"{shot['id']}: narration needs {speed:.3f}x, over the 1.55x hard limit")
        clips.append({'id':shot['id'],'file':path.name,'text':shot['narration'],'sha256':digest(path),
                      'voice_id':voice,'voice_description':story['narration_spec']['description'],
                      'narration_id':shot['narration_id'],'target_start':shot['start'],
                      'target_duration':shot['duration'],'alignment':'shot-locked',
                      'source_duration':round(source,3),'atempo':round(speed,4),
                      'tail_silence_seconds':round(max(0.0,target-source/speed),3)})
    if missing:
        raise SystemExit('Missing narration: '+', '.join(missing))
    manifest={'language':'zh-CN','voice':voice,'generation':'Arena TTS; one independent clip per shot',
              'alignment':'one-clip-one-shot-one-caption','max_speedup_factor':1.55,
              'slowdown_allowed':False,'clips':clips}
    (HERE/'audio'/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f"Wrote manifest for {len(clips)} shot-locked clips; max atempo={max(x['atempo'] for x in clips):.3f}x")
if __name__=='__main__': main()
