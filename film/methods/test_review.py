"""Test local playback, cue jumps, search, switching voices and phone-width layout in Chromium."""
from playwright.sync_api import sync_playwright,expect
from story import *
from pathlib import Path
import time,json,subprocess,shutil,os,sys,wave,tempfile

def run(root=OUT):
    root=Path(root)
    TEMP.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p, tempfile.TemporaryDirectory(dir=TEMP) as td:
        errors=[];net=[]
        browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM',shutil.which('chromium')),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
        page=browser.new_page(viewport={'width':1440,'height':960},locale='zh-CN')
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda req:net.append(req.url) if req.url.startswith('http') and not req.url.startswith('https://review.test/') else None)
        page.on('console',lambda msg:print(msg.type,msg.text) if msg.type=='error' else None)
        # Serve the three fixtures in-process with byte ranges. No live web server.
        def serve(route):
            url=route.request.url
            if url=='https://review.test/':return route.fulfill(status=200,content_type='text/html; charset=utf-8',body=(root/'index.html').read_text())
            if url=='https://review.test/408-cover.png':return route.fulfill(status=200,content_type='image/png',path=root/'408-cover.png')
            if url=='https://review.test/408-proxy.mp4':
                f=root/'408-proxy.mp4'
                n=f.stat().st_size
                ran=route.request.headers.get('range','bytes=0-')[6:].split('-')
                lo=int(ran[0]);hi=min(n-1,int(ran[1] or n-1))
                with f.open('rb') as stream:stream.seek(lo);body=stream.read(hi+1-lo)
                return route.fulfill(status=206,content_type='video/mp4',body=body,headers={'Accept-Ranges':'bytes','Content-Length':str(len(body)),'Content-Range':f'bytes {lo}-{hi}/{n}'})
            return route.abort()
        page.route('**/*',serve)
        page.set_default_timeout(5500)
        page.goto('https://review.test/')
        js=page.evaluate
        def ready(expression,timeout=12500):
            start=time.monotonic()
            while not js(expression):
                page.wait_for_timeout(32)
                if (time.monotonic()-start)*1000>timeout:
                    raise AssertionError((expression,js("[v.paused, v.currentTime,v.readyState, v.error?.message, sound, a.currentTime, a.duration]")))

        print('MP4 status',js("()=>[v.readyState,v.duration,v.error?.message,v.canPlayType('video/mp4; codecs=\"avc1.640028\"')]"))
        ready("v.readyState>0&&v.duration===664",timeout=8000)
        assert not errors,errors
        assert page.locator('#lines button').count()==127
        assert page.locator('#lines h3').count()==28
        for i in (1,10,18,26,32,42,49,60,68,72,98,113,126):
            page.locator(f'#c{i}').click()
            ready("!v.seeking && v.readyState>=2")
            assert abs(js('v.currentTime')-CUES[i].start/FPS)<.001,(js('v.currentTime'),i)
            expect(page.locator('#sub')).to_have_text(CUES[i].text)
            expect(page.locator('#voice')).to_have_text(CUES[i].speak)
            if i==68:page.screenshot(path=TEMP/'review-wide.png',full_page=True)
        page.locator('#withSub').uncheck()
        expect(page.locator('#sub')).to_be_empty()
        page.locator('#withSub').check()
        expect(page.locator('#sub')).to_have_text(CUES[-1].text)
        page.locator('#search').fill('九十六个结果')
        assert page.locator('#lines button').count()==1
        page.locator('#chapter').select_option('研究问题')
        assert page.locator('#lines button').count()==0
        page.locator('#search').fill('')
        assert page.locator('#lines button').count()==4
        page.locator('#chapter').select_option('')
        page.locator('#c41').click()
        page.locator('#one').click()
        ready('v.paused && limit===null && v.currentTime>200',timeout=12500)
        assert abs(js('v.currentTime')-(CUES[41].stop-1)/FPS)<.001
        page.locator('#prev').click()
        expect(page.locator('#voice')).to_have_text(CUES[40].speak)
        page.locator('#next').click()
        expect(page.locator('#voice')).to_have_text(CUES[41].speak)
        for sec in (2,664):
            file=Path(td)/f'track-{sec}.wav'
            with wave.open(str(file),'wb') as f:
                f.setparams((1,2,8000,0,'NONE','not compressed'));f.writeframes(bytes(16000*sec))
            page.locator('#upload').set_input_files(file)
            if sec==2:
                expect(page.locator('#audionote')).to_contain_text('请选用')
                assert not js('sound')
            else:
                ready('sound',timeout=5000)
                page.locator('#play').click()
                ready('!v.paused && !a.paused && v.currentTime>200')
                assert abs(js('v.currentTime-a.currentTime'))<.18
                page.locator('#play').click()
                page.locator('#detach').click()
                assert not js('sound')
        page.locator('#c68').click()
        ready("v.readyState>=2&&!v.seeking")
        for w,h in [(1536,864),(960,640),(825,700),(820,840),(414,920),(360,760),(320,660)]:
            page.set_viewport_size({'width':w,'height':h})
            assert js('document.documentElement.scrollWidth')<=w,(js('document.documentElement.scrollWidth'),w)
            assert js("document.getElementById('sub').getBoundingClientRect().left>0")
            if w==414:
                js("window.scrollTo(0,0)")
                page.screenshot(path=TEMP/'review-phone.png')
        assert not errors and not net,(errors,net)
        browser.close()
        print('PASS local review: playback, auto-pause, subtitles, full-track preview, search, 320–1536 px')
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else OUT)
