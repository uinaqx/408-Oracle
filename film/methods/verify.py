"""Validate clocks, label/data invariants, and decoded pictures. No network required."""
from story import *
import csv, json, re, subprocess, sys
from fractions import Fraction
import numpy as np
from collections import Counter
from timeline import asstamp, stamp, smpte

def rows(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def text(name):
    return (KIT/name).read_text(encoding='utf-8-sig')

def data_audit():
    r=ROOT/'research'
    items=rows(r/'data/items.csv')
    tasks=rows(r/'data/tasks.csv')
    folds=rows(r/'results/folds.csv')
    from evidence import COUNTS,RATE,DELTA,profiles,example_ranks,SLOPE,PE,DIFF,DIST,starts,indices
    assert len(items)==846 and len(tasks)==374 and len({(q['year'],q['q']) for q in tasks})==125
    assert len(list((r/'data/topics.tsv').open(encoding='utf8')))==91
    assert Counter(q['form'] for q in items)=={'S':720,'L':126}
    assert sum(q['first']!=q['second'] for q in items)==15
    assert len(set(q['main'] for q in items))==87
    assert len({(q['year'],q['q']) for q in items})==846
    assert round(((831/846)-PE)/(1-PE),3)==0.982
    assert len(folds)==96
    assert [round(COUNTS[m],2) for m in ['full','mix','last','uniform']]==[284,276,221,168.1]
    assert [round(RATE[k],2) for k in ['full','mix','last']]==[50.35,48.94,39.18]
    assert [tuple(round(d,2) for d in DELTA[k]) for k in ['uniform','recent','last','full']]==[(19.13,64.19),(1.6,3.37),(9.75,24.89),(-1.42,-2.82)]
    assert example_ranks==[4,19] and [round(p[3],4) for p in profiles]==[0.7393,0.1876]
    assert sum(DIST.values())==20000 and int(DIFF[indices[0]].sum())==-7
    assert [round(SLOPE,2),round(100*(.87305963-60/86),1)]==[4.06,17.5]
    assert all(sum(int(r['tied_cutoffs']) for r in rows(ROOT/'research/results/ties.csv') if r['method']==m)==52 for m in ['full'])
    assert [sum(int(r['reversed']) for r in rows(ROOT/'research/results/ties.csv') if r['method']==m) for m in ['full','mix']]==[288,275]
    print('PASS research: 846 questions, 374 linked tasks, 96 method-years, 20,000 paired bootstrap draws')
    
def clocks():
    m=json.loads(text('408-timeline.json'))
    assert m['frames']==TOTAL==16600 and m['fps']==FPS==25 and m['duration_ms']==664000
    assert m['lang']=='zh-CN' and (m['width'],m['height'])==(W,H)
    assert len(m['scenes'])==len(SC)==28 and len(m['cues'])==len(CUES)==127
    srt=text('408-zh.srt').strip().split('\n\n')
    tts=text('408-tts.srt').strip().split('\n\n')
    job=text('408-voice-job.txt').splitlines()[-127:]
    vtt=text('408-zh.vtt').split('WEBVTT\n\n')[1].strip().split('\n\n')
    actor=rows(KIT/'408-cues.csv')
    paragraphs=rows(KIT/'408-scenes.csv')
    marks=text('408-audacity-labels.txt').splitlines()
    voices=text('408-voice-lines.txt').splitlines()
    paras=text('408-voice-paragraphs.txt').strip().split('\n\n')
    sub=[s for s in text('408-styled.ass').splitlines() if s.startswith('Dialogue:')]
    edl=[x for x in text('408-cuts.edl').splitlines() if re.match(r'^\d{3} ',x)]
    assert len(srt)==len(vtt)==len(tts)==len(job)==len(actor)==len(voices)==len(marks)==len(sub)//3==127
    assert len(paragraphs)==len(paras)==len(edl)==len(SC)
    assert len(text('408-chapters.txt').strip().splitlines())==text('408-chapters.vtt').count('-->')==8
    assert not re.search('复习|讲题|模拟卷|缓存|TCP|进程|树与|栈|队列|备考|涂卡|子网|知识点|答题',text('408-zh.srt')+text('408-voice-lines.txt')+text('408-scenes.csv'))
    before=0
    for i,c in enumerate(CUES):
        v=m['cues'][i]
        assert v['start_frame']==c.start and v['end_frame']==c.stop and v['id']==c.index==i+1
        assert v['start_ms']==c.start*40 and v['end_ms']==c.stop*40 and v['max_duration_ms']==c.length*40
        assert 5<=c.start-before and 0<c.length and c.stop<TOTAL
        assert v['file']==f'{i+1:03}.wav'
        assert not re.search(r'[0-9%]',v['voice_text']) and units(c.speak)*FPS/c.length<=4.05
        assert v['subtitle']==c.text==actor[i]['屏幕字幕'] and v['voice_text']==c.speak==actor[i]['AI朗读文本']==voices[i]
        assert actor[i]['入点时码_25fps']==smpte(c.start) and actor[i]['出点时码_25fps']==smpte(c.stop)
        assert marks[i]==f'{c.start/FPS:.3f}\t{c.stop/FPS:.3f}\t{i+1:03} {c.text}'
        for lines,sep in [(srt,','),(vtt,'.')]:
            assert lines[i].splitlines()==[str(i+1),stamp(c.start,sep)+' --> '+stamp(c.stop,sep),c.text]
        assert tts[i].splitlines()==[str(i+1),stamp(c.start,',')+' --> '+stamp(c.stop,','),c.speak]
        assert job[i]==f'{i+1:03d}.wav  {stamp(c.start)} → {stamp(c.stop)}  {c.length/FPS:.2f} 秒  {c.speak}'
        for layer in range(3):
            assert sub[3*i+layer].startswith(f'Dialogue: {layer},{asstamp(c.start)},{asstamp(c.stop)},')
        assert sub[3*i+2].endswith(c.text)
        assert v['gap_after_ms']==40*((CUES[i+1].start if i<126 else TOTAL)-c.stop)
        before=c.stop
    assert CUES[0].start==19 and TOTAL-CUES[-1].stop==57
    assert sum(x.length for x in CUES)*40==598760
    for i,sc in enumerate(SC):
        v=m['scenes'][i]
        assert (sc.start,sc.end)==(v['start_frame'],v['end_frame'])
        assert sc.start==(SC[i-1].end if i>0 else 0)
        assert v['voice_in_ms']==40*sc.cues[0].start and v['voice_out_ms']==40*sc.cues[-1].stop
        assert sc.cues[0].start-sc.start>=15
        assert v['voice_text']==paras[i]==paragraphs[i]['整段旁白']==''.join(c.speak for c in sc.cues)
        assert edl[i].split()[-4:]==[smpte(sc.start),smpte(sc.end)]*2
    print('PASS timing: 16600 frames, 127 caption/TTS pairs, 28 shots, 8 chapters, aligned in all exports')

def media(name):
    path=OUT/f'408-{name}.mp4'
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(path)]))
    assert len(data['streams'])==1, 'No audio or embedded subtitle track should be present'
    video=data['streams'][0]
    assert video['codec_type']=='video' and video['codec_name']=='h264' and video['pix_fmt']=='yuv420p'
    assert (video['width'],video['height'])==((1280,720) if name=='proxy' else (W,H))
    assert int(video['nb_frames'])==TOTAL and Fraction(video['duration'])*FPS==TOTAL and Fraction(video['start_time'])==0
    assert all(Fraction(video[k])==FPS for k in ['avg_frame_rate','r_frame_rate'])
    assert all(video[k]=='bt709' for k in ['color_space','color_transfer','color_primaries'])
    assert Fraction(data['format']['duration'])==664
    packets=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','packet=pts,duration,flags','-of','json',str(path)]))['packets']
    step=Fraction(1,FPS)/Fraction(video['time_base'])
    assert len(packets)==TOTAL and sorted(p['pts'] for p in packets)==[int(step)*i for i in range(TOTAL)]
    assert all(p['duration']==step for p in packets)
    keyframes={p['pts'] for p in packets if 'K' in p['flags']}
    assert all(s.start*step in keyframes for s in SC)
    with path.open('rb') as f:
        meta=f.read(1<<20)
    assert 0<meta.index(b'moov')<meta.index(b'mdat')
    print('PASS stream',name,video['width'],'x',video['height'],'BT.709 H.264 silent, 25 CFR, all cuts keyed, 664.000 s',flush=True)
    # Decode all frames. At 1080p the validated region is y=888...1019, including box/text.
    # On the proxy the same band is sampled at exactly 2/3 the original coordinates.
    area='crop=1280:88:0:592' if name=='proxy' else 'crop=1920:132:0:888'
    cmd=['ffmpeg','-v','error','-xerror','-threads','2','-i',str(path),'-an','-filter_threads','1','-vf',area+',scale=640:44:flags=area,format=gray','-pix_fmt','gray','-f','rawvideo','pipe:1']
    visible=np.zeros(TOTAL,dtype=bool)
    span=np.zeros(TOTAL,dtype=int)
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=2**20) as dec:
        for idx in range(TOTAL):
            a=np.frombuffer(dec.stdout.read(640*44),np.uint8)
            if a.size!=640*44:raise ValueError(f'{name}: failed decode at {idx}')
            frame=a.reshape(44,640)
            span[idx]=int(frame.max())-int(frame.min())
            visible[idx]=span[idx]>155
            if name=='captioned' and visible[idx] and np.ptp(frame[:,10:28])<45:
                # The safe margins on both sides stay unoccupied even on the longest line.
                if not any(s.start<=idx<s.start+12 for s in SC):
                    assert np.ptp(frame[:,:46])<=50 and np.ptp(frame[:,-46:])<=50,idx
        assert dec.stdout.read(1)==b'' and dec.wait()==0
    cuts=np.zeros(TOTAL,dtype=bool)
    for sc in SC[1:]:cuts[sc.start:sc.start+12]=1
    expected=np.zeros(TOTAL,dtype=bool)
    allowed=np.zeros(TOTAL,dtype=bool)
    if name=='captioned':
        for cue in CUES:
            expected[cue.start+2:cue.stop-1]=1
            allowed[cue.start:cue.stop]=1
            assert visible[(cue.start+cue.stop)//2],cue.index
        assert np.logical_not(cuts & allowed).all()
    absent=np.where(expected & ~visible)[0];excess=np.where(~allowed & ~cuts & visible)[0]
    assert len(absent)==0 and len(excess)==0,(absent[:10],excess[:10])
    print('PASS pictures',name,'decoded',TOTAL,'frames. Missing full-strength subtitle frames',len(absent),'/ unexpected caption frames outside cuts',len(excess),flush=True)

if __name__=='__main__':
    data_audit();clocks()
    for name in sys.argv[1:]:
        media(name)
