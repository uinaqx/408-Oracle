"""A methods-only documentary. Figures are populated directly from the archived results."""
from studio import *

def cold(a):
    a.base()
    t=a.t
    a.tx('408 预测，究竟提高了多少？',106,232,91,a.fg,'serif')
    g=out(t,.3,1.1)
    a.tx('2009—2026 年全样本   /   846 道题   /   12 次滚动回测',113,352,37,a.mute,'cn',a=g)
    a.line_(110,425,1810,425,a.line,2,g)
    a.line_(960,460,960,741,a.line,2,g)
    for j,k in enumerate(['last','full']):
        x=111+900*j
        colr=[a.accent,a.hot][j]
        m=reveal(a,1+j,-.07,.9)
        a.tx(['与照用上年相比','与全史频率相比'][j],x,496,39,a.fg,'bold',a=out(t,.7+.22*j))
        h=a.q(1+j)
        a.tx(signum(DELTA[k][0],2),x-10,637+21*(1-m),150,colr,'num',a=m)
        a.tx('个百分点',x+517,664,45,colr,'bold',a=m)
        for i in range(33):
            f=out(t,.62+.034*i,.58)
            q=prog(t,h+.014*i,.45)
            xx=x+23*i
            a.box(xx,754,17,8,mix(a.line,colr,q),f,1)
    u=reveal(a,3)
    center(a,961,815,'同一混合模型    /    同一批验证题位    /    不同对照',32,a.fg,'bold',u)

def sample(a):
    top(a,'这项研究用了多少材料？')
    t=a.t
    label(a,111,288,'唯一题源    /    仓库中的历年真题汇编',size=34)
    a.tx('204',98,443,160,a.accent,'num',a=out(t,.3,1.05))
    a.tx('页',458,489,52,a.fg,'bold',a=out(t,.41,.88))
    a.line_(111,568,621,568,a.line)
    a.tx('18',109,648,86,INK,'num',a=reveal(a,2))
    a.tx('套试卷   2009—2026 年',245,657,33,a.mute,'bold',a=reveal(a,2))
    a.tx('2026 年为公开回忆整理版',113,733,32,AMBER,'bold',a=reveal(a,3))
    x0=778;y0=281;dx=59;dy=34.5
    for ix in range(204):
        x=x0+ix%17*dx;y=y0+(ix//17)*dy
        w=out(t,.57+ix*.015, .47)
        c=GRAY if ix<2 else AMBER if ix<16 else DEEP
        f=a.step(1,-.1,.54)
        colr=mix('90ABA9',c,f) if ix<16 else c
        a.box(x,y,46,26,colr,w,2)
        a.box(x+5,y+5,25,2,a.bg,.78*w)
        a.box(x+5,y+11,35,2,a.bg,.49*w)
        a.box(x+5,y+17,18,2,a.bg,.49*w)
        if ix>=193:a.box(x-2,y-2,50,30,AMBER,a.step(3,.18+(.084*(ix-193)),.5),3,3)
    for j,(x,colr,tag) in enumerate([(778,GRAY,'卷首 2 页'),(1034,AMBER,'大纲 14 页'),(1374,DEEP,'试卷区 188 页')]):
        u=reveal(a,1,j*.23)
        a.box(x,724,25,22,colr,u,2)
        a.tx(tag,x+40,733,31,a.mute,'bold',a=u)
    midnote(a,'另列 5 项方法文献，涉及一致性、滚动检验、概率评分和分块抽样。',a.q(4),817,size=31)

def extract(a):
    top(a,'两条路径，核对每一道题的位置')
    t=a.t
    # Each item below is one of the 846 actual keys, ordered by year and question.
    for j,(y,name,detail,c) in enumerate([(335,'版面文本','每年顺序识别第 1 至 47 题',a.accent),(502,'字形坐标','横坐标 79.37 ± 0.10 pt',BLUE)]):
        f=reveal(a,j)
        a.tx('0'+str(j+1),112,y,42,c,'monob',a=f)
        a.tx(name,218,y,42,a.fg,'bold',a=f)
        a.tx(detail,112,y+76,33,a.mute,'cn',a=f)
        v=a.step(j,.35,1.82)
        a.line_(111,y+117,111+507*v,y+117,c,4,v)
        a.poly([(633,y+116),(682,y+116),(682,536),(732,536)],c,a.step(2),3,False)
    a.arrow(733,536,785,536,a.mute,4,reveal(a,2))
    a.tx('年份 × 题号 × 页码',112,705,35,a.fg,'bold',a=reveal(a,2))
    for i,year in enumerate(YEAR):
        x0=875;y=313+i*21.8
        if i%4==0 or i==17:a.tx(year,857,y+6,23,a.mute,'monob','right',out(t,.82+i*.07))
        for k,row in enumerate(SAMPLE[year]):
            x=x0+k*19.6+(10 if k>=40 else 0)
            v=out(t,.67+i*.08+k*.021,.51)
            g=prog(t,a.q(2)+.077*i+k*.025,.4)
            a.box(x,y,14.4,14.4,mix(a.line,a.accent if k<40 else a.hot,g),v,2)
    a.tx('18 个年度   ×   每卷 47 题',873,265,31,a.mute,'cn')
    fx=reveal(a,2,1.7,.9)
    a.tx('720 单选   ＋   126 综合',873,743,32,a.fg,'bold',a=fx)
    a.tx('846 / 846',1800,738,48,AQUA,'num','right',fx)
    midnote(a,'125 道综合题可拆分出 374 项任务。另有 1 道缺设问，保留整题记录。',a.q(3),818,size=30)

def coding(a):
    top(a,'每题只保留一个主标签')
    t=a.t
    for i,(s,d,c) in enumerate([('4','学科',INK),('24','章',INK),('90','细主题',DEEP)]):
        y=359+140*i
        v=reveal(a,0,.13+.39*i)
        a.tx(s,113,y,83,c,'num',a=v)
        a.tx(d,265,y+11,38,c,'bold',a=v)
        if i!=2:a.arrow(154,y+59,154,y+88,a.line,4,v,14)
    a.line_(555,302,555,754,a.line,2)
    for ix,(y,tag,n,colr) in enumerate([(342,'第一轮',4,DEEP),(503,'第二轮',2,'325C88')]):
        f=reveal(a,2,.04+ix*.85)
        a.tx(tag,633,y,37,INK,'bold',a=f)
        for k in range(n):
            v=out(t,a.q(2)+ix*.87+k*.18,.55)
            x=865+k*116
            a.box(x-40,y-40,80,80,colr,v,5)
            center(a,x,y,f'{k+1:02}',35,WHITE,'monob',v)
        a.tx('同一套码表',1804,y,32,a.mute,'cn','right',f)
    h=reveal(a,1)
    a.tx('主标签依据主要作答要求，次标签不参与匹配。',630,686,34,a.mute,'cn',a=h)
    # 18 rows of per-year disagreements, in chronological order.
    for k,yr in enumerate(YEAR):
        nd=sum(row['first']!=row['second'] for row in SAMPLE[yr])
        x=641+64.9*k;f=reveal(a,3,.09*k)
        a.box(x,601,48,9,a.line,h,2)
        if nd>0:
            for l in range(nd):a.box(x,601-14*l,48,9,AMBER,f,2)
    f=reveal(a,3,.46,.85)
    a.tx('831 题一致',112,795,41,DEEP,'bold',a=f)
    a.tx('15 题逐项裁决',633,795,41,AMBER,'bold',a=f)
    a.tx('每列为一年，每条橙线为一处分歧',1804,798,28,a.mute,'cn','right',f)

def kappa(a):
    top(a,'标注有多一致？')
    line_label(a,'两轮使用相同码表，先比较裁决前的主标签。')
    for j,(text,expr,val,c) in enumerate([('直接一致率',r'p_o=\frac{831}{846}','98.23%',a.accent),('偶然一致率',r'p_e=\sum_t p_{1t}\,p_{2t}','1.47%',BLUE)]):
        y=417+209*j;f=reveal(a,j*2)
        a.tx(text,112,y-41,36,a.mute,'bold',a=f)
        eq(a,expr,106,y+52,52,a.fg,f,'left',380)
        a.tx(val,802,y+23,69,c,'num','right',f)
    a.line_(905,349,905,731,a.line,2)
    u=reveal(a,1)
    a.tx('扣除偶然一致后的比例',1047,392,35,a.mute,'bold',a=u)
    eq(a,r'\kappa=\frac{p_o-p_e}{1-p_e}',1336,526,81,a.fg,reveal(a,2,.91))
    center(a,1336,692,'0.982',96,a.hot,'num',reveal(a,3))
    midnote(a,'κ 衡量标注一致性。同源模型可能有共同误差，这个数字不能当作预测准确率。',a.q(4),809,size=31)

def score(a):
    top(a,'一次匹配，最多抵扣一道题')
    line_label(a,'4 科 × 2 类题型，共 8 层。只在同一层内比较同一细主题。')
    t=a.t
    f=reveal(a,1)
    a.tx('固定配额',110,389,37,a.accent,'bold',a=f)
    a.tx('单选  11 + 11 + 10 + 8',111,467,35,INK,'cn',a=f)
    a.tx('综合    2 + 2 + 2 + 1',111,537,35,INK,'cn',a=f)
    a.line_(111,596,645,596,a.line,2,f)
    a.tx('每卷共 47 个名额',111,669,45,INK,'bold',a=f)
    eq(a,r'H_y=\sum_{g,t}\min(m_{ygt},c_{ygt})',1259,396,63,a.fg,reveal(a,2),limit=930)
    center(a,1264,502,'m 为预测数量，c 为实际数量',30,a.mute,'cn',reveal(a,2,.5))
    for k,(form,labels) in enumerate([('预测','AAB'),('实际','ABB')]):
        y=591+k*104
        v=reveal(a,3,.14*k)
        a.tx(form,818,y,34,INK,'bold',a=v)
        for i,txt in enumerate(labels):
            x=1008+137*i
            c=DEEP if txt=='A' else '345F90'
            a.box(x-48,y-32,97,64,c,v,5)
            center(a,x,y,txt,42,WHITE,'num',v)
            if k==1:
                g=reveal(a,3,1.12+.4*i)
                (a.tick if i!=1 else a.cross)(x,643,11,DEEP if i!=1 else AMBER,g)
    a.tx('2 / 3',1763,649,76,DEEP,'num','right',reveal(a,3,2.12))
    a.line_(112,758,1807,758,a.line)
    a.tx('年度覆盖率',113,808,31,a.mute,'bold',a=reveal(a,4))
    eq(a,r'R_y=H_y / 47',487,808,45,DEEP,reveal(a,4))
    a.tx('按题数计，不按分值加权。',1805,808,31,a.mute,'cn','right',reveal(a,4))
def roll(a):
    a.base();a.title('用过去的试卷，预测下一年')
    x0=347;dx=79.8;y0=349;dy=35;t=a.t
    for i,y in enumerate(YEAR):
        a.tx(f'{y%100:02}',x0+i*dx+35,290,27,a.mute,'monob','center',out(t,.26+i*.035))
    early=out(t,.18,.65)
    a.tx('招生年',112,291,28,a.mute,'cn',a=early)
    for k in range(12):
        y=y0+k*dy
        start=.44 if k==0 else a.q(1)-.15 if k==1 else a.q(1)+1.05+(k-2)*.48
        fill=prog(t,start,.73)
        a.tx(f'{k+2015} 年',112,y,27,a.fg if k in [0,1,11] else a.mute,'bold',a=.38+.62*fill)
        for j in range(18):
            f=prog(t,start+.13*j,.36) if k==0 else prog(t,start+.021*j,.42)
            color=a.accent if j<k+6 else a.hot
            a.box(x0+j*dx,y-12,70,23,a.line,.54,2)
            if j<=k+6:a.box(x0+j*dx,y-12,70*f,23,color,f if j==k+6 else .78*f,2)
    f0=1-a.step(3,-.28,.31)
    for x,name,c in [(351,'训练用卷',a.accent),(620,'目标卷',a.hot),(858,'尚不可用',a.line)]:
        a.box(x,799,31,22,c,f0,2);a.tx(name,x+46,808,28,a.mute,a=f0)
    f=a.step(2)
    a.tx('12 轮 × 47 题',1801,803,42,a.accent,'bold','right',f*f0)
    f=a.step(3)
    if f>.01:
        a.box(96,774,1720,70,NAVY,.58*f,5)
        a.tx('回顾性研究',121,807,32,a.hot,'bold',a=f)
        a.tx('制定分类表时已看过全部真题。每次计算频率只用往年数据。',379,807,32,a.fg,a=f)

def shot_frame(board,sc,t):
    board.ready(sc,t)
    globals()[sc.key](board)
    return board.buf

def expectation(a):
    top(a,'多给一个名额，能多匹配几道题？')
    line_label(a,'把一个主题单独拿出来。m 表示分给它的名额，C 是未来的实际题数。')
    f=reveal(a,1)
    eq(a,r'\min(m,C)=\sum_{j=1}^{m}\mathbf{1}\{C\geq j\}',540,445,71,a.fg,f,limit=800)
    a.arrow(536,549,536,593,a.mute,3,reveal(a,3,-.12),13)
    eq(a,r'\mathrm{E}\,[\min(m,C)]=\sum_{j=1}^{m}\mathrm{P}(C\geq j)',540,684,64,AQUA,reveal(a,3),limit=829)
    a.line_(1000,361,1000,759,a.line,2)
    fx=reveal(a,0,.53)
    a.tx('设 m = 3，实际 C = 2',1090,379,39,a.mute,'bold',a=fx)
    for i in range(3):
        x=1187+219*i
        g=reveal(a,1,.3+i*.43)
        flag=reveal(a,2,.38+i*.64)
        eq(a,rf'C\geq {i+1}',x,496,53,a.fg,g)
        c=AQUA if i<2 else a.hot
        a.box(x-78,559,156,102,a.bar,fx,7)
        a.box(x-78,559,156,102,c,flag,7,0 if i<2 else 3)
        center(a,x,610,'1' if i<2 else '0',62,NAVY if i<2 else c,'num',flag)
    center(a,1406,718,'1  +  1  +  0  =  2',44,a.fg,'num',reveal(a,2,2.37))
    midnote(a,'对所有名额求和即可得到期望匹配数。期望可加，无须假设各主题独立。',a.q(4),816,size=31)

def observed(a):
    top(a,'连续六年的原始计数')
    line_label(a,'全史频率    /    匿名主题 A    /    训练期 2009—2014，预测 2015')
    x0=488;dx=149
    for i,(year,count) in enumerate(zip(YEAR[:6],seq)):
        x=x0+dx*i
        f=out(a.t,.83+.185*i,.69)
        center(a,x,372,str(year),29,a.mute,'monob',f)
        a.box(x-57,425,114,87,a.bar,f,5)
        center(a,x,469,str(count),54,INK,'num',f)
        for k in range(2):
            yes=int(count>k);y=601+k*120
            c=DEEP if k==0 else AMBER
            h=reveal(a,k+2,i*.26)
            a.dot(x,y,34,a.line,f,2)
            a.dot(x,y,34,c,h*yes)
            center(a,x,y,str(yes),37,WHITE if yes else a.mute,'num',h)
    for j,(lab,number,c) in enumerate([('出现题数','共 5 次',a.fg),('至少 1 次','4 / 6',a.accent),('至少 2 次','1 / 6',a.hot)]):
        y=[467,601,721][j]
        f=reveal(a,[0,2,3][j])
        a.tx(lab,110,y,40,c,'bold',a=f)
        a.tx(number,1799,y,48 if j==0 else 67,c,'bold' if j==0 else 'num','right',reveal(a,j+1,1.55 if j else .12))
    a.line_(1419,352,1419,763,a.line)
    eq(a,r'p_F(j)=\frac{1}{6}\sum_{i=1}^{6}\mathbf{1}\{C_i\geq j\}',1590,295,37,DEEP,reveal(a,1),limit=414)
    midnote(a,'分母是六个年度。即使同年出现两题，“至少一次”也只为这个年份计一次。',a.q(2)+.67,814,size=31)

def weight(a):
    top(a,'给历史数据加一个半衰期')
    t=a.t
    line_label(a,'匿名主题 A   /   第一个名额   /   指示值为 0、0、1、1、1、1')
    g=a.step(1,.25,1.9)
    a.line_(111,690,956,690,a.mute,2)
    a.line_(111,405,956,405,a.line,1,.8)
    for i,(w,y,n) in enumerate(zip(weights,YEAR,seq)):
        x=184+138*i;f=out(t,.57+.14*i,1.03)
        h=lerp(1,w,g)
        c=a.accent if n else '6D8B96'
        a.box(x-45,690-f*h*285,90,f*h*285,c,f,4)
        center(a,x,690-f*h*285-35,f'{h:.3f}',28,c,'monob',f)
        center(a,x,733,str(y),29,a.mute,'monob',f)
    a.line_(1000,345,1000,771,a.line,2)
    eq(a,r'w(a)=2^{-a/4}',1410,393,64,a.fg,reveal(a,1,.34))
    center(a,1416,474,'a 表示距离训练末年的年数',30,a.mute,'cn',reveal(a,2))
    eq(a,r'p_D=\frac{\sum_i w_i\,\mathbf{1}\{C_i\geq j\}}{\sum_i w_i}',1413,587,60,AQUA,reveal(a,2,.6),limit=740)
    f=reveal(a,3)
    center(a,1404,721,'66.67%   →   77.35%',54,a.hot,'bold',f)
    midnote(a,'绿色年份达到门槛。分子只加绿色权重，分母加上全部六年的权重。',a.q(2)+.3,815,size=32)

def condition(a):
    top(a,'先匹配上一年的状态，再做收缩')
    line_label(a,'匿名主题 A 的首个名额    /    上年状态只有出现和未出现两种')
    x0=190;dx=222;y=427;t=a.t
    for i,v in enumerate(seq):
        x=x0+dx*i;f=out(t,.46+i*.13,.65);b=1 if v else 0
        center(a,x,353,str(YEAR[i]),29,a.mute,'monob',f)
        a.dot(x,y,39,DEEP if b else a.bar,f)
        center(a,x,y,str(b),43,WHITE if b else INK,'num',f)
        if i<5:
            a.arrow(x+49,y,x+dx-49,y,a.line,4,f)
            if i>=2:
                q=reveal(a,1,.25+.68*(i-2))
                a.arrow(x+49,y,x+dx-49,y,DEEP,4,q)
                a.tick(x+dx/2,y-26,12,DEEP,q)
    a.dot(x0+5*dx,y,51,AMBER,reveal(a,0,1.28),3)
    a.tx('末年出现',1442,418,37,AMBER,'bold',a=reveal(a,0,1.35))
    a.tx('匹配 3 次转移',1442,482,30,a.mute,'cn',a=reveal(a,1,1.15))
    a.line_(111,543,1805,543,a.line)
    a.tx('直接估计',112,600,32,a.mute,'bold',a=reveal(a,2))
    eq(a,r'\frac{v}{u}=\frac{3}{3}=1',338,704,63,a.fg,reveal(a,2,.57))
    a.arrow(605,689,740,689,AMBER,3,reveal(a,3),17)
    a.tx('用 6 个等效年份向全史频率收缩',815,599,33,a.mute,'bold',a=reveal(a,3))
    eq(a,r'p_C=\frac{v+6p_F}{u+6}=\frac{3+6\times(4/6)}{3+6}',1192,704,59,DEEP,reveal(a,3),limit=780)
    eq(a,r'=\frac{7}{9}',1690,704,66,AMBER,reveal(a,4))
    midnote(a,'u 为起点状态匹配的转移数，v 为其中下一年达到门槛的次数。',a.q(2),813,size=30)

def allocation(a):
    top(a,'三种估计怎样变成一份清单？')
    eq(a,r'p_M=\frac{p_F+p_D+p_C}{3}',512,362,65,a.accent,reveal(a,0),limit=780)
    a.line_(921,273,921,755,a.line,2)
    for j,txt in enumerate(['名额','全史','衰减','条件','混合']):
        x=[155,321,467,613,781][j];center(a,x,503,txt,33,a.mute,'bold',reveal(a,0,.54))
    for k,prs in enumerate(profiles):
        y=589+103*k;c=AQUA if not k else WARM
        f=reveal(a,k+1)
        center(a,155,y,str(k+1),43,c,'num',f)
        for j,num in enumerate(prs):
            center(a,[321,467,613,781][j],y,f'{num:.4f}',34,c if j==3 else a.fg,'monob',reveal(a,k+1,.16*j))
    a.tx('319 个候选项，图示前 21 名',997,313,36,a.mute,'bold',a=reveal(a,0))
    x0=1014;dx=35.8;y0=651
    for ix,(p,nj,it) in enumerate(ranked[:21]):
        x=x0+ix*dx
        f=out(a.t,.78+ix*.075,.86)
        h=241*-p
        bright=(ix==3 or ix==18)
        c=AQUA if ix==3 else WARM if ix==18 else BLUE if ix<11 else '456572'
        on=reveal(a,1 if ix==3 else 2) if bright else reveal(a,3) if ix<11 else 0
        a.box(x,y0-h*f,27,h*f,mix(a.bar,c,on),f,3)
        if ix+1 in [1,4,11,12,19,21]:center(a,x+13.5,684,str(ix+1),25,c if bright else a.mute,'monob',f)
        if bright:
            center(a,x+14,y0-h-37,'第 1 个' if ix==3 else '第 2 个',27,c,'bold',on)
    f=reveal(a,3)
    x=x0+dx*11-4
    a.dash(x,387,x,660,WARM,3,f,dash=12)
    a.tx('取前 11 名',x+22,411,32,WARM,'bold',a=f)
    a.tx('29 个主题 × 11 个门槛',999,748,31,a.mute,'cn',a=reveal(a,0,.78))
    midnote(a,'按边际量从高到低取足配额。并列时先取较小的重复序号，再按编码升序。',a.q(3)+.32,818,size=31)

def uniform(a):
    top(a,'随机对照也要固定分母')
    line_label(a,'层内有 T 个主题，等概率、有放回地抽 K 次。X 表示某个主题被抽中的次数。',size=32,at=1)
    f=reveal(a,2)
    eq(a,r'X\sim\mathrm{Binomial}\,(K,1/T)',506,413,58,INK,f,limit=790)
    eq(a,r'\mathrm{E}\,[\min(X,c)]=\sum_{j=1}^{c}\mathrm{P}(X\geq j)',510,602,57,DEEP,reveal(a,3),limit=813)
    center(a,495,735,'c 是该主题的实际题数',31,a.mute,'cn',reveal(a,3,.12))
    a.line_(958,352,958,730,a.line,2)
    a.tx('例   K = 11，T = 29',1053,363,34,INK,'bold',a=reveal(a,1,1.05))
    values=[math.comb(11,j)*(1/29)**j*(28/29)**(11-j) for j in range(12)]
    for i,p in enumerate(values[:3]+[sum(values[3:])]):
        xx=1119+i*187;y=689;h=346*p
        v=reveal(a,2,.12*i)
        colr=DEEP if i else GRAY
        a.box(xx-55,y-h*v,110,h*v,colr,v,3)
        center(a,xx,y-h*v-34,f'{p*100:.2f}%',30,colr,'num',v)
        center(a,xx,729,['0 次','1 次','2 次','3 次及以上'][i],27,a.mute,'cn',v)
    a.line_(1044,689,1800,689,a.line)
    midnote(a,'逐主题求和，再对十二年取均值。均匀抽题的理论期望为每卷 14.01 题。',a.q(4),818,DEEP,32)

def ranking(a):
    top(a,'八种方法，同一批验证题位')
    t=a.t;left=543;wid=707
    for i,(lab,x) in enumerate([('策略',112),('估计或分配规则',544),('累计匹配',1475),('覆盖率',1801)]):
        a.tx(lab,x,293,30,a.mute,'bold','left' if i<2 else 'right')
    defs={'full':'全部历史年度等权','avoid':'上年出现，排序量减半','conditional':'按上年状态筛选历史转移','mix':'全史、衰减和条件等权','decay':'权重每四年减半','recent':'只用最近五年','last':'直接复用上年分配','uniform':'层内等概率、有放回抽取'}
    for j,k in enumerate(METHOD_ORDER):
        y=362+57*j;v=out(t,.42+.117*j,.85)
        emph=0;c=BLUE
        if k=='mix':emph=reveal(a,1);c=AQUA
        if k=='full':emph=reveal(a,2);c=WARM
        if k=='last':emph=.65*reveal(a,0,.73);c=BLUE
        a.box(96,y-24,1720,49,c,.092*emph,5)
        a.tx(f'{j+1:02}',112,y,27,a.mute,'monob',a=v)
        a.tx(NAMES[k],198,y,34,mix(a.fg,c,emph),'bold',a=v)
        if k in ['mix','full']:
            a.tx('主模型' if k=='mix' else '最高',417,y,26,c,'bold',a=emph)
        a.tx(defs[k],left,y,29,mix(a.mute,c,emph),'cn',a=v)
        a.tx(f'{COUNTS[k]:.0f}' if k!='uniform' else f'{COUNTS[k]:.2f}',1471,y,34,mix(a.fg,c,emph),'num','right',v)
        a.tx(f'{RATE[k]:.2f}%',1801,y,38,mix(a.fg,c,emph),'num','right',v)
        xx=1005
        a.box(xx,y-9,263,18,a.bar,.74,3)
        a.box(xx,y-9,263*v*RATE[k]/100,18,mix('7294A1',c,emph),v,3)
    midnote(a,'统一分母为 564 个题位。均匀抽题一行列出数学期望，其他行列出实际匹配数。',.77,821,size=29)

def lift(a):
    top(a,'同样多匹配 55 题，为什么有两个百分数？',62)
    v=reveal(a,0);t=a.t
    for j,(k,lab,x) in enumerate([('mix','等权混合',112),('last','照用上年',700)]):
        a.tx(lab,x,341,34,a.mute,'bold',a=v)
        a.tx(f'{COUNTS[k]:.0f}',x+175,339,80,[DEEP,INK][j],'num',a=v)
    a.tx('−',580,340,70,a.mute,'num',a=v)
    a.tx('=',1166,340,63,a.mute,'num',a=v)
    a.tx('55',1345,337,95,DEEP,'num',a=reveal(a,0,1.38))
    a.tx('个新增匹配',1517,350,38,DEEP,'bold',a=reveal(a,0,1.38))
    a.line_(112,422,1805,422,a.line,2)
    for j,(title,formula,show,unit) in enumerate([('全部验证题位作分母',r'\frac{55}{564}\times100','+9.75','个百分点'),('基线匹配数作分母',r'\frac{55}{221}\times100\%','+24.89%','相对提升')]):
        f=reveal(a,j+1);g=reveal(a,j+1,1.4,.84)
        y=515+176*j;c=[DEEP,AMBER][j]
        a.tx(title,111,y,40,a.fg,'bold',a=f)
        eq(a,formula,766,y,61,c,f)
        a.arrow(962,y,1084,y,c,3,g,14)
        a.tx(show,1144,y,76,c,'num',a=g)
        a.tx(unit,1803,y+7,34,c,'bold','right',g)
    midnote(a,'混合覆盖率 48.94%，照用上年 39.18%。这里用整数计数计算，最后才四舍五入。',a.q(3),817,size=30)

def relatives(a):
    top(a,'混合模型相对七个对照的变化')
    t=a.t;names=['uniform','last','recent','decay','conditional','avoid','full']
    for val,x,anchor in [('对照方法',112,'left'),('覆盖率差值',895,'center'),('百分点',1473,'right'),('相对变化',1805,'right')]:
        a.tx(val,x,294,31,a.mute,'bold',anchor)
    xx=593;unit=34
    for i in [0,5,10,15,20]:
        x=xx+i*unit
        a.line_(x,349,x,748,a.line,2 if i==0 else 1,.98 if i==0 else .46)
        center(a,x,771,str(i),21,a.mute,'monob',.88)
    for j,k in enumerate(names):
        y=374+j*58.5
        points,ratio=DELTA[k];v=out(t,.44+.1*j,1.09)
        c=AQUA if points>0 else WARM
        if k in ['uniform','recent','full']:
            at=['uniform','recent','full'].index(k)+1
            focus=both(t,a.q(at)-.2,a.q(at+1)-.15,.43)
        else:focus=0
        a.box(95,y-25,1725,51,c,.12*focus,3)
        a.tx(NAMES[k],110,y,36,a.fg,'bold',a=v)
        x2=xx+points*unit*v
        a.box(min(xx,x2),y-10,abs(x2-xx),20,c,.91*v,2)
        a.dot(x2,y,6+6*focus,c,v)
        a.tx(signum(points,2),1471,y,38,c,'num','right',v)
        a.tx(signum(ratio,2)+'%',1803,y,38,c,'num','right',v)
        if focus>0:a.box(1513,y-22,8,44,c,focus,2)
    midnote(a,'相对变化 ＝（混合匹配数 − 对照匹配数）÷ 对照匹配数。仅比较本研究定义的七种方法。',.61,820,size=29)

def shared(a):
    top(a,'两套方法，只在哪些名额上分出高下？',62)
    line_label(a,'同年、同一层、同一细主题，按第几次出现逐个对齐。')
    for j,(lab,num,unik,c) in enumerate([('全史频率',284,18,DEEP),('等权混合',276,10,AMBER)]):
        y=475+j*183
        a.tx(lab,113,y,39,INK,'bold',a=out(a.t,.3+j*.47))
        for i in range(564):
            fixed=i<524
            x=387+(i%94)*11.75;yy=y-41+(i//94)*15.4
            if fixed:
                f=reveal(a,1,.0045*i,.54)
                color='30697B' if i<266 else 'CBDAD8'
            else:
                f=reveal(a,2,.85*j+.032*(i-524),.41)
                color=c if i-524<unik else ('ABD8CB' if j==0 else 'F0CEB5')
            a.box(x,yy,9.15,12,color,f,1)
        a.box(1017.7,y+32,474,20,c,reveal(a,2,.85*j+.26),3,2)
        a.tx(str(num),1806,y,78,c,'num','right',reveal(a,2,2.1+.57*j))
        if j==0:center(a,1650,367,'累计匹配',31,a.mute,'bold',reveal(a,1))
    f=reveal(a,1,.44)
    a.tx('共有 524 个名额，深色为匹配部分',387,366,32,'30697B','bold',a=f)
    a.tx('266 + 18',1534,556,30,DEEP,'monob',a=reveal(a,2,2.22))
    a.tx('266 + 10',1534,737,30,AMBER,'monob',a=reveal(a,2,2.88))
    midnote(a,'各有 40 个独有名额。全史法匹配 18 个，混合法匹配 10 个，净差 8 个。',a.q(3),812,INK,32)

def paired(a):
    top(a,'跨年比较，先把同一年的结果配对')
    eq(a,r'd_y=H_{y,\mathrm{mix}}-H_{y,\mathrm{full}}',427,309,54,a.fg,reveal(a,1))
    a.tx('单位   /   题',1801,313,32,a.mute,'cn','right')
    y0=504;dy=56
    x0=240;dx=135
    for v in [-3,-2,-1,0,1]:
        y=y0-v*dy
        a.line_(181,y,1803,y,a.mute if v==0 else a.line,2 if not v else 1,.76)
        a.tx(signum(v),151,y,26,a.mute,'monob','right')
    for j,x in enumerate(DIFF):
        xx=x0+dx*j
        c=AQUA if x>0 else WARM if x<0 else BLUE
        f=out(a.t,.43+.14*j,.71)
        h=abs(x)*dy*f;y=y0-min(0,-x)*dy*(-f) if x>0 else y0
        a.box(xx-36,y,72,h,c,f,3)
        if x==0:a.dot(xx,y0,8,c,f)
        center(a,xx,y0-x*dy*f+(-28 if x>=0 else 26),signum(x),30,c,'monob',f)
        center(a,xx,739,TEST[j],30,a.mute,'monob',f)
    f=reveal(a,2)
    for x,(val,c) in enumerate([('2 胜',AQUA),('3 平',BLUE),('7 负',WARM)]):
        a.tx(val,115+x*169,813,39,c,'bold',a=f)
    a.tx('平均差   −0.67 题 / 卷',1806,810,45,a.fg,'bold','right',reveal(a,3))

def bootstrap(a):
    top(a,'让相邻两年的差值一起进入样本')
    x0=474;y0=550;r=231
    t=a.t
    def at(idx):
        b=-math.pi/2+math.pi*idx/6
        return x0+r*math.cos(b),y0+r*math.sin(b)
    for j in range(12):
        f=out(t,.2+.082*j,.52)
        a.arc(x0,y0,r,-90+30*j+10,10,a.line,4,f)
    a.arc(x0,y0,r,-110,10,WARM,4,a.step(2))
    chosen=None
    for k in range(6):
        active=both(t,a.q(3)+k*.65-.09,a.q(3)+k*.65+.82,.24)
        start=int(starts[0,k])
        if active>.15:
            chosen=(start,(start+1)%12)
            a.arc(x0,y0,r,-90+30*start+9,12,AQUA,6,active)
    for j,n in enumerate(DIFF):
        x,y=at(j);f=out(t,.18+.093*j,.56)
        glow=chosen and j in chosen
        c=AQUA if glow else (BLUE if not n else a.accent if n>0 else WARM)
        a.dot(x,y,46,a.bar if not glow else c,f)
        a.dot(x,y,46,c,f,2)
        center(a,x,y-16,str(TEST[j])[2:],21,NAVY if glow else a.mute,'monob',f)
        center(a,x,y+15,signum(n),32,NAVY if glow else c,'monob',f)
    center(a,x0,y0-28,'年度配对差',36,a.fg,'bold',reveal(a,0))
    center(a,x0,y0+37,'首尾相接',32,WARM,'cn',reveal(a,2))
    a.line_(872,277,872,827,a.line,2)
    a.tx('循环分块自助法',959,313,42,a.fg,'bold',a=reveal(a,1))
    a.tx('块长 2 年   /   有放回抽取 6 块',960,388,32,a.mute,'cn',a=reveal(a,2))
    for k in range(6):
        x=962+(k%3)*282;y=478+(k//3)*142
        fade=reveal(a,3,k*.65,.47)
        a.box(x,y,242,106,a.bar,fade,6)
        for l in range(2):
            idx=indices[0,2*k+l];d0=DIFF[idx]
            center(a,x+61+l*121,y+27,str(TEST[idx]),25,a.mute,'monob',fade)
            center(a,x+61+l*121,y+75,signum(d0),36,AQUA if d0>0 else WARM if d0<0 else BLUE,'num',fade)
        a.line_(x+121,y+13,x+121,y+91,a.line,2,fade)
    a.tx('第 1 次重抽',965,798,33,a.mute,'bold',a=reveal(a,3,3.15))
    eq(a,r'\bar d^{\,*}=-7/12\approx-0.58',1546,797,52,a.fg,reveal(a,3,3.25))

def hist(a):
    top(a,'两万次重抽，均差怎样波动？')
    line_label(a,'混合减全史    /    每根柱子表示该均差出现的次数')
    x0=190;dx=34.4;y0=719
    def xpos(k):return x0+(k+22)*dx
    for j in [0,500,1000,1500,2000]:
        y=y0-j*.172
        a.line_(171,y,1183,y,a.line,1.5)
        a.tx(str(j),156,y,24,a.mute,'monob','right')
    for ix,(k,n) in enumerate(sorted(DIST.items())):
        x=xpos(k)
        v=out(a.t,.35+ix*.061,1.53)
        h=n*.172
        colr=DEEP if -16<=k<=0 else mix(DEEP,'BECBC8',a.step(1,.02,.99))
        a.box(x-14,y0-v*h,28,v*h,colr,v,2)
    for k in [-20,-16,-12,-8,-4,0,4]:
        center(a,xpos(k),755,f'{k/12:.2f}',23,INK,'monob',out(a.t,.72))
    for k,text in [(-16,'2.5%'),(0,'97.5%')]:
        x=xpos(k);f=reveal(a,1)
        a.dash(x,383,x,720,AMBER,2.5,f,11)
        center(a,x,359,text,28,AMBER,'bold',f)
    a.line_(1235,322,1235,766,a.line,2)
    a.tx('均差的中央 95% 区间',1310,376,36,INK,'bold',a=reveal(a,1))
    for j,(name,txt,colr) in enumerate([('混合 − 全史频率','[−1.33, 0.00]',AMBER),('混合 − 照用上年','[+3.58, +5.58]',DEEP)]):
        f=reveal(a,j+2)
        y=476+j*164
        a.tx(name,1314,y,33,a.mute,'cn',a=f)
        a.tx(txt,1306,y+74,54,colr,'num',a=f)
    center(a,674,815,'每卷匹配题数之差',28,a.mute,'cn')
    a.tx('仅描述十二年的波动，不能保证未来覆盖。',1804,816,29,AMBER,'bold','right',reveal(a,4))

def sensitive(a):
    top(a,'结果对标注和参数有多敏感？')
    line_label(a,'等权混合    /    每次仅改变一个设定，其余保持不变')
    labs=['原始设定','改用首轮主码','改用第二轮主码','去掉 2009 年','半衰期 2 年','半衰期 8 年','条件收缩 3 年','条件收缩 12 年']
    for i,r in enumerate(SENS):
        y=382+i*53;v=out(a.t,.43+i*.235,.91)
        val=float(r['rate'])*100;c=WARM if i in (3,5) else BLUE if i else AQUA
        a.tx(labs[i],112,y,31,a.fg if i==0 else a.mute,'bold',a=v)
        a.line_(446,y,879,y,a.line,2,v)
        xx=446+(val-48.0)*433/2.5
        a.dot(lerp(446,xx,v),y,11,c,v)
        a.tx(f'{val:.2f}%',1081,y,36,c,'num','right',v)
    f=reveal(a,1)
    for j in range(3):
        x=446+433*j/2.5
        a.dash(x,363,x,785,a.line,1.6,.68,10)
        center(a,x,337,f'{48+j}%',23,a.mute,'monob')
    a.line_(1154,327,1154,780,a.line,2)
    a.tx('覆盖率范围',1222,372,32,a.mute,'cn',a=f)
    a.tx('48.58% – 50.18%',1219,443,53,a.accent,'num',a=f)
    g=reveal(a,2)
    a.tx('并列时改用编码降序',1222,552,35,a.mute,'bold',a=g)
    for j,(name,nums,c) in enumerate([('全史','284  →  288',a.accent),('混合','276  →  275',a.hot)]):
        y=641+91*j;v=reveal(a,3,.72*j)
        a.tx(name,1222,y,35,a.fg,'bold',a=v)
        a.tx(nums,1433,y,45,c,'bold',a=v)
    midnote(a,'全史法 96 个“分层 × 年度”组合中，有 52 个在名额边界出现同次数、同频率的并列。',a.q(2),823,size=28)

def lens(a):
    top(a,'同一份清单，三种判定标准')
    line_label(a,'全史频率法    /    同科、同题型    /    12 次回测')
    t=a.t;x0=678;dx=24.05;y0=369;dy=31.5
    modes=[('chapter','同章',BLUE),('fine','同细主题',AQUA),('action','同细主题且同动作',WARM)]
    active=sum(t>=a.q(i) for i in (1,2,3))
    for j,y in enumerate(FULL):
        yy=y0+dy*j
        a.tx(y['year'],x0-20,yy+9,23,a.mute,'monob','right',out(t,.32))
        for i in range(47):
            xx=x0+dx*i;color='42616F'
            f=out(t,.3+i*.018+j*.037,.63)
            for k,(field,_,colr) in enumerate(modes):
                change=prog(t,a.q(k+1)-.07+.017*(46-i)+j*.036,.59)
                if change>.001:color=mix(color,colr if i<int(y[field]) else '27424E',change)
            a.box(xx,yy,17,18,color,f,2)
    if active==0:
        a.tx('全部题位',110,413,43,a.mute,'bold',a=out(t,.47))
        a.tx('564',98,550,155,a.fg,'num',a=out(t,.83))
        a.tx('12 × 47',111,695,60,a.fg,'num',a=out(t,1.41))
    else:
        field,title,c=modes[active-1];n=sum(int(y[field]) for y in FULL)
        f=reveal(a,active,0,.63)
        a.tx(title,110,413,43,c,'bold',a=f)
        a.tx(n,99,546,147,c,'num',a=f)
        a.tx(f'{n/564*100:.2f}%',111,691,74,c,'num',a=f)
    midnote(a,'每行对应一年，按匹配数排列。三种口径分别计数，不能相加。',.85,813,size=32)

# Presence events in the exact evaluation order, with names hidden for the methods film.
EVT=defaultdict(list)
for row in source('events'):EVT[int(row['year']),row['group'][1]].append(int(row['actual'])>0)
assert len(EVT)==24 and all(len(v)==90 for v in EVT.values())
def brier(a):
    top(a,'清单排得好，概率就报得准吗？')
    if a.t<a.q(4):line_label(a,'把“某主题在某类题中是否至少出现一次”记成一个二元事件。',at=1)
    else:a.tx('Brier 分数     /     等权混合  0.14884       全史频率  0.14757',112,286,37,AQUA,'bold',a=reveal(a,4))
    x0=222;dy=34;y0=371
    for j,y in enumerate(TEST):
        yy=y0+dy*j
        a.tx(str(y),200,yy+12,24,a.mute,'monob','right',out(a.t,.5+.08*j))
        for k,v in enumerate(['S','L']):
            for i,did in enumerate(EVT[y,v]):
                x=x0+8.16*i
                f=out(a.t,.39+j*.08+i*.018,.61)
                colr=(AQUA if k==0 else WARM) if did else '2B4A59'
                a.box(x,yy+13*k,6.17,10.2,colr,f,1)
    a.line_(997,343,997,768,a.line,2)
    center(a,1409,392,'90 个主题 × 2 类 × 12 年',37,a.fg,'bold',reveal(a,2))
    center(a,1409,494,'2 160',97,AQUA,'num',reveal(a,3))
    eq(a,r'\mathrm{BS}=\frac{1}{N}\sum_{i=1}^{N}(p_i-y_i)^2',1409,659,64,a.fg,reveal(a,3,.72),limit=730)
    for i,(name,colr) in enumerate([('单选出现',AQUA),('综合出现',WARM),('未出现','416171')]):
        xx=224+234*i
        a.box(xx,804,17,17,colr)
        a.tx(name,xx+30,812,26,a.mute,'cn')
    center(a,1409,810,'p 为预测概率，y 取 0 或 1。分数越小越好。',29,a.mute,'cn',reveal(a,4))
def calibrate(a):
    top(a,'最高概率组，实际出现了几次？')
    x0=204;y0=735;sz=415;t=a.t
    a.tx('实际频率',114,271,29,a.mute,'bold')
    frame_grid(a,x0,y0-sz,sz,sz,5,5,.89)
    for j in range(6):
        x=x0+sz*j/5;y=y0-sz*j/5
        center(a,x,y0+35,str(20*j)+'%',23,a.mute,'monob')
        a.tx(str(20*j)+'%',181,y,23,a.mute,'monob','right')
    center(a,x0+sz/2,822,'平均预测',29,a.mute,'bold')
    v=a.phase(1,.0,.50)
    if v>0:a.dash(x0,y0,x0+sz*v,y0-sz*v,GRAY,2.8,.9,8)
    a.tx('完全校准',237,370,27,GRAY,'bold',a=reveal(a,1,.7))
    cols=[875,1070,1294,1517,1758]
    for x,tag in zip(cols,['预测区间','判断数','实际次数','平均预测','实际频率']):
        center(a,x,350,tag,30,a.mute,'bold')
    for ix,row in enumerate(BINS):
        x=x0+float(row['mean_pred'])*sz
        y=y0-float(row['observed'])*sz
        f=out(t,.8+ix*.49,.9)
        glow=a.step(2,.1,.71) if ix==4 else 0
        c=DEEP if ix!=4 else mix(DEEP,AMBER,glow)
        a.dot(x,y,10+4*glow,c,f)
        if ix==4:
            a.dot(x,y,26,AMBER,glow,3)
            p=a.step(3,.7,.68)
            a.line_(x,y-12,x,lerp(y-12,y0-sz*float(row['mean_pred']),p),AMBER,4,p)
        yy=425+67*ix
        a.box(748,yy-30,1080,60,c,glow*.1,6)
        fields=[f'[{ix*20}, {ix*20+20}'+(')' if ix<4 else ']'),row['n'],row['yes'],f"{float(row['mean_pred'])*100:.1f}%",f"{float(row['observed'])*100:.1f}%"]
        for j,(xx,tag) in enumerate(zip(cols,fields)):
            center(a,xx,yy,tag,33 if j else 29,c if j>2 or ix==4 else INK,'num' if j else 'monob',f)
        a.line_(763,yy+34,1819,yy+34,a.line,1.5,f)
    a.tx('按 20 个百分点分组，区间列的单位为 %。',768,283,32,a.mute,'cn',a=reveal(a,0))
    a.tx('最高组高估约 17.5 个百分点',767,802,37,AMBER,'bold',a=reveal(a,4))
    a.tx('按原始值计算',1813,810,27,a.mute,'cn','right',reveal(a,4))

def shrink(a):
    top(a,'概率误差降低，匹配数却没变')
    line_label(a,'探索性对照   /   把全史频率向同一层、同一门槛的平均概率收缩')
    eq(a,r'\tilde p=\frac{n\,p_F+4r}{n+4}',467,491,83,a.fg,reveal(a,1),limit=695)
    a.tx('n 为历史年数',163,658,35,a.mute,'cn',a=reveal(a,1,.7))
    a.tx('r 为同层、同门槛的均值',163,732,35,a.mute,'cn',a=reveal(a,1,.91))
    a.line_(899,348,899,770,a.line,2)
    for j,(x,name) in enumerate([(1159,'全史频率'),(1618,'收缩之后')]):
        f=reveal(a,2,j*1.18)
        center(a,x,395,name,36,a.mute,'bold',f)
        center(a,x,505,f'{BRIER["full" if j==0 else "shrink4"]:.5f}',67,a.fg if j==0 else AQUA,'num',f)
        center(a,x,701,'284 题',50,a.fg,'bold',reveal(a,3,1.24))
    a.arrow(1330,507,1449,507,AQUA,4,reveal(a,2,.92),15)
    a.arrow(1330,702,1449,702,a.mute,3,reveal(a,3,1.46),15)
    center(a,1394,607,'Brier 分数相对下降 4.06%',38,AQUA,'bold',reveal(a,3))
    midnote(a,'同一批回测中，十二年的名额分配没有改变。数字显示到小数点后五位。',a.q(4),816,size=30)

def ridge(a):
    top(a,'换成带惩罚的逻辑回归呢？')
    t=a.t
    line_label(a,'探索模型   /   每个年度、分层、主题和重复门槛构成一行')
    for i,(l,val,detail) in enumerate([('每个历史起点','1 075 行','含全部门槛'),('每行输入','14 项特征','频率、近期偏差、间隔等'),('标准化','只用训练期','每轮重新拟合')]):
        x=117+i*564;f=reveal(a,0 if i<2 else 1,i*.27)
        a.tx(l,x,378,32,a.mute,'bold',a=f)
        a.tx(val,x,454,54,DEEP,'bold',a=f)
        a.tx(detail,x,527,30,a.mute,'cn',a=f)
        if i<2:a.line_(x+500,361,x+500,541,a.line,2,f)
    a.line_(111,583,1803,583,a.line)
    f=reveal(a,2)
    eq(a,r'\min_{\beta_0,\,\beta}\ \sum_i\left[\log(1+e^{z_i})-y_i z_i\right]+\Vert\beta\Vert_2^2',663,674,58,INK,f,limit=1097)
    eq(a,r'z_i=\beta_0+x_i^{\mathsf{T}}\beta',1510,668,52,DEEP,f)
    a.tx('截距不惩罚',1375,749,29,a.mute,'cn',a=f)
    midnote(a,'每卷平均匹配 23.25 题。全史为 23.67 题。逻辑回归的 Brier 分数为 0.14305。',a.q(3),819,DEEP,31)
def audit(a):
    top(a,'换一套代码，结果能否复现？')
    t=a.t
    line_label(a,'原程序逐项取较小值，独立实现把重复名额展开后计算集合交集。',at=1)
    y0=407;x0=246;dx=83
    for j,y in enumerate(TEST):
        center(a,x0+dx*j,352,str(y)[2:],26,a.mute,'monob',out(t,.5+.12*j))
    for k,key in enumerate(METHOD_ORDER):
        yy=y0+k*50
        a.tx(NAMES[key],105,yy,25,a.mute,'bold',a=out(t,.49+k*.09))
        for j,y in enumerate(TEST):
            x=x0+j*dx
            f=out(t,.55+j*.082+k*.09,.53);h=reveal(a,2,.12*j+.12*k,.45)
            a.box(x-34,yy-18,68,36,mix(a.bar,DEEP,h),f,3)
            a.tick(x,yy,10,WHITE,h,3)
    a.line_(1254,338,1254,778,a.line,2)
    f=reveal(a,2,1.21)
    center(a,1538,397,'12 年 × 8 种方法',33,a.mute,'bold',reveal(a,0))
    center(a,1539,501,'96 / 96',84,AQUA,'num',f)
    center(a,1539,593,'最大绝对差小于十亿分之一题',28,a.mute,'cn',f)
    center(a,1538,697,'替换当年和未来标签',35,a.fg,'bold',reveal(a,3))
    center(a,1538,763,'预测结果不变',38,WARM,'bold',reveal(a,3,1.32))
    midnote(a,'程序未直接使用未来标签。研究者事先接触过题面和全期码表，仍有事后偏差。',a.q(4),822,size=30)

def final(a):
    a.base();t=a.t
    a.tx('改进的幅度，取决于比较对象。',107,227,78,a.fg,'serif',a=out(t,.05,.52))
    for j,(name,k,color) in enumerate([('照用上年','last',a.mute),('等权混合','mix',AQUA),('全史频率','full',WARM)]):
        x=121+575*j
        f=out(t,.36+.44*j,1.05)
        a.tx(name,x,365,41,color,'bold',a=f)
        a.tx(f'{RATE[k]:.2f}%',x-8,486+19*(1-f),92,color,'num',a=f)
        a.tx(f'{COUNTS[k]:.0f}  /  564',x,593,39,a.mute,'monob',a=f)
        if j!=2:a.line_(x+489,337,x+489,622,a.line,2,f)
    a.line_(110,674,1806,674,a.line,2)
    a.tx('以全史法为基准，满覆盖的倍数上限',115,745,35,a.mute,'cn',a=reveal(a,2))
    eq(a,r'\frac{564}{284}\approx 1.99',1039,752,57,a.fg,reveal(a,3))
    a.tx('2027 年尚待验证',1802,738,43,WARM,'bold','right',reveal(a,4))
    f=reveal(a,4)
    a.tx('历史主题覆盖率无法推出原题命中率或考试得分。',115,826,29,a.accent,'cn',a=f)
    alpha=prog(t,a.scene.length/FPS-.83,.72)
    if alpha>0:a.box(0,0,W,H,NAVY,alpha)
