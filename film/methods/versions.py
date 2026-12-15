"""Make both the subtitled public copy and a lighter copy of the text-free narration area."""
from pathlib import Path
import subprocess, shutil, time, sys
from story import ROOT, TEMP, OUT, SC, FPS, TOTAL

def encode_variant(label,filter_,title,crf,preset):
    temp=TEMP/f'{label}-part.mp4'
    keys=','.join(f'{s.start/FPS:.3f}' for s in SC)
    command=['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(OUT/'408-master.mp4'),
             '-map','0:v:0','-an','-sn','-dn','-vf',filter_,
             '-c:v','libx264','-crf',str(crf),'-preset',preset,'-threads','3','-tune','animation','-profile:v','high',
             '-pix_fmt','yuv420p','-g','125','-keyint_min','1','-force_key_frames',keys,
             '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
             '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709',
             '-metadata','title=408 预测研究·方法与回测 · '+title,'-movflags','+faststart','-video_track_timescale','25000',str(temp)]
    t=time.monotonic()
    print('Encoding',label,flush=True)
    subprocess.run(command,cwd=ROOT,check=True)
    dest=OUT/f'408-{label}.mp4'
    shutil.move(temp,dest)
    print(f'{label} {dest.stat().st_size/1000000:.2f} MB, {time.monotonic()-t:.2f} seconds',flush=True)

def cover():
    """Extract title frame before captioning. Identical to the in-film title."""
    t=(SC[0].end-39)/FPS
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(t),
        '-i',str(OUT/'408-master.mp4'),'-frames:v','1','-an','-update','1',str(OUT/'408-cover.png')],check=True)
if __name__=='__main__':
    TEMP.mkdir(parents=True,exist_ok=True)
    modes=sys.argv[1:] or ['cover','captioned','proxy']
    assert set(modes)<=set(['cover','captioned','proxy'])
    if 'cover' in modes:cover()
    if 'captioned' in modes:
        encode_variant('captioned','ass=research-video/voice/408-styled.ass','中文字幕版',16,'fast')
    if 'proxy' in modes:
        encode_variant('proxy','scale=1280:720:flags=lanczos+accurate_rnd','配音对时小样',23,'medium')
