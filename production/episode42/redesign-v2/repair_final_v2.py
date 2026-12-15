#!/usr/bin/env python3
"""Post-production corrections only: tracked flag inpaint, trim S25 ghost transition, and burn disclaimer."""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess

FILM_NAME="episode42-wu-yitian-redesign-v2_180s_普通话旁白版.mp4"
SRT_NAME="episode42-wu-yitian-redesign-v2_180s_普通话旁白版.srt"

def run(args:list[str]) -> subprocess.CompletedProcess:
    r=subprocess.run(args,capture_output=True,text=True)
    if r.returncode:
        raise RuntimeError(f"Command failed ({r.returncode}): {args[0]}\n{(r.stderr or r.stdout)[-4000:]}")
    return r

def find_one(root:Path,name:str)->Path:
    a=list(root.rglob(name))
    if len(a)!=1: raise RuntimeError(f"Expected one {name}, found {len(a)}")
    return a[0]

def main()->int:
    import cv2
    import numpy as np
    ap=argparse.ArgumentParser()
    ap.add_argument('--artifact-root',type=Path,required=True)
    ap.add_argument('--output-root',type=Path,required=True)
    ap.add_argument('--fontfile',type=Path,required=True)
    a=ap.parse_args()
    src=find_one(a.artifact_root,FILM_NAME)
    srt=find_one(a.artifact_root,SRT_NAME)
    if not a.fontfile.is_file(): raise RuntimeError(f"Watermark font missing: {a.fontfile}")
    out=a.output_root
    work=out/'repair-work'; work.mkdir(parents=True,exist_ok=True)
    (out/'work').mkdir(parents=True,exist_ok=True)
    original_work=find_one(a.artifact_root,'narration_180s.wav').parent
    shutil.copytree(original_work,out/'work',dirs_exist_ok=True)
    shutil.copy2(srt,out/SRT_NAME)
    watermark=work/'ai-disclaimer.txt'
    watermark.write_text('AI动画情景重现·非真实影像',encoding='utf-8')

    # Inpaint the tracked flag and pole in S22 only; locations are interpolated from reviewed frames.
    in_dir=work/'s22-in'; fixed_dir=work/'s22-inpainted'
    in_dir.mkdir(exist_ok=True); fixed_dir.mkdir(exist_ok=True)
    run(['ffmpeg','-hide_banner','-loglevel','error','-ss','126','-i',str(src),'-t','4.5','-map','0:v:0','-an','-sn',
         '-vf','fps=24,scale=1920:1080','-start_number','0','-y',str(in_dir/'%04d.png')])
    frames=sorted(in_dir.glob('*.png'))
    if len(frames)!=108: raise RuntimeError(f"Expected 108 S22 frames to patch, got {len(frames)}")
    # Coordinates are tracked against the reviewed 960x540 samples; the encoded frames are 1920x1080.
    key_t=np.array([0.0,0.5,1.5,2.5,3.0,3.5,4.0,4.5],dtype=float)
    key_x=np.array([367,343,305,237,190,124,42,-18],dtype=float)
    key_y_top=np.array([90,82,65,48,45,42,35,25],dtype=float)
    for idx,path in enumerate(frames):
        frame=cv2.imread(str(path),cv2.IMREAD_COLOR)
        if frame is None: raise RuntimeError(f"Cannot read {path}")
        h,w=frame.shape[:2]
        t=idx/24.0
        cx=int(round(np.interp(t,key_t,key_x)*2))
        y_top=int(round(np.interp(t,key_t,key_y_top)*2))
        mask=np.zeros((h,w),dtype=np.uint8)
        # Track only the visible pole and cloth (not the surrounding courtroom); all geometry is image-relative.
        if cx > -20:
            cv2.line(mask,(cx,y_top),(cx,520),255,5,lineType=cv2.LINE_AA)
            cloth_top=int(round(70*2))
            cloth_bottom=int(round(258*2))
            poly=np.array([[(cx-44,cloth_top),(cx+48,cloth_top+20),(cx+44,cloth_bottom),(cx-40,cloth_bottom-16)]],dtype=np.int32)
            cv2.fillPoly(mask,poly,255)
            mask=cv2.dilate(mask,np.ones((5,5),dtype=np.uint8),iterations=1)
        cleaned=cv2.inpaint(frame,mask,6,cv2.INPAINT_TELEA)
        dest=fixed_dir/path.name
        if not cv2.imwrite(str(dest),cleaned,[cv2.IMWRITE_PNG_COMPRESSION,2]):
            raise RuntimeError(f"Cannot write {dest}")
    s22=work/'s22-corrected.mp4'
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','24','-start_number','0','-i',str(fixed_dir/'%04d.png'),
         '-frames:v','108','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(s22)])

    # S25's generated clip starts a dissolve/ghost transition after 2.5 s. Keep its clean reporters,
    # then extend the last clean frame with a restrained 5% Ken Burns move to retain a six-second slot.
    s25a=work/'s25-clean.mp4'
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss','144','-i',str(src),'-t','2.5','-map','0:v:0','-an','-sn',
         '-vf','fps=24,scale=1920:1080','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(s25a)])
    still=work/'s25-clean-still.png'
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss','146.458333','-i',str(src),'-frames:v','1','-vf','scale=1920:1080',str(still)])
    zoom=work/'s25-zoom.mp4'
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-loop','1','-framerate','24','-i',str(still),
         '-vf',"zoompan=z='1+0.05*on/83':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps=24,format=yuv420p",
         '-frames:v','84','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(zoom)])
    s25=work/'s25-corrected.mp4'
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(s25a),'-i',str(zoom),
         '-filter_complex','[0:v]setpts=PTS-STARTPTS,setsar=1[v0];[1:v]setpts=PTS-STARTPTS,setsar=1[v1];[v0][v1]concat=n=2:v=1:a=0[v]',
         '-map','[v]','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(s25)])

    # Rebuild only picture; original AAC narration and timed subtitle stream are stream-copied unchanged.
    output=out/FILM_NAME
    graph=(
      '[0:v]split=3[o1][o2][o3];'
      '[o1]trim=start=0:end=126,setpts=PTS-STARTPTS,fps=24,format=yuv420p[a];'
      '[1:v]setpts=PTS-STARTPTS,fps=24,format=yuv420p[b];'
      '[o2]trim=start=130.5:end=144,setpts=PTS-STARTPTS,fps=24,format=yuv420p[c];'
      '[2:v]setpts=PTS-STARTPTS,fps=24,format=yuv420p[d];'
      '[o3]trim=start=150:end=180,setpts=PTS-STARTPTS,fps=24,format=yuv420p[e];'
      '[a][b][c][d][e]concat=n=5:v=1:a=0,drawtext=fontfile='+str(a.fontfile)+':textfile='+str(watermark)+
      ':fontcolor=white:fontsize=34:box=1:boxcolor=black@0.58:boxborderw=12:x=40:y=34,setsar=1[vout]'
    )
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(src),'-i',str(s22),'-i',str(s25),
         '-filter_complex',graph,'-map','[vout]','-map','0:a:0','-map','0:s:0',
         '-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','copy','-c:s','copy',
         '-t','180','-movflags','+faststart','-metadata:s:s:0','language=zho',str(output)])
    report={
        'status':'post-production candidate; human visual inspection pending',
        'source_film':src.name,
        'repairs':[
            {'shot':'S22','method':'tracked OpenCV Telea inpainting of visible flag and pole, no generative calls'},
            {'shot':'S25','method':'retain clean 2.5 seconds and continue the shot with a subtle 5% Ken Burns move from the last clean frame'},
            {'scope':'full film','method':'persistent top-left AI reenactment disclaimer: AI动画情景重现·非真实影像'},
        ],
        'audio':'copied unchanged from approved narrated master',
        'subtitle':'copied unchanged from approved 30-cue SRT stream',
        'agnes_calls':0,
        'needs_human_review':['S22 inpainting edges throughout 126.0-130.5s','S25 2.5s cut and still-frame continuation','watermark readability at all 30 shot centers'],
    }
    # Avoid any implication of approval: this is a candidate awaiting a person viewing the evidence.
    (work/'repair-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f"REPAIR_CANDIDATE_READY {output}",flush=True)
    return 0

if __name__=='__main__':
    try: raise SystemExit(main())
    except (RuntimeError,OSError,ValueError,subprocess.CalledProcessError) as exc:
        print(f"SAFE_STOP: {exc}",flush=True)
        raise SystemExit(2)
