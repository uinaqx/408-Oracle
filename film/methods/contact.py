"""Build compact proof sheets of the encoded presentation for visual checks."""
from story import *
from PIL import Image, ImageDraw
import subprocess
pts=sorted([(c.start+int(c.length*.71),c.index) for c in CUES])
sel="select='"+'+'.join('('+'+'.join(f'eq(n,{pt})' for pt,idx in pts[i:i+16])+')' for i in range(0,len(pts),16))+"',scale=400:226:flags=lanczos,format=rgb24"
p=subprocess.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(OUT/'408-captioned.mp4'),'-an','-filter_threads','1','-vf',sel,'-fps_mode','passthrough','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)
for i,(stamp,index) in enumerate(pts):
    nx=3;ny=5
    if i%(nx*ny)==0:
        img=Image.new('RGB',(nx*404,ny*230),'#58636a')
    buf=p.stdout.read(400*226*3)
    shot=Image.frombytes('RGB',(400,226),buf)
    draw=ImageDraw.Draw(shot)
    draw.rectangle((0,0,25,14),fill='#e98234')
    draw.text((2,1),str(index),fill='#111111')
    img.paste(shot,(i%nx*404,(i//nx%ny)*230))
    if (i+1)%(nx*ny)==0 or i==len(pts)-1:
        img.crop((0,0,nx*404,(1+(i//nx)%ny)*230)).save(TEMP/('proof-%02d.png'%(i//(nx*ny))))
        print('Checked up to',index,flush=True)
assert not p.stdout.read(1) and p.wait()==0
