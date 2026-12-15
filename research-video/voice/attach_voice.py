#!/usr/bin/env python3
"""把已有旁白按时间轴拼成 WAV，或给静音视频加旁白。只用 Python 3 标准库、FFmpeg 和 FFprobe。"""
import argparse, json, re, shutil, subprocess, sys, tempfile, wave
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
FORMATS = {'.wav', '.mp3', '.flac', '.ogg', '.aac', '.m4a', '.aif', '.aiff', '.opus'}
FF = ['ffmpeg', '-v', 'error', '-nostdin', '-xerror']


def read_clip(path, sample_rate, speed=1):
    args = FF + ['-protocol_whitelist','file,pipe','-i',str(path.resolve()),'-map','0:a:0','-vn','-sn','-dn']
    if speed>1:
        args += ['-af', f'atempo={speed:.8f}']
    return subprocess.check_output(args+['-ar',str(sample_rate),'-ac','1','-c:a','pcm_s16le','-f','s16le','pipe:1'])


def locate(directory, slots):
    if not directory.is_dir():
        raise ValueError('请把分段音频放在一个文件夹中。整轨音频请选择 --mode track。')
    by_id={}
    for p in directory.iterdir():
        if p.is_file() and p.suffix.lower() in FORMATS:
            by_id.setdefault(p.stem.casefold(),[]).append(p)
    selected=[];issues=[]
    for name, start, end in slots:
        files=by_id.get(Path(name).stem.casefold(),[])
        if len(files)!=1:
            issues.append(f'{name}（缺失）' if not files else f'{name}（同名文件不止一个）')
        else:
            selected.append((files[0],start,end))
    if issues:
        raise ValueError('请核对音频文件名\n'+'、'.join(issues))
    return selected


def check_video(path, meta):
    if not path.is_file():raise ValueError(f'找不到视频 {path}')
    stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
          '-show_entries','stream=duration,nb_frames,avg_frame_rate','-of','json',str(path.resolve())]))['streams']
    if not stream:raise ValueError('未发现视频轨道。')
    v=stream[0]
    if (Fraction(v['avg_frame_rate'])!=meta['fps'] or int(v.get('nb_frames',0))!=meta['frames']
        or abs(float(v.get('duration',0))*1000 - meta['duration_ms'])>1):
        raise ValueError('指定视频与时间轴的时长、帧率或帧数不一致。请使用同包 MP4。')


def collect(meta, path, mode, max_speed):
    """Read durations after decoding. Never shorten a clip by discarding its end."""
    sr=meta['audio_sample_rate_hz']; total=meta['duration_ms']
    if sr!=48000 or total<=0 or total>3600000:
        raise ValueError('时间轴采样率或时长无效。')
    if mode=='track':
        if not path.is_file():
            raise ValueError('整轨模式需要一个已包含片头和句间停顿的音频文件。')
        clips=[(path,0,total)]
    elif mode=='scenes':
        clips=locate(path,[(s['file'],s['voice_in_ms'],s['voice_out_ms']) for s in meta['scenes']])
    else:
        clips=locate(path,[(c['file'],c['start_ms'],c['end_ms']) for c in meta['cues']])
    if not clips:raise ValueError('时间轴为空。')
    samples_per_ms=sr//1000
    mix=bytearray(total*samples_per_ms*2)
    prev=0;problems=[];changes=0
    for filename,start,end in clips:
        if not (0<=prev<=start<end<=total):
            raise ValueError(f'{filename.name} 时段有重叠或越界。')
        prev=end
        offset=start*samples_per_ms*2; limit=(end-start)*samples_per_ms*2
        audio=read_clip(filename,sr)
        if not audio:
            problems.append(f'{filename.name} 为空。')
            continue
        if mode!='track' and max_speed>1 and len(audio)>limit:
            ratio=min(max_speed,len(audio)/limit*1.007)
            if len(audio)/limit<=max_speed:
                for _ in range(3):
                    faster=read_clip(filename,sr,ratio)
                    if 0<len(faster)<=limit:
                        audio=faster;changes+=1
                        print(f'{filename.name} 调速至 {ratio:.3f} 倍。')
                        break
                    if ratio>=max_speed:break
                    ratio=min(max_speed,ratio*1.012)
        if len(audio)>limit:
            problems.append(f'{filename.name} 时长 {len(audio)/sr/2:.4f} 秒，可用 {(end-start)/1000:.3f} 秒。')
            continue
        mix[offset:offset+len(audio)]=audio
    if problems:
        raise ValueError('请检查以下片段，未截断或覆盖任何音频\n'+'\n'.join(problems))
    print(f'已核对 {len(clips)} 段，调速 {changes} 段。总时间轴 {total/1000:.3f} 秒。')
    return mix


def produce(path,meta,audio,video):
    sr=meta['audio_sample_rate_hz']
    path=path.resolve()
    if path.suffix.lower() not in {'.wav','.mp4'}:raise ValueError('输出文件扩展名应为 .wav 或 .mp4。')
    if path.exists():raise ValueError('输出文件已存在，请换一个文件名。')
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        f=Path(tmp)/'track.wav'
        with wave.open(str(f),'wb') as wf:
            wf.setparams((1,2,sr,0,'NONE','not compressed'));wf.writeframes(audio)
        if path.suffix.lower()=='.mp4':
            check_video(video, meta)
            dest=Path(tmp)/'joined.mp4'
            subprocess.run(FF+['-n','-i',str(video.resolve()),'-i',str(f),'-map','0:v:0','-map','1:a:0',
                 '-c:v','copy','-c:a','aac','-b:a','160k','-metadata','title=408 预测研究·方法与回测',
                 '-movflags','+faststart',str(dest)],check=True)
            check_video(dest, meta)
        else:
            dest=f
        with dest.open('rb') as src,path.open('xb') as out:
            shutil.copyfileobj(src,out)
    print(f'已输出 {path}')


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path,help='音频文件夹。选 track 时传入整轨音频路径。')
    p.add_argument('--mode',choices=['cues','scenes','track'],default='cues',help='默认逐句，也可按镜头或整轨。')
    p.add_argument('--timeline',type=Path,default=HERE/'408-timeline.json')
    p.add_argument('--video',type=Path,help='如果输出 MP4，请指定要配音的 MP4 视频。')
    p.add_argument('--out',type=Path,help='新的 .wav 或 .mp4 路径。')
    p.add_argument('--check',action='store_true',help='仅核对数量和时长，不生成输出文件。')
    p.add_argument('--fit',type=float,default=1.0,help='可选最大加速倍数，允许 1.00 至 1.15。默认不调速。')
    args=p.parse_args(argv)
    if not args.check and not args.out:p.error('请给出 --out 或选用 --check。')
    if not (1<=args.fit<=1.15):p.error('--fit 的取值范围为 1.00 至 1.15。')
    if args.mode=='track' and args.fit!=1:p.error('整轨模式不调速，避免整片错位。')
    if not shutil.which('ffmpeg'):p.error('需要安装 FFmpeg 并加入 PATH。')
    if args.out and args.out.suffix.casefold()=='.mp4' and not args.check:
        if not args.video:p.error('输出 MP4 时要指定 --video。')
        if not shutil.which('ffprobe'):p.error('输出 MP4 还需 FFprobe。')
    meta=json.loads(args.timeline.read_text(encoding='utf-8-sig'))
    audio=collect(meta,args.input,args.mode,args.fit)
    if not args.check:produce(args.out,meta,audio,args.video)


if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,KeyError,subprocess.CalledProcessError) as ex:
        print(f'无法完成合成。{ex}',file=sys.stderr)
        sys.exit(1)
