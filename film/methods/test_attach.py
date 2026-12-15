"""Use isolated non-speech test signals to measure placement and guard against truncation."""
from story import KIT, TEMP, OUT, TOTAL, FPS, SR
from pathlib import Path
import subprocess, tempfile, json, wave, sys
from struct import pack

def clip(path, raw):
    with wave.open(str(path),'wb') as f:
        f.setparams((1,2,SR,0,'NONE','not compressed'));f.writeframes(raw)

def run(*args,expect=True):
    result=subprocess.run([sys.executable,str(KIT/'attach_voice.py'),*map(str,args)],capture_output=True,text=True)
    if expect:
        assert result.returncode==0,(args,result.stderr)
        print(result.stdout.strip().splitlines()[0])
    else:
        assert result.returncode!=0,result.stdout
    return result

def test():
    TEMP.mkdir(parents=True,exist_ok=True)
    meta=json.loads((KIT/'408-timeline.json').read_text())
    n=TOTAL*SR//FPS
    with tempfile.TemporaryDirectory(dir=TEMP) as td:
        root=Path(td)
        for kind in ('cues','scenes'):
            folder=root/kind;folder.mkdir()
            expected=bytearray(n*2)
            for j,cue in enumerate(meta[kind],1):
                start=(cue['start_ms'] if kind=='cues' else cue['voice_in_ms'])*48
                end=(cue['end_ms'] if kind=='cues' else cue['voice_out_ms'])*48
                length=(end-start if j%3==0 else 2400)
                audio=pack('<h',1200+j)*length
                expected[start*2:2*(start+length)]=audio
                clip(folder/cue['file'], audio)
            wav=root/(kind+'.wav')
            run(folder,'--mode',kind,'--out',wav)
            with wave.open(str(wav),'rb') as f:
                assert f.getnframes()==n and f.getframerate()==SR and f.getnchannels()==1
                assert f.readframes(n)==expected,'Silence or alignment mismatch'
            assert '已存在' in run(folder,'--mode',kind,'--out',wav,expect=False).stderr
        folder=root/'scenes'
        x=meta['scenes'][0]
        path=folder/x['file']
        clip(path,b'\0\x01'*int(x['max_duration_ms']*48*1.035))
        assert path.name in run(folder,'--mode','scenes','--check',expect=False).stderr
        assert '调速 1 段' in run(folder,'--mode','scenes','--check','--fit','1.08').stdout
        assert '缺失' in run(folder,'--check',expect=False).stderr
        wav=root/'cues.wav';mp4=root/'对时验证.mp4'
        run(wav,'--mode','track','--video',OUT/'408-master.mp4','--out',mp4)
        streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(mp4)]))['streams']
        assert [s['codec_name'] for s in streams]==['h264','aac']
        assert all(abs(float(s['duration'])-664)<0.001 for s in streams)
        assert int(streams[1]['sample_rate'])==SR
        for f in (OUT/'408-master.mp4',mp4):
            digest=subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-map','0:v','-c','copy','-f','hash','-'])
            if f==mp4:assert digest==source_hash
            else:source_hash=digest
        print('PASS 127 cues / 28 scenes / complete 48 kHz track / duration rejection / optional fit / unchanged H.264 stream')
if __name__=='__main__':test()
