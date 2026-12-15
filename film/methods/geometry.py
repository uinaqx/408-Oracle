from scenes import *
import itertools
def check():
    b=Board();b.record=True;hits=set();edge=set()
    for scene in SC:
        instants={t for t in range(0,scene.length,13)}
        instants.update(int((c.start+c.stop)/2-scene.start) for c in scene.cues)
        for fr in sorted(instants):
            shot_frame(b,scene,fr/FPS)
            for u,v in itertools.combinations(b.bboxes,2):
                x,y,right,bot,p,face,fs=u
                a,d,r,t,q,_,gs=v
                if min(right,r)-max(x,a)>3 and min(t,bot)-max(y,d)>2:
                    hits.add((scene.key,p,q,round(min(t,bot)-max(y,d))))
            for x,y,R,B,z,*_ in b.bboxes:
                if x<76 or y<36 or R>1846 or B>854:edge.add((scene.key,z,x,y,R,B))
    print('touch',len(hits),sorted(hits)[:50]);print('edge',len(edge),sorted(edge)[:14]);print('warning',b.warn)
    return hits,edge
if __name__=='__main__':check()
