"""Recompute film-only contrasts, labeled example and empirical histogram from the archived tables."""
from story import ROOT,OUT,SC,TEMP
import numpy as np
from pathlib import Path
import csv,math,statistics,json
from collections import Counter,defaultdict
def data(name):
    with (ROOT/'research'/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def source(name):return data('results/'+name+'.csv')
ROWS=data('data/items.csv')
TASKS=data('data/tasks.csv')
FOLDS=source('folds')
METHODS={r['method']:r for r in source('summary')}
BY_YEAR={k:[int(v['fine']) if k!='uniform' else float(v['fine']) for v in FOLDS if v['method']==k] for k in METHODS}
BINS=[r for r in source('calibration') if r['method']=='mix']
FULL=[f for f in FOLDS if f['method']=='full']
MIX=[f for f in FOLDS if f['method']=='mix']
YEAR=list(range(2009,2027));TEST=YEAR[6:]
SAMPLE=defaultdict(list)
for row in ROWS:SAMPLE[int(row['year'])].append(row)
for yr,qs in SAMPLE.items():qs.sort(key=lambda x:int(x['q']))
GROUPS=list(dict.fromkeys(s.chapter for s in SC))
CONTRASTS={r['reference']:r for r in source('contrasts')}
COUNTS={k:float(r['total']) for k,r in METHODS.items()}
RATE={k:v/564*100 for k,v in COUNTS.items()}
NAMES={'mix':'等权混合','full':'全史频率','avoid':'隔年回避','conditional':'条件重现','recent':'最近五年','decay':'四年半衰','last':'照用上年','uniform':'均匀抽题'}
METHOD_ORDER=sorted(METHODS,key=lambda k:-COUNTS[k])
DELTA={k:(RATE['mix']-r,(COUNTS['mix']/COUNTS[k]-1)*100) for k,r in RATE.items()}
assert (len(ROWS),len(TASKS),len(FOLDS))==(846,374,96)
assert sum(1 for q in ROWS if q['first']!=q['second'])==15
assert all(len(SAMPLE[y])==47 for y in YEAR)
assert [sum(int(y[x]) for y in FULL) for x in ['chapter','fine','action']]==[399,284,171]
# Anonymous worked example from 2015. Topic identities never appear on screen.
g='DS';example='D12';K=11
symbols=sorted(row.split('\t')[0] for row in (ROOT/'research/data/topics.tsv').read_text(encoding='utf8').splitlines()[1:] if row[0]=='D')
assert len(symbols)==29
YCOUNTS=[Counter(q['main'] for q in SAMPLE[y] if q['subject']+q['form']==g) for y in YEAR[:6]]
ct=np.array([[c[t] for t in symbols] for c in YCOUNTS])
seq=ct[:,symbols.index(example)]
assert seq.tolist()==[0,0,1,2,1,1]
weights=2.**(-np.arange(5,-1,-1)/4)
z=ct[:,:,None]>=np.arange(1,K+1)
f=z.mean(axis=0)
d=np.average(z,axis=0,weights=weights)
state=ct>0
mask=(state[:-1]==state[-1])[:,:,None]
conditional=((z[1:]*mask).sum(axis=0)+6*f)/(mask.sum(axis=0)+6)
mixed=(f+d+conditional)/3
profiles=[tuple(float(a[symbols.index(example),j]) for a in (f,d,conditional,mixed)) for j in (0,1)]
ranked=sorted((-round(mixed[t,j],12),j+1,t) for t in range(len(symbols)) for j in range(K))
example_ranks=[i+1 for i,(_,j,t) in enumerate(ranked) if symbols[t]==example][:2]
assert example_ranks==[4,19] and len(ranked)==319
actual=[r for r in source('picks') if r['year']=='2015' and r['group']==g and r['method']=='mix']
assert sorted(float(x['marginal']) for x in actual)==sorted(-e[0] for e in ranked[:K])
# Match exactly the published resampling scheme. Store all 20,000 actual estimates as bin counts.
DIFF=np.subtract(BY_YEAR['mix'],BY_YEAR['full']).astype(int)
NREP=20000
starts=np.random.default_rng(4082027).integers(0,12,(NREP,6))
indices=((starts[:,:,None]+np.arange(2))%12).reshape(NREP,12)
boot_sums=DIFF[indices].sum(axis=1)
DIST=Counter(int(s) for s in boot_sums)
left,right=np.quantile(boot_sums/12,[.025,.975])
assert np.allclose((left,right),(-4/3,0))
assert (int((DIFF>0).sum()),int((DIFF==0).sum()),int((DIFF<0).sum()))==(2,3,7)
SENS=[v for v in source('sensitivity') if v['method']=='mix']
EXTRA={r['method']:r for r in source('extra_summary')}
BRIER={k:float(v['brier']) for k,v in EXTRA.items()}
REPLICA=source('replication')
RERR=max(abs(float(z[k])-BY_YEAR[k][i]) for i,z in enumerate(REPLICA) for k in METHODS)
assert RERR<1e-9
SLOPE=100*(1-BRIER['shrink4']/BRIER['full'])
PAIR=next(r for r in source('agreement') if r['group']=='all' and r['level']=='topic')
MG=Counter(q['first'] for q in ROWS);NG=Counter(q['second'] for q in ROWS)
PE=sum(MG[t]*NG[t] for t in set(MG)|set(NG))/len(ROWS)**2
assert abs(PE-float(PAIR['expected']))<1E-7

def tab(name,header,rows):
    dst=OUT/'evidence'/name
    dst.parent.mkdir(exist_ok=True,parents=True)
    with dst.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)

def make():
    tab('01-comparison.csv',['策略','12 年累计匹配_均匀行为期望','每卷均值','细主题覆盖率_百分数','混合减该法_百分点','混合相对该法变化_百分数','混合减该法_题每卷','块自助下分位_题每卷','块自助上分位_题每卷'],
        [[NAMES[k],COUNTS[k],round(COUNTS[k]/12,6),round(RATE[k],6)]+[round(z,6) for z in DELTA[k]]+([CONTRASTS[k][x] for x in ['delta','low','high']] if k!='mix' else [0,0,0]) for k in METHOD_ORDER])
    tab('02-yearly.csv',['招生年']+[NAMES[k] for k in METHOD_ORDER]+['混合减全史','混合减照用上年'],[[y]+[BY_YEAR[k][j] for k in METHOD_ORDER]+[DIFF[j],BY_YEAR['mix'][j]-BY_YEAR['last'][j]] for j,y in enumerate(TEST)])
    tab('03-example.csv',['年份','匿名主题出现次数','至少一次','至少两次','衰减权重','可作为条件转移起点'], [[y,x,int(x>=1),int(x>=2),round(w,8),int(i<5 and x>0)] for i,(y,x,w) in enumerate(zip(YEAR,seq,weights))])
    tab('04-ranking.csv',['名额序号','全史','衰减','条件重现','等权混合','层内名次','层内配额'],[[j+1]+[round(x,10) for x in p]+[example_ranks[j],11] for j,p in enumerate(profiles)])
    tab('05-bootstrap.csv',['重抽后的十二年总差_题','均差_题每卷','出现次数','相对频率'], [[k,round(k/12,8),n,n/NREP] for k,n in sorted(DIST.items())])
    tab('06-calibration.csv',['概率下界','概率上界','判断数','实际出现数','平均估计','实际比例'],[[v[t] for t in ['lower','upper','n','yes','mean_pred','observed']] for v in BINS])
    tab('07-sensitivity.csv',['混合模型设置','每卷匹配','细主题覆盖率_百分数','布赖尔分数'],[[n,r['annual'],round(float(r['rate'])*100,6),r['brier']] for n,r in zip(['原设定','首轮标注','第二轮标注','去掉首年','半衰期两年','半衰期八年','收缩权重三年','收缩权重十二年'],SENS)])
    print('Exemplar',seq.tolist(),'probabilities',profiles,'ranks',example_ranks)
    print('Annual differences',DIFF,'bootstrap',starts[0],indices[0],boot_sums[0],'domain',min(DIST),max(DIST),'largest bin',max(DIST.values()))
    print('Cohen chance agreement',PE,'Brier relative fall',SLOPE,'maximum replication error',RERR)
    print('rates',RATE)
if __name__=='__main__':make()
