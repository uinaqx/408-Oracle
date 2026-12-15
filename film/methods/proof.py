from scenes import *
from PIL import Image,ImageDraw
def proof(sc,fraction=None,scale=.50,mode='mini'):
    a=Board()
    draw=globals()[sc.key]
    if mode=='mini':
        times=[sc.gone(len(sc.cues)-1)-.32]
    else:
        times=([(sc.cue(k)+sc.gone(k))*.5 for k in range(len(sc.cues))]+[sc.gone(len(sc.cues)-1)-.2])
    ims=[]
    for i,t in enumerate(times):
        a.ready(sc,t);draw(a)
        im=Image.frombuffer('RGBA',(W,H),a.buf,'raw','BGRA',0,1).convert('RGB')
        if scale!=1:im=im.resize((int(W*scale),int(H*scale)),Image.Resampling.LANCZOS)
        im.save(TEMP/f'{sc.key}-{i}.png')
        ims.append(im)
    print(sc.key,a.warn)
    return ims
if __name__=='__main__':
    import sys
    keys=sys.argv[1:] or [s.key for s in SC if callable(globals().get(s.key))]
    row=[]
    for sc in SC:
        if sc.key not in keys:continue
        im=proof(sc,scale=.375)[-1];row.append(im)
    N=2
    size=(row[0].width+5,row[0].height+5)
    target=Image.new('RGB',(N*size[0],math.ceil(len(row)/N)*size[1]),'#8d9e9e')
    for i,image_ in enumerate(row): target.paste(image_,(size[0]*(i%N),size[1]*(i//N)))
    target.save(TEMP/'contact.png')
