"""用随片匿名数据独立重算 12×8 组结果、覆盖率、概率误差与分块分布。只依赖 Python 3.9 以上标准库。"""
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean
from fractions import Fraction
import csv
import math
import itertools

HERE = Path(__file__).resolve().parent
NAMES = ['全史频率','最近五年','四年半衰','条件重现','等权混合','隔年回避','照用上年','均匀抽题']
K = {f'G{i:02}': k for i,k in enumerate([11,11,10,8,2,2,2,1],1)}
TEST = range(2015,2027)

def rows(name):
    with (HERE/name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def audit():
    obs=rows('08-observations.csv')
    codes=rows('09-codes.csv')
    assert len(obs)==846 and len(codes)==90 and len({x['chapter'] for x in codes})==24
    assert len({(x['year'],x['item']) for x in obs})==846
    n=len(obs)
    a,b=(Counter(x[key] for x in obs) for key in ['first','second'])
    po=sum(x['first']==x['second'] for x in obs)/n
    pe=sum(a[t]*b[t] for t in a)/n**2
    print(f'标注一致率 {po:.6%}，Cohen κ = {(po-pe)/(1-pe):.6f}')
    assert round((po-pe)/(1-pe),3)==.982
    counts=defaultdict(Counter)
    actions=defaultdict(Counter)
    chapter={x['topic']:x['chapter'] for x in codes}
    for x in obs:
        y,g,t=int(x['year']),x['stratum'],x['topic']
        counts[y,g][t]+=1
        actions[y,g,t][x['action']]+=1
    totals=Counter()
    peryear=rows('02-yearly.csv')
    assert len(peryear)==12
    yearlydiff=[]
    extra=Counter()
    common=Counter()
    for y in TEST:
        years=range(2009,y)
        score=Counter()
        for g,k in K.items():
            topics=sorted(x['topic'] for x in codes if g in (x['stratum_one'],x['stratum_two']))
            truth=counts[y,g]
            assert sum(truth.values())==k
            rank=defaultdict(list)
            weights=[2**((year-(y-1))/4) for year in years]
            indicators={}
            for t in topics:
                series=[counts[year,g][t] for year in years]
                for j in range(1,k+1):
                    indicators[t,j]=[int(v>=j) for v in series]
            means={j:mean(itertools.chain.from_iterable(indicators[t,j] for t in topics)) for j in range(1,k+1)}
            for t in topics:
                on=indicators[t,1]
                for j in range(1,k+1):
                    z=indicators[t,j]
                    f=mean(z)
                    d=sum(w*a for w,a in zip(weights,z))/sum(weights)
                    eligible=[z[i+1] for i in range(len(z)-1) if on[i]==on[-1]]
                    c=(sum(eligible)+6*f)/(len(eligible)+6)
                    m=(f+d+c)/3
                    scores=[f,mean(z[-5:]),d,c,m,(f/2 if on[-1] else f),z[-1]]
                    for name,p in zip(NAMES,scores):
                        rank[name].append((-round(p,12),j,t))
                    p_s=(sum(z)+4*means[j])/(len(z)+4)
                    rank['收缩'].append((-round(p_s,12),j,t))
                    if j==1:
                        for strategy,p in [('全史',f),('混合',m),('收缩',p_s)]:
                            extra[strategy]+=(p-int(truth[t]>0))**2
            # 真实题目与候选名额分别按重复序号展开。交集大小等于逐主题取最小值。
            real={(t,j) for t,v in truth.items() for j in range(1,v+1)}
            picked={}
            for name,options in rank.items():
                seats={(t,j) for _,j,t in sorted(options)[:k]}
                picked[name]=seats
                if name!='收缩':score[name]+=len(real & seats)
            chosen=picked['全史频率']
            assert picked['收缩']==chosen
            shared=chosen & picked['等权混合']
            for kind,ss in [('共同',shared),('全史独有',chosen-shared),('混合独有',picked['等权混合']-shared)]:
                common[kind,'名额']+=len(ss)
                common[kind,'匹配']+=len(ss & real)
            actual_ch=Counter(chapter[t] for t,_ in real)
            forecast_ch=Counter(chapter[t] for t,_ in chosen)
            extra['同章']+=sum((actual_ch & forecast_ch).values())
            for t,k_pred in Counter(t for t,_ in chosen).items():
                history=sum((actions[old,g,t] for old in years),Counter())
                if history:
                    mode=min(history,key=lambda v:(-history[v],v))
                    extra['同动作']+=min(k_pred,actions[y,g,t][mode])
            # 均匀抽题使用二项分布的精确期望。以整数计数，最后才换成小数。
            T=len(topics)
            for t,v in truth.items():
                num=sum(min(i,v)*math.comb(k,i)*(T-1)**(k-i) for i in range(k+1))
                score['均匀抽题']+=Fraction(num,T**k)
        expected=peryear[y-2015]
        assert str(y)==expected['招生年']
        for key in NAMES:
            assert abs(float(expected[key])-float(score[key]))<1e-9,(y,key)
        yearlydiff.append(score['等权混合']-score['全史频率'])
        totals.update(score)
    print('96 个逐年结果全部一致。下表的差值和相对变化均为混合模型相对该行方法。')
    print('方法      累计匹配      覆盖率        百分点     相对变化')
    main=totals['等权混合']
    for k,v in totals.most_common():
        print(f'{k:　<5} {float(v):8.3f}    {float(v/564):8.4%}     {float(100*(main-v)/564):+7.3f}     {float(main/v-1):+8.3%}')
    assert [totals[x] for x in ['全史频率','等权混合','照用上年']]==[284,276,221]
    assert extra['同章']==399 and extra['同动作']==171
    assert [common[k,f] for k in ['共同','全史独有','混合独有'] for f in ['名额','匹配']]==[524,266,40,18,40,10]
    print('共同名额 524，匹配 266。各自的 40 个独有名额中，全史匹配 18，混合匹配 10。')
    print('全史法三种判定规则下的累计匹配数为 399、284、171。')
    print('Brier 分数', {k:round(extra[k]/2160,8) for k in ['全史','混合','收缩']})
    print(f'收缩相对全史的误差降幅 {1-extra["收缩"]/extra["全史"]:.5%}，全史和收缩的入选名额逐年相同。')
    events=rows('10-calibration-events.csv')
    assert len(events)==2160
    for key,name in [('history','全史'),('mix','混合'),('shrink','收缩')]:
        assert abs(extra[name]/2160-mean((float(x[key])-int(x['occurred']))**2 for x in events))<1e-9
    high=[q for q in events if float(q['mix'])>=.8]
    assert len(high)==86 and sum(int(x['occurred']) for x in high)==60
    print('回归模型的已存概率复算 Brier',round(mean((float(x['ridge'])-int(x['occurred']))**2 for x in events),8))
    blocks=Counter(yearlydiff[j]+yearlydiff[(j+1)%12] for j in range(12))
    result=Counter({0:1})
    for _ in range(6):
        nxt=Counter()
        for s,n in result.items():
            for x,m in blocks.items():nxt[s+x]+=n*m
        result=nxt
    assert sum(result.values())==12**6
    def quantile(hist,p):
        n=sum(hist.values());running=0
        for v,t in sorted(hist.items()):
            running+=t
            if running>=p*n:return v/12
    sample={int(list(x.values())[0]):int(list(x.values())[2]) for x in rows('05-bootstrap.csv')}
    assert sum(sample.values())==20_000
    for name,h in [('随片 20000 次重抽',sample),('枚举全部 12^6 个等可能起点组合',result)]:
        ends=[quantile(h,p) for p in [.025,.975]]
        print(name,'中央区间',ends)
        assert ends==[-4/3,0]
    print('验证通过。枚举只消除了随机模拟误差，无法增加独立年度。')

if __name__=='__main__':audit()
