"""Frame-accurate 2D motion graphics. All artwork and live charts are drawn at render time."""
from story import ROOT,TEMP,H,W,SC,FPS,TOTAL
import numpy as np
import skia as sk
import math
import csv
from functools import lru_cache
from contextlib import contextmanager
from collections import defaultdict,Counter
from pathlib import Path
import os

from evidence import *
from matplotlib.mathtext import MathTextParser
from matplotlib.font_manager import FontProperties
# Hex text values are converted to unpremultiplied ARGB at the paint boundary.
NAVY='091D2A'; LNAVY='103243'; SEA='1B4956'; AQUA='6DE5C5'; DEEP='027665'; SEA2='005C58'
MIST='B5DBD5'; PAPERWHITE='F7F5EB'; INK='0F2B39'; PLAT='E6E6DA'; GRAY='58717A'
WARM='FFB37B'; AMBER='B34A1C'; STEEL='94B2BA'; WHITE='FFFFFF'; BONE='EAEBDD'; BLUE='8AC9EA'
SCHEME_DARK=dict(bg=NAVY,fg=PAPERWHITE,mute='A3C0C8',accent=AQUA,hot=WARM,line='365362',surface='173746',bar='224655')
SCHEME_LIGHT=dict(bg=PAPERWHITE,fg=INK,mute='4F6670',accent=DEEP,hot=AMBER,line='C4D1CA',surface='E7EDE5',bar='DBE6DF')
DARK={'cold','extract','kappa','roll','expectation','weight','allocation','ranking','relatives','paired','bootstrap','sensitive','lens','brier','shrink','audit','final'}
FONTDIR=os.environ.get('408_FONT_DIR','/usr/share/fonts')
FACE={}
for face,(pth,ix) in {
    'cn':('opentype/noto/NotoSansCJK-Regular.ttc',2),
    'bold':('opentype/noto/NotoSansCJK-Bold.ttc',2),
    'serif':('opentype/noto/NotoSerifCJK-Bold.ttc',2),
    'regser':('opentype/noto/NotoSerifCJK-Regular.ttc',2),
    'num':('truetype/dejavu/DejaVuSansCondensed-Bold.ttf',0),
    'mono':('truetype/liberation/LiberationMono-Regular.ttf',0),
    'monob':('truetype/liberation/LiberationMono-Bold.ttf',0),
    'latin':('truetype/liberation/LiberationSans-Regular.ttf',0),
    'heavy':('truetype/liberation/LiberationSans-Bold.ttf',0),
}.items():
    path=Path(FONTDIR)/pth
    assert path.exists(),path
    FACE[face]=sk.Typeface.MakeFromFile(str(path),ix)

def clamp(x):return min(1,max(0,x))
def ease(t):
    t=clamp(t);return t*t*(3-2*t)
def prog(t,start=0,dur=.7):return ease((t-start)/dur)
def out(t,start=0,dur=.75):return 1-(1-clamp((t-start)/dur))**3
def both(t,start,stop,fade=.45):return prog(t,start,fade)*(1-prog(t,stop-fade,fade))
def lerp(a,b,x):return a+(b-a)*x
def mix(a,b,x):
    A=int(a,16);B=int(b,16)
    return ''.join('%02X'%int(lerp((A>>j)&255,(B>>j)&255,clamp(x))) for j in [16,8,0])
def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def col(c,a=1):return (int(round(255*clamp(a)))<<24)|int(c,16)

@lru_cache(1024)
def font(f,size):
    z=sk.Font(FACE[f],size)
    z.setEdging(sk.Font.Edging.kAntiAlias)
    z.setHinting(sk.FontHinting.kNone);z.setSubpixel(True)
    return z

@lru_cache(16000)
def metrics(s,size,face):
    f=font(face,size)
    width=f.measureText(s)
    if 0 in f.textToGlyphs(s):raise ValueError(f'No glyph for a character of {s!r} in {face}')
    return sk.TextBlob.MakeFromString(s,f),width

@lru_cache(4096)
def paint(c,a=255,stroke=0,roundcap=True):
    p=sk.Paint(Color=(a<<24)|int(c,16),AntiAlias=True)
    if stroke:
        p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(stroke)
        if roundcap:p.setStrokeCap(sk.Paint.kRound_Cap);p.setStrokeJoin(sk.Paint.kRound_Join)
    return p

def pen(c,a=1,sw=0,r=True):return paint(c,round(clamp(a)*255),sw,r)

def background(dark):
    sf=sk.Surface(W,H); cv=sf.getCanvas()
    if dark:
        bg=sk.GradientShader.MakeRadial((1540,105),1920,[col('143544'),col('0C2332'),col('091B29')],[0,.5,1])
    else:
        bg=sk.GradientShader.MakeLinear([(70,0),(1750,1080)],[col('FBFAF3'),col('F3F2E8')])
    cv.drawPaint(sk.Paint(Shader=bg))
    # Restrained halftone print texture, not temporally randomized.
    for y in range(34,H,40):
        for x in range(31,W,40):
            cv.drawCircle(x,y,1.05,pen('82D4CE' if dark else '638674',.085 if dark else .1))
    return sf.makeImageSnapshot()
BG={d:background(d) for d in (True,False)}

class Board:
    def __init__(self):
        self.buf=np.zeros((H,W,4),dtype=np.uint8)
        self.sf=sk.Surface.MakeRasterDirect(sk.ImageInfo.MakeN32Premul(W,H),self.buf)
        self.c=self.sf.getCanvas()
        self.warn=set();self.record=False;self.bboxes=[]
    def ready(self,scene,t):
        self.scene=scene;self.t=t;self.dark=scene.key in DARK
        self.__dict__.update(SCHEME_DARK if self.dark else SCHEME_LIGHT)
        self.c.drawImage(BG[self.dark],0,0)
        self.bboxes=[]
    def q(self,i):return self.scene.cue(i)
    def step(self,i,offset=0,duration=.7):return prog(self.t,self.q(i)+offset,duration)
    def local(self,i):return self.t-self.q(i)
    def phase(self,i,lo=0,hi=1):
        a=self.q(i);b=self.scene.gone(i);return prog(self.t,a+(b-a)*lo,(b-a)*(hi-lo))
    def tx(self,s,x,y,size,clr=None,face='cn',anchor='left',a=1,limit=None):
        if a<.005:return 0
        s=str(s)
        blob,meas=metrics(s,size,face)
        if limit and meas>limit:
            p2=max(1,round(size*limit/meas-.4))
            if p2/size<.86:self.warn.add((self.scene.key,s,size,p2))
            size=p2;blob,meas=metrics(s,size,face)
        x-=meas*({'left':0,'center':.5,'right':1}[anchor])
        base=y+(size*.365 if face in ('bold','cn','regser','serif') else size*.348)
        if self.record and a>.7:
            self.bboxes.append((x,y-size*.5,x+meas,y+size*.5,s,face,size))
        self.c.drawTextBlob(blob,x,base,pen(clr or self.fg,a))
        return meas
    def box(self,x,y,w,h,c=None,a=1,r=0,sw=0):
        if a<=.001 or w<=.01 or h<=.01:return
        p=pen(c or self.line,a,sw)
        if r:self.c.drawRoundRect(rect(x,y,w,h),r,r,p)
        else:self.c.drawRect(rect(x,y,w,h),p)
    def dot(self,x,y,r,c=None,a=1,sw=0):
        if r>.01 and a>.001:self.c.drawCircle(x,y,r,pen(c or self.accent,a,sw))
    def line_(self,x,y,x2,y2,c=None,sw=2,a=1):
        if a>.001:self.c.drawLine(x,y,x2,y2,pen(c or self.line,a,sw,True))
    def arc(self,x,y,r,ang,deg,c,sw=5,a=1):
        if abs(deg)>.02:self.c.drawArc(rect(x-r,y-r,2*r,2*r),ang,deg,False,pen(c,a,sw))
    def poly(self,pts,c,a=1,sw=0,close=True):
        if a<=.001:return
        path=sk.Path();path.moveTo(*pts[0])
        for xy in pts[1:]:path.lineTo(*xy)
        if close:path.close()
        self.c.drawPath(path,pen(c,a,sw))
    def arrow(self,x,y,xx,yy,c=None,sw=3,a=1,head=13):
        c=c or self.accent
        d=math.hypot(xx-x,yy-y)
        if d<head or a<=.001:return
        co=(xx-x)/d;si=(yy-y)/d; b=head*.54
        px=xx-co*head;py=yy-si*head
        self.line_(x,y,px+co*1,py+si*1,c,sw,a)
        self.poly([(xx,yy),(px-si*b,py+co*b),(px+si*b,py-co*b)],c,a)
    def dash(self,x,y,X,Y,c=None,sw=2,a=1,dash=11):
        n=int(math.hypot(X-x,Y-y)/dash)
        for i in range(0,n,2):
            self.line_(lerp(x,X,i/n),lerp(y,Y,i/n),lerp(x,X,(i+1)/n),lerp(y,Y,(i+1)/n),c,sw,a)
    def cross(self,x,y,r=8,c=None,a=1):
        self.line_(x-r,y-r,x+r,y+r,c,3,a);self.line_(x-r,y+r,x+r,y-r,c,3,a)
    def tick(self,x,y,r=12,c=None,a=1,sw=4):
        self.poly([(x-r,y),(x-r*.2,y+r*.72),(x+r*1.15,y-r*.77)],c or self.accent,a,sw,False)
    @contextmanager
    def trans(self,x=0,y=0,angle=0,scale=1):
        self.c.save();self.c.translate(x,y)
        if angle:self.c.rotate(angle)
        if scale!=1:self.c.scale(scale,scale)
        try:yield
        finally:self.c.restore()
    @contextmanager
    def clip(self,x,y,w,h):
        self.c.save();self.c.clipRect(rect(x,y,max(w,.001),max(h,.001)))
        try:yield
        finally:self.c.restore()
    def sign(self,txt,x,y,w=176,bg=None,fg=None,a=1,size=28):
        self.box(x,y-25,w,51,bg or self.accent,a,3)
        self.tx(txt,x+w/2,y,size,fg or self.bg,'bold','center',a,limit=w-15)
    def tag(self,num,x,y,clr=None):
        self.tx('Q'+str(num),x,y,34,clr or self.hot,'monob')
    def title(self,s,subtitle='',size=70):
        f=out(self.t,.08,.86)
        self.tx(s,107,197+24*(1-f),size,self.fg,'serif',a=f,limit=1700)
        if subtitle:
            g=out(self.t,.32,.94)
            self.tx(subtitle,111,290+16*(1-g),36,self.mute,'cn',a=g,limit=1690)
    def base(self):
        # A narrow folio holds context. The lower region below y=870 is always free of artwork labels.
        x=109;y=86
        for i,hh in enumerate([24,40,30,16]):
            self.box(x+13*i,y+17-hh,8,hh,self.accent,1,2)
        self.tx('408',177,84,37,self.fg,'num')
        self.line_(282,66,282,104,self.line,2)
        self.tx('预测研究',309,84,30,self.fg,'bold')
        self.tx(f'{GROUPS.index(self.scene.chapter)+1:02d}',493,85,31,self.accent,'monob')
        self.tx(self.scene.chapter,558,84,30,self.accent,'bold')
        self.tx(self.scene.source,1808,84,26,self.mute,'cn','right')
        self.line_(109,128,1810,128,self.line,2,.85)
        self.foot()
    def foot(self):
        u=(self.scene.start+FPS*self.t)/TOTAL
        self.line_(109,864,1810,864,self.line,2)
        self.line_(109,864,109+u*1701,864,self.accent,4)
        for sc in SC:
            if sc.index==1 or SC[sc.index-2].chapter!=sc.chapter:
                self.dot(109+1701*sc.start/TOTAL,864,5,self.accent if sc.start/TOTAL<=u else self.line)
    def note(self,txt,y=799,delay=.35,clr=None,size=33,x=111):
        f=out(self.t,delay,.62)
        self.box(x,y-16,6,33,clr or self.accent,f)
        self.tx(txt,x+26,y+10*(1-f),size,clr or self.mute,'cn',a=f,limit=1780-x)


# Formula rasterization is resolution independent until compositing. Use STIX mathematical glyphs.
MATH=MathTextParser('agg')
@lru_cache(500)
def letterpress(expr,fs,clr):
    supersample=2
    params=FontProperties(size=fs,math_fontfamily='stix')
    q=MATH.parse('$'+expr+'$',dpi=72*supersample,prop=params)
    mask=np.array(q.image,dtype=np.uint8)
    h,w=mask.shape
    rgba=np.zeros((h,w,4),np.uint8)
    rgb=np.frombuffer(bytes.fromhex(clr),np.uint8)
    rgba[:,:,:3]=rgb
    rgba[:,:,3]=mask
    im=sk.Image.fromarray(rgba,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kUnpremul_AlphaType,copy=True)
    return im,w/supersample,h/supersample
def eq(a,expr,x,y,size=60,c=None,alpha=1,anchor='center',limit=1650):
    if alpha<=.002:return
    color=c or a.fg
    im,w,h=letterpress(expr,size,color)
    ratio=min(1,limit/w)
    if ratio<.72:a.warn.add((a.scene.key,expr,round(w),limit))
    h*=ratio;w*=ratio
    xx=x-w*{'left':0,'center':.5,'right':1}[anchor]
    if a.record and alpha>.7:a.bboxes.append((xx,y-h/2,xx+w,y+h/2,'$'+expr,'math',size))
    p=sk.Paint(Alphaf=clamp(alpha),AntiAlias=True)
    a.c.drawImageRect(im,rect(xx,y-h/2,w,h),sk.SamplingOptions(sk.FilterMode.kLinear),p)
    return w,h

def reveal(a,n,off=0,dur=.62):
    return out(a.t,a.q(n)+off,dur)
def line_label(a,text,y=287,at=0,x=112,size=34):
    f=reveal(a,at,-.14)
    a.tx(text,x,y,size,a.mute,'cn',a=f,limit=1670)
def signum(x,places=0):
    return (('+' if x>0 else '−')+f'{abs(x):.{places}f}') if x else '0'
def center(a,x,y,txt,size=36,c=None,face='bold',op=1,limit=None):
    return a.tx(txt,x,y,size,c or a.fg,face,'center',op,limit=limit)
def cuepos(a,cid):
    return a.q(cid)
def top(a,txt,size=65):
    a.base();a.title(txt,size=size)
def frame_grid(a,x,y,w,h,divx=10,divy=5,alpha=.54):
    for i in range(divx+1):
        xx=x+w*i/divx;a.line_(xx,y,xx,y+h,a.line,1.5,alpha)
    for i in range(divy+1):
        yy=y+h*i/divy;a.line_(x,yy,x+w,yy,a.line,1.5,alpha)
def label(a,x,y,s,c=None,f=1,size=30):
    a.tx(s,x,y,size,c or a.mute,'cn',a=f)
def midnote(a,s,delay,y=801,color=None,size=32):
    a.note(s,y,delay,clr=color,size=size)
