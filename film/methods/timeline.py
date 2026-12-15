"""Generate every handoff from one integer-frame clock. No synthesized speech."""
from story import SC,CUES,TOTAL,W,H,FPS,KIT,OUT,ROOT,SR,TEMP,units
import json,csv,math,shutil,subprocess
from pathlib import Path

def parts(f):
    s,fr=divmod(f,FPS)
    return s//3600,s//60%60,s%60,fr

def smpte(f):return '%02d:%02d:%02d:%02d'%parts(f)
def stamp(f,sep='.'):
    h,m,s,r=parts(f)
    return f'{h:02d}:{m:02d}:{s:02d}{sep}{r*40:03d}'
def asstamp(f):
    h,m,s,r=parts(f);return f'{h}:{m:02d}:{s:02d}.{4*r:02d}'
def write_csv(name,keys,data):
    with (KIT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(keys);w.writerows(data)
def dump(name,text):
    (KIT/name).write_text(text,encoding='utf8')
def ass_export():
    from studio import metrics
    ass="""[Script Info]
Title: 408 预测研究｜公式、回测与基线比较
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
WrapStyle: 2
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Noto Sans CJK SC,70,&H00F7F9F5,&H00F7F9F5,&H0010202C,&H0010202C,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Box,Noto Sans CJK SC,60,&H00192712,&H00192712,&H00192712,&H00192712,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    for cue in CUES:
        start,stop=asstamp(cue.start),asstamp(cue.stop)
        w=math.ceil(metrics(cue.text,49,'bold')[1])+92
        assert w<1650,(cue.text,w)
        x=int((W-w)/2)
        def shape(q,left,right,color,y0=898,y1=998):
            return f'Dialogue: {q},{start},{stop},Box,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\bord0\\shad0\\1c&H{color}&\\fad(80,80)}}m {left} {y0} l {right} {y0} {right} {y1} {left} {y1}{{\\p0}}\n'
        ass+=shape(0,x,W-x,'27190B')
        ass+=shape(1,x,x+7,'BDE359',898,998)
        ass+=f'Dialogue: 2,{start},{stop},Caption,,0,0,0,,{{\\an5\\pos(960,947)\\fad(80,80)}}{cue.text}\n'
    dump('408-styled.ass',ass)

def make():
    KIT.mkdir(parents=True,exist_ok=True)
    TEMP.mkdir(parents=True,exist_ok=True)
    for filename in ['使用说明.txt','给配音AI的说明.txt','attach_voice.py']:
        shutil.copyfile(ROOT/'film'/'methods'/'templates'/filename,KIT/filename)
    srt='';tts_srt='';job_rows=[];vtt='WEBVTT\n\n';txt='';labels='';scene_tsv=[];actor=[];all_chapters=[];all_utterances=[]
    edl=['TITLE: CS408_METHODS','FCM: NON-DROP FRAME','']
    groups=[]
    for scene in SC:
        ss=scene.start;se=scene.end
        if not groups or groups[-1][1]!=scene.chapter:groups.append((ss,scene.chapter))
        one=scene.cues[0];last=scene.cues[-1]
        para=''.join(c.speak for c in scene.cues)
        parafile=f'S{scene.index:02d}.wav'
        texts=[]
        for c in scene.cues:
            start=c.start;end=c.stop;duration=c.length/FPS
            after=CUES[c.index].start if c.index<len(CUES) else TOTAL
            fn=f'{c.index:03d}.wav'
            srt+=f"{c.index}\n{stamp(start,',')} --> {stamp(end,',')}\n{c.text}\n\n"
            tts_srt+=f"{c.index}\n{stamp(start,',')} --> {stamp(end,',')}\n{c.speak}\n\n"
            job_rows.append(f'{fn}  {stamp(start)} → {stamp(end)}  {duration:.2f} 秒  {c.speak}')
            vtt+=f'{c.index}\n{stamp(start)} --> {stamp(end)}\n{c.text}\n\n'
            labels+=f'{start/FPS:.3f}\t{end/FPS:.3f}\t{c.index:03} {c.text}\n'
            txt+=c.speak+'\n'
            texts.append(c.index)
            actor.append([c.index,scene.index,fn,stamp(start),stamp(end),round(duration,3),round((after-end)/FPS,3),smpte(start),smpte(end),start,end,c.text,c.speak])
            all_utterances.append(dict(id=c.index,scene_id=scene.index,file=fn,start_ms=40*start,end_ms=40*end,start_frame=start,end_frame=end,max_duration_ms=c.length*40,
                                      gap_after_ms=(after-end)*40,subtitle=c.text,voice_text=c.speak))
        scene_tsv.append([scene.index,scene.chapter,scene.name,stamp(ss),stamp(se),round(scene.length/FPS,2),smpte(ss),smpte(se),ss,se,scene.source,scene.direction,one.index,last.index,parafile,stamp(one.start),stamp(last.stop),round((last.stop-one.start)/FPS,2),para])
        all_chapters.append(dict(scene_id=scene.index,chapter=scene.chapter,title=scene.name,start_frame=ss,end_frame=se,
             visual=scene.direction,source=scene.source,cue_ids=texts,file=parafile,voice_in_ms=one.start*40,voice_out_ms=last.stop*40,
             max_duration_ms=40*(last.stop-one.start),voice_text=para))
        edl.extend([f'{scene.index:03d}  AX       V     C        {smpte(ss)} {smpte(se)} {smpte(ss)} {smpte(se)}',
                    '* FROM CLIP NAME: 408-master.mp4',f'* COMMENT: SHOT_{scene.index:02d}', ''])
    dump('408-zh.srt',srt);dump('408-zh.vtt',vtt)
    dump('408-tts.srt',tts_srt)
    instructions=(KIT/'给配音AI的说明.txt').read_text(encoding='utf-8')
    brief=instructions.split('首选逐句配音',1)[0]
    style=instructions.split('朗读风格',1)[1].split('如果只能按镜头处理',1)[0].strip()
    job=(brief+'请按文末的 127 条时间记录配音。每行只念最后一栏的朗读稿，文件名、入点、出点和可用秒数不要念。'
         '以 00:00:00.000 为整轨起点，严格按每行的入点开始，出点前结束。各句之间保留原定停顿。时间格式为时、分、秒和毫秒。'
         '\n\n朗读风格\n'+style+'\n\n文件名　入点 → 出点　可用时长　朗读稿\n')
    dump('408-voice-job.txt',job+'\n'.join(job_rows)+'\n')
    dump('408-voice-lines.txt',txt)
    dump('408-voice-paragraphs.txt','\n\n'.join(x['voice_text'] for x in all_chapters)+'\n')
    dump('408-audacity-labels.txt',labels)
    dump('408-cuts.edl','\n'.join(edl)+'\n')
    dump('408-chapters.txt',''.join(f'{stamp(s)[3:8]} {name}\n' for s,name in groups))
    dump('408-chapters.vtt','WEBVTT\n\n'+''.join(f'{stamp(s)} --> {stamp(groups[j+1][0] if j+1<len(groups) else TOTAL)}\n{name}\n\n' for j,(s,name) in enumerate(groups)))
    dump('408-timeline.json',json.dumps(dict(
        title='408 预测研究｜公式、回测与基线比较',master='408-master.mp4',lang='zh-CN',frames=TOTAL,fps=FPS,format='CFR 25 fps non-drop',
        width=W,height=H,duration_ms=40*TOTAL,audio_sample_rate_hz=SR,start_inclusive=True,end_exclusive=True,
        instructions='优先逐句合成 cues 的 voice_text，保留起始静音和句间停顿。音频文件名按 file，放在 start_ms，时长不超过 max_duration_ms。若按镜头合成，改用 scenes 的 voice_text 与 voice_in_ms。两种方式只选一种。',
        scenes=all_chapters,cues=all_utterances),ensure_ascii=False,indent=2)+'\n')
    write_csv('408-cues.csv',['字幕编号','镜头','音频文件','入点','出点','可用秒数','句后留白秒数','入点时码_25fps','出点时码_25fps','入帧_含','出帧_不含','屏幕字幕','AI朗读文本'],actor)
    write_csv('408-scenes.csv',['镜头','段落','主题','镜头入点','镜头出点','镜头秒数','入点时码_25fps','出点时码_25fps','入帧_含','出帧_不含','依据','画面动作','首句编号','末句编号','整段音频文件','旁白入点','旁白出点','旁白可用秒数','整段旁白'],scene_tsv)
    ass_export()
    print(f'{len(SC)} shots / {len(CUES)} cues / {len(groups)} chapters / {TOTAL/FPS:.2f} seconds')
    print('Max voice rate:',round(max(units(c.speak)*FPS/c.length for c in CUES),2),'characters/s')
    print('Total available speech',sum(c.length for c in CUES)/FPS,'s. Pauses', (TOTAL-sum(c.length for c in CUES))/FPS)
if __name__=='__main__':make()
