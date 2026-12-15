"""A compact, self-contained print companion to the methods film."""
from evidence import *
from story import FPS
from timeline import stamp
import matplotlib as mpl
from matplotlib import mathtext, font_manager
import base64,io,html,os,shutil
from playwright.sync_api import sync_playwright

DST=OUT/'evidence'
mpl.rcParams['mathtext.fontset']='stix'
mpl.rcParams['svg.fonttype']='path'
mpl.rcParams['svg.hashsalt']='study408'

def eq(expr,h=58):
    buf=io.BytesIO()
    mathtext.math_to_image('$'+expr+'$',buf,prop=font_manager.FontProperties(size=22,math_fontfamily='stix'),format='svg',color='#083d43',dpi=96)
    return f'<img class="eq" alt="{html.escape(expr)}" style="height:{h}px" src="data:image/svg+xml;base64,{base64.b64encode(buf.getvalue()).decode()}">'

def table(headers,lines,emph=()):
    s='<table><thead><tr>'+''.join(f'<th>{x}</th>' for x in headers)+'</tr></thead><tbody>'
    for i,line in enumerate(lines):
        mark=' class="emph"' if i in emph else ''
        s+='<tr'+mark+'>'+''.join(f'<td>{x}</td>' for x in line)+'</tr>'
    return s+'</tbody></table>'

def when(key):
    sc=next(s for s in SC if s.key==key)
    return stamp(sc.start)[3:]

def page(k,tag,title,topic,body):
    return f'''<section><header><strong>408</strong><b>预测研究　／　公式、回测与基线比较</b><span>{k:02}　{tag}</span></header>
    <div class="body"><div class="kicker">视频定位　{when(topic)}</div><h1>{title}</h1>{body}</div>
    <footer><span>2009—2026 年　／　回顾性研究　·　方法附录</span><b>{k:02} / 06</b></footer></section>'''

def doc():
    rates=[]
    for k in METHOD_ORDER:
        delta,rel=DELTA[k]
        rates.append([NAMES[k],(str(int(COUNTS[k])) if k!='uniform' else '168.0965*'),f"{COUNTS[k]/12:.2f}",f'{RATE[k]:.2f}%',f'{delta:+.2f}' if k!='mix' else '—',f'{rel:+.2f}%' if k!='mix' else '—'])
    out=page(1,'主要结果','预测提高了多少？','cold',f'''
    <p class="intro">预设的混合模型对上 276 个验证题位。照用上一年只对上 221 个，给全部历年同样权重则对上 284 个。两种比较得到方向相反的结果。</p>
    <div class="hero"><div><b>+9.75</b> 个百分点<p>混合相对照用上年</p></div><div><b>−1.42</b> 个百分点<p>混合相对全史频率</p></div></div>
    <h2>八种方法在相同年度上的表现</h2>
    {table(['方法','累计匹配','每卷','覆盖率','差值¹','相对变化¹'],rates,(0,3))}
    <p class="note">¹ 两个差值列均以等权混合作为被评方法，以本行方法作对照。差值单位为百分点。<br>* 均匀抽题行使用解析期望。所有百分比均从原始值计算，最后一步舍入。</p>
    <h2>同样的 55 个新增匹配，两种分母</h2>
    <div class="formula">{eq(r'100\cdot\frac{276-221}{564}=9.75\quad(\mathrm{pp})',47)}{eq(r'\frac{276-221}{221}\times100\%=24.89\%',47)}</div>
    <p>一个回答全部验证题位里增加多少，另一个回答相对原有匹配数增加多少。若单独比较全史与照用上年，差额是 63 题，增加 11.17 个百分点，相对增幅为 28.51%。</p>
    <div class="call">本研究没有同口径的外部机构预测清单。这里的“准确率”只指历史细主题覆盖率，不能换算为原题重现率、得分率或全网排名。</div>''')
    out+=page(2,'数据与指标','846 道题怎样变成 12 次检验','sample',f'''
    <p class="intro">唯一题源是用户提供的 204 页汇编。卷首 2 页，大纲 14 页，试卷区 188 页。五项统计方法文献用于说明模型和评价依据，未增加独立样本。</p>
    <h2>按原卷定位，按整题计数</h2>
    <p>两条路径分别读取版面文本和横坐标 79.37 ± 0.10 pt 处的题号。按年份、题号、页码逐一比对，两路的 846 个位置均吻合。末卷为 2026 年回忆整理版。坐标吻合无法保证所有文字和图形都准确。</p>
    {table(['观察对象','数量','进入模型的方式'],[['年度试卷','18','最早六年用于初始化，后十二年逐年检验'],['整题','846','720 道单选和 126 道综合，每题只取一个主码'],['可辨任务','374','来自 125 道综合题，不追加到样本分母'],['码表','90','四科共 24 章，90 个细主题中有 87 个作过主码']])}
    <h2>标注一致性与预测覆盖率分别计算</h2>
    <p>四个代理分科初标，另两个复标。831 个主标签相同，15 处分歧逐项裁决。令 pₒ 为直接一致比例，pₑ 为两轮主码边际比例乘积之和。两轮模型同源，可能产生共同误差。</p>
    <div class="formula">{eq(r'p_o=\frac{831}{846},\quad p_e=\sum_t p_{1t}p_{2t}\approx0.01466,\quad \kappa=\frac{p_o-p_e}{1-p_e}\approx0.982',56)}</div>
    <h2>年度匹配采用多重集交集</h2>
    <p>g 是学科与题型组成的分层，t 是细主题。对目标年 y，取预测数 m 和观察数 c 的较小值。重复的预测名额最多与相同数量的实际题位相抵。每年固定 47 个名额，按题数等权。</p>
    <div class="formula">{eq(r'H_y=\sum_{g,t}\min(m_{ygt},c_{ygt}),\qquad R=\frac{\sum_{y=2015}^{2026}H_y}{12\times47}',57)}</div>
    <p class="note">2009—2014 年预测 2015 年，加入 2015 年后再预测 2016 年，直到 2026 年。主码由全期码表定义，因此检验是回顾性的。12 × 47 是计数分母，不能当作 564 个独立年度。</p>''')
    out+=page(3,'模型推导','从尾概率推导最优名额分配','expectation',f'''
    <p class="intro">给定某个主题的真实出现次数 C，分配第 j 个名额时，新增匹配的条件是 C 至少为 j。该名额的预期贡献恰好是这个事件的概率。</p>
    <div class="formula">{eq(r'\min(m,C)=\sum_{j=1}^{m}\mathbf{1}\{C\geq j\},\qquad\mathrm{E}[\min(m,C)]=\sum_{j=1}^{m}\mathrm{P}(C\geq j)',58)}</div>
    <p>同一主题的边际贡献随 j 非增。分层内选最大的 K 项即可最大化估计的期望匹配数。若一个更大的边际量落选，替换较小的入选项就能增加目标值。并列先选较小 j，再按编码升序。这里用到期望可加性，无须假设主题之间独立。</p>
    <h2>三种概率的等权混合</h2>
    <p>记 Iᵢ 为第 i 年是否达到门槛的指示值，aᵢ 是该年距训练末年的年数。全史估计按年等权。衰减估计的半衰期为四年。条件估计只使用上一年状态相符的历史转移。</p>
    <div class="formula">{eq(r'p_F=\frac{1}{n}\sum_i I_i,\quad w_i=2^{-a_i/4},\quad p_D=\frac{\sum_i w_iI_i}{\sum_i w_i}',58)}</div>
    <div class="formula">{eq(r'p_C=\frac{v+6p_F}{u+6},\qquad p_M=\frac{p_F+p_D+p_C}{3}',49)}</div>
    <p>u 为符合条件的转移次数，v 是其中下一年达到门槛的次数。加入六个等效年份可降低极少数转移带来的极端概率。零个合格转移时，条件估计回到全史频率。</p>
    <h2>首轮匿名算例　·　G01 层 T25</h2>
    <p>六年计数依次为 0、0、1、2、1、1。首名额合格转移为三次，均达到门槛，修正后为 (3＋6 × 4/6) / 9 = 7/9。</p>
    {table(['门槛','全史','衰减','条件','混合','名次'],[[f'至少 {i+1} 次']+[f'{x:.4f}' for x in v]+[str(example_ranks[i])] for i,v in enumerate(profiles)],(0,))}
    <p class="note">该层有 29 个主题、11 个名额，形成 319 个候选项。排第 4 的首项入选，第 19 的第二项落选。完整算例保存在 03-example.csv 和 04-ranking.csv。</p>''')
    out+=page(4,'对照与分解','如何定义随机对照和真正的差异','uniform',f'''
    <p class="intro">主模型只有一个。七个对照中，既有最简单的均匀抽取，也有使用全部历史的强参照。为避免抽到一份碰巧有利的清单，随机法直接计算理论期望。</p>
    <h2>均匀抽题的解析期望</h2>
    <p>在 T 个主题中独立、等概率、有放回地抽取 K 次。某个主题被抽中的次数 X 服从二项分布。给定它实际出现 c 次，覆盖数的期望可写成两种等价形式。</p>
    <div class="formula">{eq(r'\mathrm{E}\,[\min(X,c)]=\sum_{j=1}^{c}\mathrm{P}(X\geq j)=\sum_{i=0}^{K}\min(i,c)\binom{K}{i}\frac{(T-1)^{K-i}}{T^K}',60)}</div>
    <p>在所有层内对主题求和，再对十二个年度取平均，得到每卷 14.00804197 题。其 29.80% 为期望覆盖率。相对于这一较弱对照，混合模型的相对增幅为 64.19%。</p>
    <h2>共同选择与各自独有的选择</h2>
    <p>分层内按年度、细主题和重复序号对齐。混合与全史有 524 个共同名额，占 564 个名额的 92.91%。它们对结果的贡献相同，无法解释两种方法的差距。</p>
    {table(['清单部分','名额','匹配','组内匹配率'],[['共同','524','266','50.76%'],['全史独有','40','18','45.00%'],['混合独有','40','10','25.00%']])}
    <h2>保持清单不动，改变判定规则</h2>
    {table(['对全史法的判定条件','累计匹配','覆盖率'],[['章节相同','399','70.74%'],['细主题相同','284','50.35%'],['细主题与解题动作都相同','171','30.32%']],(1,))}
    <p class="note">同一方法的三次独立评估均要求同科、同题型，细主题与动作的比较采用该主题在训练期最常出现的动作。三行不能累加。宽松的章级结果不代表知道题目要求完成的具体任务。</p>''')
    blocks=''
    for z,freq in sorted(DIST.items()):
        xx=35+(z+22)*20
        amount=128*freq/max(DIST.values())
        col='#087668' if -16<=z<=0 else '#b9cfc8'
        blocks+=f'<rect x="{xx}" y="{143-amount:.3f}" width="16" height="{amount:.3f}" fill="{col}" rx="1"/>'
    for z in [-20,-16,-12,-8,-4,0,4]:
        xx=43+(z+22)*20
        blocks+=f'<text x="{xx}" y="163" font-size="13" text-anchor="middle" fill="#415e65">{z/12:.2f}</text>'
    for q in (-16,0):
        xx=43+(q+22)*20
        blocks+=f'<path d="M{xx},6 L{xx},143" stroke="#b24d28" stroke-width="1.6" stroke-dasharray="4 4"/>'
    years=table(['年份']+[str(y)[2:] for y in TEST],[['混合']+list(BY_YEAR['mix']),['全史']+list(BY_YEAR['full']),['差值']+list(DIFF)],(2,))
    out+=page(5,'配对与稳健性','从年度差值到抽样分布','paired',f'''
    <p class="intro">同卷题目相互关联，逐年的训练窗口也高度重叠。配对时先在每一年内部相减，再对年度差值成块抽样。</p>
    <div class="years">{years}</div>
    <h2>以两个连续年份为一块</h2>
    <p>令 dᵧ 为同一年混合减全史的匹配数差。十二个年度环形排列，末年与首年相邻。每次有放回选六个起点，取各起点及其下一年，重算十二个差值的平均数。原程序用种子 4082027 重抽 20,000 次。</p>
    <svg class="histfig" viewBox="0 0 648 174" xmlns="http://www.w3.org/2000/svg" aria-label="混合减全史的重抽均差分布">{blocks}</svg>
    <p class="note">横轴为每卷匹配数之差，柱高表示出现次数。虚线标出第 2.5 与第 97.5 百分位数。</p>
    {table(['配对差','均差，题/卷','中央 95% 区间','胜 / 平 / 负'],[['混合减全史','−0.67','[−1.33, 0.00]','2 / 3 / 7'],['混合减照用上年','+4.58','[+3.58, +5.58]','11 / 1 / 0']])}
    <p>随片脚本还对块和分布做六次离散卷积，精确计入 12⁶ = 2,985,984 组等可能起点。混合减全史的两端仍为 −4/3 与 0。这项复核只去除了模拟误差，无法增加独立年份。</p>
    <h2>区间取决于假设</h2>
    <p>块长改为 1、3、4 年时，上端点分别为 −0.08、−0.08、−0.25。变更主码、训练起点或参数时，八组设定的混合覆盖率落在 48.58% 至 50.18% 之间。原结果只支持描述性比较，不能提供未来覆盖保证。</p>''')
    out+=page(6,'校准与证据边界','概率误差和匹配数会分离','brier',f'''
    <p class="intro">按是否至少出现一次评分。90 个细主题 × 2 类题型 × 12 年，得到 2,160 个二元判断。每项的真实结果取 0 或 1，概率的平均平方误差越低越好。</p>
    <div class="formula">{eq(r'\mathrm{BS}=\frac{1}{N}\sum_{i=1}^{N}(p_i-y_i)^2,\qquad\tilde p=\frac{np_F+4r}{n+4}',61)}</div>
    <p>混合模型最高一档有 86 个判断，平均估计 87.31%，实际出现 60 次，实际比例 69.77%。两者相差约 17.54 个百分点。分组校准不能代替逐项计算 Brier 分数。</p>
    {table(['估计方法','每卷匹配','Brier 分数'],[['等权混合','23.00','0.14884124'],['全史频率','23.67','0.14756891'],['全史向同层均值收缩','23.67','0.14157901'],['逻辑回归，全部门槛','23.25','0.14305209']],(2,))}
    <p>收缩估计以四个等效年份将全史频率拉向同一层、同一门槛的平均概率 r。相对全史的误差降低 4.06%，十二张清单的入选名额逐年相同。收缩和回归都是探索性结果。</p>
    <h2>带二次惩罚的逻辑回归</h2>
    <div class="formula">{eq(r'\min_{\beta_0,\beta}\ \sum_i[\log(1+\exp z_i)-y_i z_i]+\Vert\beta\Vert_2^2,\qquad z_i=\beta_0+x_i^\mathrm{T}\beta',54)}</div>
    <p>每个历史起点 1,075 行，14 个特征。标准化与拟合都只用更早的数据，截距免罚。重叠的训练样本不能视为新增独立年度。置换当年与之后的标签不改变当轮清单，仍无法排除研究者既有认知的影响。</p>
    <h2>资料与方法依据</h2>
    <div class="refs"><p>唯一题源为用户提供的历年汇编，版本 3542f75。完整书目信息、摘要值及复算边界见同目录《研究复核说明》。2027 年真实覆盖率尚待检验。</p>
    <p>Cohen (1960)　名义量表一致性　·　Tashman (2000)　滚动预测检验<br>Brier (1950)　概率评分　·　Gneiting 与 Raftery (2007)　严格适当评分规则<br>Politis 与 Romano (1992)　循环分块重抽样</p></div>''')
    return out
CSS="""
*{box-sizing:border-box}
@page{size:A4;margin:0}
html,body{margin:0;background:#eaf0ee;color:#0d2c38;font:15px/1.58 'Noto Sans CJK SC','Microsoft YaHei',sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{background:#fffefa;width:210mm;height:297mm;margin:0 auto;position:relative;break-before:page;padding:0 17mm}
section:first-child{break-before:auto}
header,footer{position:absolute;left:17mm;right:17mm;display:flex;align-items:center;gap:12px;font-size:12px;color:#41606a}
header{top:9mm;border-bottom:1px solid #95bdb4;padding-bottom:9px}
header strong{font:bold 24px/1.1 'DejaVu Sans';color:#007665}
header span,footer b{margin-left:auto}
footer{bottom:9mm;border-top:1px solid #aecbc2;padding-top:8px}
.body{padding-top:25mm}
.kicker{font-size:13px;color:#007565;font-weight:700;font-variant-numeric:tabular-nums;letter-spacing:.6px}
h1{font:700 31px/1.42 'Noto Serif CJK SC',serif;margin:6px 0 12px;letter-spacing:-.3px}
h2{font:bold 18px/1.6 'Noto Sans CJK SC';margin:18px 0 6px;color:#00695d}
p{margin:6px 0 10px;text-align:justify}
.intro{font-size:16px;line-height:1.66;color:#184155}
.hero{display:flex;gap:20px;background:#0d2b38;color:white;border-radius:5px;padding:15px 26px 13px;margin:16px 0}
.hero>div{width:50%}.hero>div+div{padding-left:24px;border-left:1px solid #466978}
.hero b{font:bold 41px 'DejaVu Sans';color:#6de6c6}
.hero>div+div b{color:#ffb37b}
.hero p{margin:5px 0 0;color:#e0eeed;font-size:14px}
.call{border-left:4px solid #bc562d;background:#fff2e5;color:#763415;padding:11px 14px;margin-top:17px;line-height:1.58;font-size:14px}
.formula{display:flex;align-items:center;justify-content:space-evenly;gap:18px;background:#eff6f2;padding:9px 12px;margin:10px 0 11px;border-left:3px solid #088170}
.eq{max-width:95%;min-width:0;object-fit:contain}
table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.47;font-variant-numeric:tabular-nums;margin:9px 0 11px}
td,th{text-align:right;padding:6px 9px;border-bottom:1px solid #d1dfda}
td:first-child,th:first-child{text-align:left}
th{color:white;background:#173b49;font-size:13px}
.emph td{color:#006a5c;background:#e1f3eb;font-weight:700}
section:nth-child(2) td:last-child,section:nth-child(2) th:last-child{text-align:left;padding-left:23px}
.years td,.years th{padding:5px 5px;font-size:13px}
.histfig{display:block;margin:auto;width:90%;height:150px}
.note,.refs p{font-size:13px;color:#3f5b66;line-height:1.63;text-align:left}
@media screen{section{margin:28px auto;box-shadow:0 3px 16px #19262512}}
@media print{html,body{background:#fffefa}section{margin:0}}
"""

def make():
    DST.mkdir(exist_ok=True,parents=True)
    htmlout='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>408 预测研究 · 方法与结果核算</title><style>'+CSS+'</style></head><body>'+doc()+'</body></html>'
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
        p=b.new_page(viewport={'width':900,'height':1230})
        p.emulate_media(media='print')
        p.set_content(htmlout,wait_until='load')
        p.evaluate("document.fonts.ready")
        p.evaluate("""()=>{document.querySelectorAll('section').forEach(page=>{
          const body=page.querySelector('.body'),end=()=>page.querySelector('footer').getBoundingClientRect().top - body.getBoundingClientRect().bottom;
          let gap=end();let z=1;
          while(gap<15&&z>.87){z-=.005;body.style.zoom=z;gap=end()}
        })}""")
        print(p.evaluate("""()=>[...document.querySelectorAll('section')].map(section=>({space:Math.round(section.querySelector('footer').getBoundingClientRect().top-section.querySelector('.body').getBoundingClientRect().bottom),scale:section.querySelector('.body').style.zoom}))"""))
        assert p.evaluate("Array.from(document.images).every(x=>x.complete&&x.naturalWidth>0)")
        assert p.evaluate("[...document.querySelectorAll('section')].every(s=>s.querySelector('footer').getBoundingClientRect().top-s.querySelector('.body').getBoundingClientRect().bottom>10)")
        (DST/'408-methods.html').write_text(p.content())
        p.pdf(path=str(DST/'408-methods.pdf'),prefer_css_page_size=True,print_background=True,tagged=True,outline=True)
        b.close()
    import fitz
    from PIL import Image
    with fitz.open(DST/'408-methods.pdf') as pdf:
        assert len(pdf)==6,len(pdf)
        tx=''.join(pg.get_text() for pg in pdf)
        assert all(s in tx for s in ['50.35%','48.94%','24.89%','2,985,984','0.14157901','抽样分布'])
        thumbs=[]
        for k,pg in enumerate(pdf):
            pix=pg.get_pixmap(matrix=fitz.Matrix(1.08,1.08))
            im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
            im.save(TEMP/f'paper-{k+1}.png')
            thumbs.append(im.resize((392,555),Image.Resampling.LANCZOS))
        proof=Image.new('RGB',(1191,1121),'#99b0b0')
        for k,im in enumerate(thumbs):proof.paste(im,(k%3*397,k//3*561))
        proof.save(TEMP/'pages.png')
    print('Print companion, 6 pages. Text and figure checks passed.')
if __name__=='__main__':make()
