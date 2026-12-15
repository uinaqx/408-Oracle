"""Encode the drawings as an edit-friendly silent BT.709 H.264 master."""
from scenes import Board,SC,H,W,FPS,TOTAL,NAVY,AQUA,shot_frame,prog,sk
from story import OUT,TEMP
import sys,subprocess,os,time,math
from pathlib import Path
import argparse,shutil
from PIL import Image

def wipe(a,prev,scene_frame,sc):
    if scene_frame>=12 or prev is None:return
    # Leading paper edge traverses the gap before the first subtitle of each scene.
    f=prog(scene_frame,0,11)
    x=-169+(W+437)*f
    a.c.save()
    path=sk.Path()
    path.moveTo(x,0);path.lineTo(W+200,0);path.lineTo(W+200,H);path.lineTo(x-111,H);path.close()
    a.c.clipPath(path,doAntiAlias=True);a.c.drawImage(prev,0,0)
    a.c.restore()
    shade=(AQUA if a.dark else NAVY)
    if sc.index>1 and SC[sc.index-2].chapter!=sc.chapter:
        a.poly([(x-56,0),(x+55,0),(x-56,H),(x-167,H)],shade)
        a.poly([(x+54,0),(x+63,0),(x-48,H),(x-57,H)],a.hot)
    else:
        a.poly([(x-9,0),(x+18,0),(x-93,H),(x-120,H)],shade)

def frames():
    a=Board();prev=None
    for s in SC:
        for frame in range(s.length):
            t=frame/FPS
            shot_frame(a,s,t)
            if frame<12:wipe(a,prev,frame,s)
            if frame==s.length-1:
                prev=sk.Image.fromarray(a.buf,colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType,copy=True)
            yield s,frame,a
    assert not a.warn,a.warn

def encode():
    folder=OUT
    folder.mkdir(parents=True,exist_ok=True)
    TEMP.mkdir(parents=True,exist_ok=True)
    temp=TEMP/'408-master-part.mp4'
    keys=','.join(f'{s.start/FPS:.3f}' for s in SC)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgra','-s',f'{W}x{H}',
      '-framerate',str(FPS),'-i','pipe:0','-map','0:v','-an','-sn','-dn','-vf',
      'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd,format=yuv420p',
      '-c:v','libx264','-crf','15','-preset','fast','-threads','3','-tune','animation','-profile:v','high',
      '-g','125','-keyint_min','1','-force_key_frames',keys,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
      '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-metadata','title=408 预测研究·方法与回测 · 无字幕母版','-movflags','+faststart','-video_track_timescale','25000',str(temp)]
    begin=time.monotonic()
    job=subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=8388608)
    try:
        for s,j,a in frames():
            if j==0:
                print(f'{s.index:2}  {s.key:14}  {s.start:5} / {TOTAL}  {time.monotonic()-begin:.2f} s',flush=True)
            if j==int(s.length*.68):
                a.sf.makeImageSnapshot().save(str(TEMP/(s.key+'-render.png')),sk.kPNG)
            job.stdin.write(memoryview(a.buf))
    finally:
        job.stdin.close();rc=job.wait()
    if rc:raise RuntimeError(rc)
    shutil.move(temp,folder/'408-master.mp4')
    print('Encoded in',round(time.monotonic()-begin,2),'seconds')
if __name__=='__main__':
    assert TOTAL%FPS==0 and len(SC)==28
    encode()
