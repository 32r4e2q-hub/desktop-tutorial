#!/usr/bin/env python3
"""Technical sync and frame-sampling QC for the completed V2 narrated film."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
from fractions import Fraction

FILM_NAME = "episode42-wu-yitian-redesign-v2_180s_普通话旁白版.mp4"
SRT_NAME = "episode42-wu-yitian-redesign-v2_180s_普通话旁白版.srt"
TARGET = 180.0
TOLERANCE = 0.15

def run(args: list[str], check: bool = True) -> subprocess.CompletedProcess:
    result = subprocess.run(args, text=True, capture_output=True)
    if check and result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}): {args[0]}\n{(result.stderr or result.stdout)[-3000:]}")
    return result

def ffprobe(path: Path) -> dict:
    return json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]).stdout)

def find_one(root: Path, name: str) -> Path:
    found = list(root.rglob(name))
    if len(found) != 1:
        raise RuntimeError(f"Expected one {name}; found {len(found)}")
    return found[0]

def srt_cues(path: Path) -> list[tuple[float,float]]:
    text=path.read_text(encoding="utf-8-sig")
    matches=re.findall(r"(?m)^((?:\d{2}:)?\d{2}:\d{2}[,.]\d{3})\s+-->\s+((?:\d{2}:)?\d{2}:\d{2}[,.]\d{3})$",text)
    def seconds(value: str) -> float:
        value=value.replace(",", ".")
        p=[float(x) for x in value.split(":")]
        if len(p)==3: return p[0]*3600+p[1]*60+p[2]
        return p[0]*60+p[1]
    return [(seconds(a),seconds(b)) for a,b in matches]

def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--artifact-root",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("ffmpeg/ffprobe required")
    film=find_one(args.artifact_root,FILM_NAME)
    srt=find_one(args.artifact_root,SRT_NAME)
    streams=ffprobe(film)
    fmt=streams.get("format",{})
    by_type={s.get("codec_type"):s for s in streams.get("streams",[])}
    problems=[]
    if not {"video","audio","subtitle"}.issubset(by_type):
        problems.append("Missing expected video/audio/subtitle stream")
    duration=float(fmt.get("duration",0))
    if abs(duration-TARGET)>TOLERANCE:
        problems.append(f"Container duration {duration:.3f}s != 180s")
    starts={k:float(v.get("start_time",0) or 0) for k,v in by_type.items() if k in {"video","audio","subtitle"}}
    if "video" in by_type and "audio" in by_type and abs(starts["video"]-starts["audio"])>0.08:
        problems.append(f"Audio/video start skew {starts['audio']-starts['video']:.3f}s")
    vdur=float(by_type.get("video",{}).get("duration",duration) or duration)
    adur=float(by_type.get("audio",{}).get("duration",duration) or duration)
    if abs(vdur-adur)>TOLERANCE:
        problems.append(f"Audio/video stream duration skew {adur-vdur:.3f}s")
    video=by_type.get("video",{})
    fps=video.get("avg_frame_rate","0/1")
    try: fps_value=float(Fraction(fps))
    except (ValueError,ZeroDivisionError): fps_value=0
    if abs(float(fps_value)-24)>0.02:
        problems.append(f"Unexpected frame rate {fps}")
    cues=srt_cues(srt)
    if len(cues)!=30:
        problems.append(f"Expected 30 subtitle cues, found {len(cues)}")
    for i,(start,end) in enumerate(cues,1):
        if abs(start-(i-1)*6)>0.01 or abs(end-i*6)>0.01:
            problems.append(f"S{i:02d} subtitle timing {start:.3f}-{end:.3f}s not aligned to its six-second shot")
    # The renderer preserves one exact six-second PCM segment per shot before muxing.
    narration_wav=find_one(args.artifact_root,"narration_180s.wav")
    wav_duration=float(ffprobe(narration_wav).get("format",{}).get("duration",0))
    if abs(wav_duration-TARGET)>0.05:
        problems.append(f"Pre-mux narration track duration {wav_duration:.3f}s != 180s")
    segment_root=narration_wav.parent/"audio-segments"
    segment_report=[]
    for i in range(1,31):
        seg=segment_root/f"S{i:02d}.wav"
        if not seg.is_file():
            problems.append(f"Missing exact shot-locked narration segment {seg.name}")
            continue
        sd=float(ffprobe(seg).get("format",{}).get("duration",0))
        segment_report.append({"shot":f"S{i:02d}","duration_seconds":round(sd,4)})
        if abs(sd-6)>0.02:
            problems.append(f"S{i:02d} narration segment {sd:.3f}s != 6s")
    # Save one clean center frame per shot for actual visual inspection, plus detect duplicate samples.
    args.out.mkdir(parents=True,exist_ok=True)
    frames=args.out/"frames"
    frames.mkdir(parents=True,exist_ok=True)
    hashes={}
    for i in range(1,31):
        t=(i-1)*6+3
        dest=frames/f"S{i:02d}.jpg"
        run(["ffmpeg","-hide_banner","-loglevel","error","-ss",f"{t:.3f}","-i",str(film),"-frames:v","1","-vf","scale=640:360","-q:v","3","-y",str(dest)])
        hashes[hashlib.sha256(dest.read_bytes()).hexdigest()]=hashes.get(hashlib.sha256(dest.read_bytes()).hexdigest(),[])+[f"S{i:02d}"]
    duplicate_groups=[v for v in hashes.values() if len(v)>1]
    # Denser inspection samples for the two flagged shots, still sourced from the one approved generation.
    detail_dir=frames/"detail"
    detail_dir.mkdir(parents=True,exist_ok=True)
    detail_times=[]
    for shot in (22,25):
        for offset in (0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0,4.5,5.0,5.5):
            t=(shot-1)*6+offset
            dest=detail_dir/f"S{shot:02d}_{offset:.1f}s.jpg"
            run(["ffmpeg","-hide_banner","-loglevel","error","-ss",f"{t:.3f}","-i",str(film),"-frames:v","1","-vf","scale=960:540","-q:v","2","-y",str(dest)])
            detail_times.append({"shot":f"S{shot:02d}","offset_seconds":offset,"file":dest.name})
    # Automated black/freeze indicators are advisory; human review remains the visual-quality gate.
    detect=run(["ffmpeg","-hide_banner","-i",str(film),"-vf","blackdetect=d=0.25:pix_th=0.08,freezedetect=n=-45dB:d=2.5","-an","-f","null","-"],check=False)
    log=detect.stderr or ""
    if detect.returncode:
        problems.append(f"Black/freeze detector failed with exit code {detect.returncode}")
    black_events=re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+) black_duration:([0-9.]+)",log)
    freeze_events=re.findall(r"freeze_start:([0-9.]+) freeze_duration:([0-9.]+)",log)
    report={
        "film":film.name,"duration_seconds":round(duration,4),"video_codec":by_type.get("video",{}).get("codec_name"),
        "audio_codec":by_type.get("audio",{}).get("codec_name"),"subtitle_codec":by_type.get("subtitle",{}).get("codec_name"),
        "fps":fps,"video_start_seconds":starts.get("video"),"audio_start_seconds":starts.get("audio"),
        "video_duration_seconds":round(vdur,4),"audio_duration_seconds":round(adur,4),
        "pre_mux_narration_seconds":round(wav_duration,4),"shot_locked_segments":segment_report,
        "subtitle_cues":len(cues),"sampled_frames":30,"detailed_issue_samples":detail_times,"duplicate_sample_groups":duplicate_groups,
        "blackdetect_events":[[float(a),float(b),float(c)] for a,b,c in black_events],
        "freezedetect_events":[[float(a),float(b)] for a,b in freeze_events],
        "human_visual_review":"pending; inspect qa/frames/S01-S30.jpg for distortion, identity safety, continuity, and labels",
        "problems":problems,
    }
    (args.out/"technical-qc.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"duration":duration,"audio_duration":adur,"narration_wav":wav_duration,
                      "segments":len(segment_report),"subtitles":len(cues),"frames":30,
                      "black_events":len(black_events),"freeze_events":len(freeze_events),"problems":problems},ensure_ascii=False),flush=True)
    if problems:
        raise SystemExit(2)
    return 0
if __name__=="__main__":
    try: raise SystemExit(main())
    except (RuntimeError,OSError,ValueError) as exc:
        print(f"QC_STOP: {exc}",flush=True)
        raise SystemExit(2)
