"""Research paper. Pull all quantitative displays directly from archived CSVs."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "materials" / "src"))
from book import Book, build, hint
from common import CHAPTER, DATA, OUT, SUBJECTS, TOPIC, YEARS, key, load
from content import paras, pre, table
from forecast import METHODS


def pct(x):
    return f"{100 * x:.1f}%"


def dec(x, n=2):
    return f"{float(x):.{n}f}"


def lead(t):
    return f'<p class="lead">{t}</p>'


def section(n, t, subtitle=""):
    return f'<div class="kicker">{n}</div><h2>{t}</h2>' + (lead(subtitle) if subtitle else "")


def h(t):
    return f"<h3>{t}</h3>"


def cap(t):
    return f'<div class="cap">{t}</div>'


def note(t):
    return f'<div class="note">{t}</div>'


def formula(t):
    return f'<div class="formula">{t}</div>'


def art(inner, height, width=660, label="图"):
    return (
        f'<svg class="chart" role="img" aria-label="{label}" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">'
        + inner
        + "</svg>"
    )


def line(x1, y1, x2, y2, col="#b8c8d2", sw=1, extra=""):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{col}" fill="none" stroke-width="{sw}" {extra}/>'


ink = "#153652"
teal = "#007670"
orange = "#a24c24"
dull = "#516979"


def lab(x, y, s, size=12, color=ink, anchor="middle", bold=False):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">{s}</text>'


def rect(x, y, w, h, col, rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{col}"/>'


def bars(labels, values, maximum=47, color=teal, suffix="", digits=1):
    base = 143
    scale = 414 / maximum
    w = 660
    x = ""
    for i, (k, v) in enumerate(zip(labels, values)):
        y = 9 + 30 * i
        x += (
            lab(base - 14, y + 13, k, 13, ink, "end")
            + rect(base, y, 414, 16, "#ebf0f2")
            + rect(base, y, v * scale, 16, color[i] if isinstance(color, list) else color)
        )
        x += lab(base + 425, y + 13, f"{v:.{digits}f}" + suffix, 13, ink, "start", True)
    return art(x, 30 * len(labels) + 6, w, "各组比较，纵向为类别，横向为平均覆盖题数或年份")


def heat(items, keys, names, mode="topic", num=True):
    x = ""
    X = 166
    Y = 32
    dx = 27
    dy = 22
    for i, y in enumerate(YEARS):
        x += lab(X + dx * i + 12, 20, str(y)[2:], 11, dull)
    for j, (k, title) in enumerate(zip(keys, names)):
        x += lab(X - 10, Y + j * dy + 14, title, 12.7, ink, "end")
        for i, y in enumerate(YEARS):
            count = items[k, y]
            fill = ["#eff3f4", "#96cfc6", "#238982", "#0a4a58"][min(count, 3)]
            x += rect(X + dx * i, Y + dy * j, dx - 2, dy - 2, fill)
            if count and num:
                x += lab(
                    X + dx * i + (dx - 2) / 2,
                    Y + dy * j + 14,
                    count,
                    12,
                    ink if count == 1 else "white",
                )
    return art(x, Y + dy * len(keys) + 3, label="年度题数矩阵，空白表示零题")


def trend(folds):
    H = 246
    dx = 51
    X = 56
    Y = 203
    ly = lambda y: Y - (y - 10) * 8.15
    x = ""
    for t in range(10, 31, 5):
        x += line(45, ly(t), 632, ly(t), "#d6e0e4") + lab(34, ly(t) + 4, t, 11, dull, "end")
    for i, y in enumerate(range(2015, 2027)):
        x += lab(X + i * dx, Y + 19, str(y), 11.5, dull)
    for j, (m, co, kind) in enumerate([("full", ink, 0), ("mix", teal, 1), ("last", orange, 2)]):
        x += line(
            85 + j * 183,
            16,
            115 + j * 183,
            16,
            co,
            2.8,
            'stroke-dasharray="5 4"' if kind == 2 else "",
        ) + lab(123 + j * 183, 21, METHODS[m], 13, co, "start", True)
        pts = [(X + i * dx, ly(int(r["fine"]))) for i, r in enumerate(folds[m])]
        for (a, b), (c, d) in zip(pts, pts[1:]):
            x += line(a, b, c, d, co, 2.5, 'stroke-dasharray="5 4"' if kind == 2 else "")
        for a, b in pts:
            if kind == 0:
                x += rect(a - 4, b - 4, 8, 8, co)
            else:
                x += (
                    f'<circle cx="{a}" cy="{b}" r="3.5" fill="{co}" stroke="white" stroke-width="1"/>'
                )
    x += lab(338, 243, "招生年", 11.5, dull)
    return art(x, H, label="逐年细主题命中数比较，纵轴从 10 题起")


def calib(rs):
    x = ""
    X = 50
    Y = 225
    w = 197
    for i in range(6):
        xx = X + w * i / 5
        yy = Y - w * i / 5
        x += line(X, yy, X + w, yy, "#dde5e9") + lab(
            X - 10, yy + 4, str(i * 20) + "%", 11, dull, "end"
        )
        x += lab(xx, Y + 17, str(i * 20) + "%", 11, dull)
    x += line(X, Y, X + w, Y - w, "#8298a3", 1.5, 'stroke-dasharray="5 3"')
    pts = []
    for r in rs:
        xx = X + w * float(r["mean_pred"])
        yy = Y - w * float(r["observed"])
        pts.append((xx, yy))
    for p, q in zip(pts, pts[1:]):
        x += line(*p, *q, teal, 2.5)
    for xx, yy in pts:
        x += f'<circle fill="{teal}" stroke="white" stroke-width="1.5" cx="{xx}" cy="{yy}" r="5"/>'
    x += lab(50, 14, "实际出现率", 12, ink, "start") + lab(149, 262, "组内平均预测值", 12, dull)
    for i, t in enumerate(["预测值区间", "事件数", "平均预测", "实际比例"]):
        x += lab(347 + 84 * i, 44, t, 12, ink, "middle", True)
    x += line(297, 55, 645, 55, ink, 1.3)
    for j, r in enumerate(rs):
        y = 76 + 30 * j
        x += line(297, y + 10, 645, y + 10)
        for i, s in enumerate(
            [
                ["[0, .2)", "[.2, .4)", "[.4, .6)", "[.6, .8)", "[.8, 1]"][j],
                r["n"],
                pct(float(r["mean_pred"])),
                pct(float(r["observed"])),
            ]
        ):
            x += lab(347 + 84 * i, y, s, 12.8, teal if i == 3 else ink, "middle", i == 3)
    return art(x, 268, label="等权混合的校准图与分箱样本量")


def timelines():
    x = ""
    for i, y in enumerate(range(2009, 2027)):
        x += lab(142 + i * 27 + 12, 18, str(y)[2:], 12, dull)
    for j, y in enumerate([2015, 2016, 2017, 2022, 2026, 2027]):
        dy = 29 + j * 25
        x += lab(128, dy + 14, f"{y} 年" + ("预报" if y == 2027 else "回测"), 13, ink, "end")
        for i, u in enumerate(range(2009, 2028)):
            xx = 142 + 27 * i
            x += rect(xx, dy, 25, 19, teal if u < y else orange if u == y else "#e9eff0")
    x += lab(640, 18, "27", 12, dull)
    x += (
        rect(158, 193, 16, 12, teal)
        + lab(180, 204, "训练年份", 12, dull, "start")
        + rect(307, 193, 16, 12, orange)
        + lab(329, 204, "当年检验或预测", 12, dull, "start")
        + rect(489, 193, 16, 12, "#e9eff0")
        + lab(511, 204, "不可使用", 12, dull, "start")
    )
    return art(x, 216, label="扩展窗口示意，省略部分中间年份")


style = """
.study .body{font-size:10.62pt;line-height:1.74}
.study .body.mild{font-size:10.4pt;line-height:1.67}
.study .body.dense{font-size:10.2pt;line-height:1.6}
.study .body.loose{font-size:10.95pt;line-height:1.82}
.study h1{font-family:var(--serif);font-size:25pt;line-height:1.33;margin:2mm 0 3mm}
.study h2{font-size:17pt;letter-spacing:.15pt;margin-bottom:3mm}
.study h3{font-size:11.45pt;margin:4.4mm 0 1.6mm}
.study .kicker{font:700 9.2pt/1.5 var(--sans);color:var(--accent);margin-bottom:1.75mm;letter-spacing:1pt}
.study .lead{font:500 11pt/1.72 var(--sans);color:#253f52;padding:0 0 3.2mm;margin:0 0 4.2mm;border-bottom:.85pt solid #afc2cc}
.study .chart{width:100%;margin:2.2mm auto .8mm;display:block;font-family:var(--sans)}
.study .cap{font:9pt/1.58 var(--sans);color:#47616e;margin:1.2mm 0 2.8mm}
.study .tbl{font-size:9.35pt;margin:3mm 0}
.study .tbl td,.study .tbl th{padding:1.45mm 1.25mm}
.study .dense .tbl td,.study .dense .tbl th,.study .slim td,.study .slim th{padding:1.1mm 1.15mm}
.study .tbl.textual th,.study .tbl.textual td{text-align:left}
.study .tbl.textual td:first-child,.study .tbl.textual th:first-child{white-space:nowrap;padding-right:3mm}
.study .tbl.wide td:last-child,.study .tbl.wide th:last-child{text-align:left}
.study .formula{font:500 10.4pt/1.6 var(--sans);color:var(--ink);margin:3.4mm 0;padding:2.5mm 3mm;text-align:center;background:#f0f5f7}
.study .note{font:9.25pt/1.62 var(--sans);margin-top:3mm;color:var(--muted)}
.study .med{font:500 11.2pt/1.55 var(--sans);color:var(--accent);margin:1.4mm 0 4mm}
.study .meta{font:9.5pt/1.55 var(--sans);color:var(--muted);padding:2.7mm 0;border-top:.9pt solid #8ba3ae;border-bottom:.9pt solid #8ba3ae;display:flex;justify-content:space-between;margin-bottom:4mm}
.study .number{font:700 22pt/1.3 var(--sans);color:var(--accent);margin-bottom:.8mm}
.study .results{display:grid;grid-template-columns:repeat(3,1fr);gap:5mm;margin:5mm 0}
.study .results>div{font:9.2pt/1.6 var(--sans);border-top:1.25pt solid var(--accent);color:#334f60;padding-top:2.8mm}
.study .refs p{font:9.7pt/1.64 var(--sans);padding-left:7.5mm;text-indent:-7.5mm;overflow-wrap:anywhere}
.study .refs{margin:2.5mm 0}.study .refs a{color:#116662;text-decoration:underline;text-underline-offset:1.5px}.study .spec td:nth-child(3){text-align:left;padding-left:5mm}
.study .tight h3{margin-top:3mm}
.study .tight .tbl{margin:2.2mm 0}
.study .tight .lead{margin-bottom:2.6mm}
.study .tight .cap{margin-bottom:1.6mm}
.study .tight p+p{margin-top:1.5mm}
.study .tight .formula{padding:1.9mm 2mm;margin:2.6mm 0}
.study .number small{font-size:13pt}
.study .emcell{font-weight:700;color:var(--accent)}
.study .mono{font:9.7pt/1.5 var(--mono);overflow-wrap:anywhere}
"""


def kpis(a):
    return (
        '<div class="results">'
        + "".join(f'<div><div class="number">{v}</div>{s}</div>' for v, s in a)
        + "</div>"
    )


def highlight(s, txt):
    return s.replace("<tr><td>" + txt + "</td>", '<tr class="em"><td>' + txt + "</td>")


def study():
    b = Book(
        "study",
        "04-study",
        "408 考点预测研究",
        "2009—2026 年全样本研究　／　2027 级初试预测　　v1.0",
        style,
    )
    rows = load(DATA / "items.csv")
    tasks = load(DATA / "tasks.csv")
    ctx = load(DATA / "contexts.tsv")
    sm = {r["method"]: r for r in load(OUT / "summary.csv")}
    ff = load(OUT / "folds.csv")
    folds = {m: [r for r in ff if r["method"] == m] for m in METHODS}
    yearly = load(OUT / "chapter_year.csv")
    cov = load(OUT / "chapters.csv")
    pred = load(OUT / "paper2027.csv")
    rel = load(OUT / "agreement.csv")
    ag = {r["group"]: r for r in rel if r["level"] == "topic"}
    barsum = lambda m, k: sum(int(z[k]) for z in folds[m])
    assert len(rows) == 846 and len(tasks) == 374 and len(ctx) == 126
    assert barsum("mix", "fine") == 276 and barsum("full", "fine") == 284
    b.add(
        "摘要与阅读路径",
        """<div class="kicker">实证研究　／　计算机学科专业基础综合</div><h1>408 考点能预测到什么程度？</h1>
        <div class="med">基于 18 套试卷的逐题标注、时间回测与 2027 年组卷</div>
        <div class="meta"><span>数据区间　2009—2026</span><span>目标　2027 级初试</span><span>研究日期　2026 年 12 月 15 日</span></div>"""
        + h("摘要")
        + paras(
            "本研究考察一个受约束的预测问题。若每年只能押一份与试卷等长的 47 题清单，凭往年考点能覆盖多少新卷题位？我们对一份历年汇编中的 846 道题做两轮标注，构建 24 章、90 个细主题的固定分类体系。预测必须同科、同题型、同主主题才可匹配，每一题至多匹配一次。",
            "以 2009—2014 年起步，逐年预测 2015—2026 年。原定混合模型平均每卷匹配 23.00 题，全史频率为 23.67 题，照用上一年为 18.42 题。加入近期权重和条件重现未胜过全史频率。全史法在 12 年中的 3 年没有匹配到任何一道综合题的细主题，其中包括 2026 年。",
        )
        + kpis(
            [
                ("50.4%", "全史基线　284 / 564<br>细主题相同"),
                ("30.3%", "全史基线　171 / 564<br>细主题和任务动作均相同"),
                ("26.2%", "全史基线　22 / 84<br>仅看综合题的细主题"),
            ]
        )
        + paras(
            "在探索性分析中，向同科同题型的平均出现率收缩，可将全史法的 Brier 误差从 0.1476 降至 0.1416。它改善了概率估计，未增加命中题位数。结合大纲与答题任务的互补性，我们据此编写一份完整模拟卷，并保留自动与人工清单供未来检验。"
        )
        + hint(
            "<b>使用建议　</b>先独立完成模拟卷，再看第 10～16 页的分科证据与选题依据。若只剩一次复习时间，先用第 17 页的任务表检查会不会做，再处理薄弱环节。"
        )
        + note(
            "关键词　计算机统考　／　主题编码　／　滚动预测　／　小样本　／　概率校准<br>本文是可复算的考前研究报告，未经同行评议。所有历史数字描述主题覆盖，无法据此推算考生分数。"
        ),
    )
    b.add(
        "01　数据来源",
        section(
            "01　资料与样本",
            "同一份汇编，18 个年度观察",
            "唯一题源为仓库内的 204 页汇编 [1]。数字均按这份材料核算。2027 年部分是考试大纲，历史题截至 2026 年。",
        )
        + paras(
            "以招生年计年。PDF 第 3～16 页为所附大纲，第 17～204 页为各年封面及题目。汇编 PDF 第 3 页列出满分 150 分、闭卷 180 分钟，四科分值为 45、45、35、25，单项选择 40 题共 80 分，综合应用共 70 分。本研究的 7 道综合题和每科题数沿用样本结构。"
        )
        + table(
            ["科目", "单选", "综合", "合计", "可辨任务", "细主题数"],
            [
                [
                    SUBJECTS[s],
                    sum(r["subject"] == s and r["form"] == "S" for r in rows),
                    sum(r["subject"] == s and r["form"] == "L" for r in rows),
                    sum(r["subject"] == s for r in rows),
                    sum(
                        1 for x in tasks if next(z["subject"] for z in rows if key(z) == key(x)) == s
                    ),
                    sum(k[0] == s for k in TOPIC),
                ]
                for s in SUBJECTS
            ]
            + [["全卷", "720", "126", "846", "374", "90"]],
        )
        + cap(
            "表 1　可辨任务按综合题的分问或独立要求拆分，归入其母题科目。374 项不能作为 374 个独立考试样本。"
        )
        + h("两条提取路径相互核对")
        + paras(
            "按各年封面分段，用 Poppler 的版面文本逐号识别 1～47。再从 PDF 字形坐标识别距左边界约 79.37 pt 的独立题号。两条路径检出的 846 个起始题号及页码全部吻合。续题标记、小数、IP 地址没有另计。题号定位通过仍不保证图表和公式完全无误。"
        )
        + h("三个会改变结论的边界")
        + table(
            ["位置", "本文处理"],
            [
                ["2009 年第 11 题", "已是计组题。该年数据结构与计组单选分别为 10、12 题。"],
                ["2014、2016、2019 年", "综合题的学科顺序有变化，按内容定科并保留原题号。"],
                ["2018 年第 42 题", "整题归最小生成树，末问 TTL 单独归网络主题，整题不重复。"],
            ],
            "textual",
        )
        + note(
            "页码统一从 PDF 封面算起。真题印刷页码为 PDF 页码减 16。汇编第 194 页明示 2026 年题目系公开回忆整理，未用外部版本替换。"
        ),
        "mild",
    )
    b.add(
        "02　标注与复核",
        section(
            "02　测量规则",
            "先确定问题，再确定主主题",
            "题目只取一个主要考点。背景、其他可能的解法和次要小问留在附加字段，不扩大主指标。",
        )
        + paras(
            "科内按“实际解题要求优先”标注。综合题优先考虑分值较高的要求，分数不可见时看主要作答量，难分时取首个实质要求。任务动作取判别、计算、推演、设计、解释之一。90 个主题中有 87 个至少一次成为整题主码。旧计组检错编码 C25 保留在历史码表中。"
        )
        + h("双轮标注的一致性")
        + table(
            ["范围", "题数", "主码分歧", "直接一致率", "Cohen κ"],
            [
                [t, ag[g]["n"], ag[g]["diff"], pct(float(ag[g]["agreement"])), dec(ag[g]["kappa"], 3)]
                for t, g in [
                    ("数据结构", "D"),
                    ("计算机组成原理", "C"),
                    ("操作系统", "O"),
                    ("计算机网络", "N"),
                    ("单选", "S"),
                    ("综合", "L"),
                    ("全部", "all"),
                ]
            ],
            "slim",
        )
        + cap(
            "表 2　裁决前测量。κ＝(观察一致率−机会一致率)/(1−机会一致率)，机会一致率取两轮边际频率的内积 [2]。"
        )
        + paras(
            "四个分科代理完成第一轮，另两个代理各自负责两科，独立核读题面并给主码。15 处分歧由第三步核对原题裁定。以科目及题型八层分别估计机会一致率后加权，校正 κ 为 0.981。两轮都是同源语言模型，共用科目划分和码表，存在共同误差。此结果只衡量主码的一致性，动作和分问未经同样的复标。"
        )
        + h("两个裁决例子")
        + paras(
            "2022 年第 42 题求大数组中最小的 10 个数。大根堆是一种解法，题面没有限定堆，主码取 D21。2015 年第 44 题前两问涉及编码，后两问要补八个控制信号并判断执行节拍，按作答重心取 C51。两轮原码、裁决与理由一并保留。"
        ),
        "mild",
    )
    b.add(
        "03　计分定义",
        section(
            "03　研究问题",
            "一份预测清单只能占用 47 个题位",
            "首要指标回答同科同题型的细主题能覆盖多少。它不要求题干、图形、参数、解法或题号完全相同。",
        )
        + paras(
            "将四科分别拆成单选和综合，得到八层。设第 g 层有 K 个名额，主题 t 的预测数量为 m，实际数量为 c。主指标先在每个主题上取较小值，再遍历所有层和主题。"
        )
        + formula(
            "H ＝ Σ<sub>g,t</sub> min(m<sub>gt</sub>, c<sub>gt</sub>)　　覆盖率 ＝ H / 47　　0 ≤ H ≤ 47"
        )
        + paras(
            "若预测两道 Cache 和一道 TLB，而真题为一道 Cache 和两道 TLB，则这三题中只计两次。等额分配下，H 也等于 47 减去所有计数绝对差之和的一半。合并同章主题只会放宽评价。"
        )
        + h("为什么按第 j 个名额的出现概率排序")
        + formula(
            "min(m, c) ＝ Σ<sub>j＝1…m</sub> I{c ≥ j}　　　E[min(m,c)] ＝ Σ<sub>j＝1…m</sub> P(c ≥ j)"
        )
        + paras(
            "同一主题的第一个名额取决于本年是否至少考一次，第二个名额则取决于是否至少考两次。后者不会大于前者。按边际量由高到低取 K 项，同值先取次数小者，再按编码升序，即得到估计期望下的最优分配。若入选某项低于未选项，交换即可提高目标。推导利用期望的线性，不要求主题独立。"
        )
        + h("同一预测的三次复查")
        + table(
            ["指标", "约束与用途"],
            [
                ["章级", "按前两位编码合并。展示只押大章会怎样改变数字。"],
                ["主题＋动作", "同一细主题还需匹配训练期最常见动作，同频按文字顺序。"],
                ["科内序位", "在固定主题清单上，按历史题位共现次数做最大权匹配，再逐位比较。"],
            ],
            "textual",
        )
        + note(
            "各项独立计分，不叠加。“科内序位”按同科同题型的顺序确定。2009 年计组第 12 个位置不用于对齐，数据结构缺位不补。均匀参照只用于比较整体期望。"
        ),
        "mild",
    )
    b.add(
        "04　预测方案",
        section(
            "04　识别策略",
            "只向前看一年的扩展窗口",
            "从 6 年历史开始，预测下一年，再把实际卷加入训练。2015—2026 年合计 12 次历史检验。2027 年只生成清单。",
        )
        + timelines()
        + cap("图 1　横向为招生年后两位，选取部分窗口示意。末行是未来预测，没有参与历史评分。")
        + h("固定的八个比较对象")
        + table(
            ["方法", "边际量或配额的确定方法"],
            [
                ["全史频率", "历史每年等权。每一列统计该主题至少出现 j 次的年份比例。"],
                ["近五年", "只用最近五卷的经验比例。"],
                ["四年半衰", "距训练末年 a 年的权重为 2 的 −a/4 次方，归一化后求平均。"],
                [
                    "条件重现",
                    "只看前一年有无该主题与训练末年状态相同的转移。若有 u 个合格转移，其中 v 次达到阈值，用 (v＋6f)/(u＋6)，f 为全史频率。",
                ],
                ["等权混合", "主方法。取全史、衰减、条件重现三种边际量的算术平均。"],
                ["隔年回避", "若上年出现过，排序量取全史频率的一半。仅用于排序。"],
                ["照用上年", "直接沿用上一年同科同题型的主题数量。"],
                [
                    "均匀抽题",
                    "在层内 T 类主题中等概率有放回抽 K 次。按二项分布求匹配数的精确期望，不抽取一张碰巧有利的卷子。",
                ],
            ],
            "textual slim",
        )
        + note(
            "时间回测遵循滚动原点思路 [3]。方法在汇总两轮标注前写入研究方案。研究者已看过原题，码表也利用了所附 2027 年大纲和全期题目。这是固定事后码表下的回顾性检验，未作外部预注册。"
        ),
        "mild tight",
    )
    order = ["full", "recent", "decay", "conditional", "mix", "avoid", "last", "uniform"]
    data = [
        [
            (METHODS[m] if m != "recent" else "最近五卷法"),
            dec(sm[m]["fine"]),
            pct(float(sm[m]["fine"]) / 47),
            dec(sm[m]["S"]),
            dec(sm[m]["L"]),
            dec(sm[m]["last5"]),
            dec(sm[m]["brier"], 4) if sm[m]["brier"] else "—",
        ]
        for m in order
    ]
    b.add(
        "05　回测结果",
        section(
            "05　主要结果",
            "加入近期信息没有胜过全史频率",
            "在 564 个历史验证题位中，等权混合覆盖 276 个，全史频率覆盖 284 个。平均差为每卷 −0.67 题，即 −1.42 个百分点。",
        )
        + highlight(
            table(
                ["策略", "每卷 / 47", "比例", "单选 / 40", "综合 / 7", "2022—26 均值", "Brier ↓"],
                data,
            ),
            "等权混合",
        )
        + cap(
            "表 3　均值按每卷题数计。均匀行是数学期望。隔年回避只用于排序。Brier 越低越好，见第 8 页。"
        )
        + trend(folds)
        + cap("图 2　每年同科、同题型、同细主题的匹配题数。纵轴从 10 题开始，满额为 47 题。")
        + paras(
            "混合相对全史为 2 胜、3 平、7 负。照用上年在 2026 年只得到 12 题。机械回避上年主题对综合题得到 2.08/7 的历史均值，却在单选上低于全史法。事后选取各列最大值拼接会形成新的策略，不能援引本表当作该策略的验证成绩。"
        ),
        "mild tight",
    )
    mat = []
    for i, y in enumerate(range(2015, 2027)):
        u = folds["mix"][i]
        v = folds["full"][i]
        mat.append(
            [
                str(y),
                v["fine"],
                u["fine"],
                str(int(u["fine"]) - int(v["fine"])).replace("-", "−"),
                u["S"],
                u["L"],
                u["chapter"],
                u["action"],
                u["slot"],
            ]
        )
    b.add(
        "06　误差与反例",
        section(
            "06　逐年审计",
            "2021、2026 年，混合模型的综合题细主题均未命中",
            "七道大题的风险容易被四十道单选掩盖。下表最后五列都沿用同一份混合清单。",
        )
        + table(
            ["年份", "全史", "混合", "差值", "单选", "综合", "章相同", "动作也同", "序位也同"],
            mat,
            "slim",
        )
        + cap("表 4　每格单位为题。差值为混合减全史。后三列是三种独立口径，不能再加到主成绩上。")
        + h("把 2026 年的失误逐科展开")
        + table(
            ["科目", "混合清单", "实际考查的主主题"],
            [
                ["数据结构", "顺序表算法、图的存储", "二叉搜索树、出栈序列"],
                ["计组", "机器级代码、Cache", "指令格式、CPU 数据通路"],
                ["操作系统", "信号量、分页地址转换", "调度、目录与链接"],
                ["网络", "编址与转发", "TCP 连接与序号"],
            ],
            "textual slim",
        )
        + paras(
            "例如实际第 43 题与模型所选主题同属指令系统，但以指令格式为重心，按细主题判为未中。全史频率在 2016、2021、2026 年也出现综合题全失。在这份样本中，押中几个大章与预知具体考法之间仍有很大距离。"
        )
        + h("差额来自哪些题位？")
        + paras(
            "按“年份、科目、题型、主码、重复序号”求交集，两种方法共有 524 个名额，匹配 266 个。各自独有的 40 个名额中，全史法中 18 个，混合法中 10 个。两种方法共同选出的综合题名额也只匹配 18/70，不能把二者一致当成两份独立证据。"
        ),
        "dense tight",
    )
    bins = [x for x in load(OUT / "calibration.csv") if x["method"] == "mix"]
    b.add(
        "07　估计与校准",
        section(
            "07　概率质量",
            "高频主题的原始估计偏乐观",
            "按每个主题在该科、该题型中是否至少出现一次来衡量概率误差。18 年历史并不足以把高频转化为必考。",
        )
        + paras(
            "每个年度对 90 个主题分别记录单选与综合两个事件，共 180 个二元判断。12 年共有 2 160 个事件，以 y 表示是否出现，以 p 表示出现的边际估计。采用二元 Brier 分数 [4,5]。"
        )
        + formula("BS ＝ Σ(p − y)² / 2 160　　　全史 0.1476　　　混合 0.1488")
        + calib(bins)
        + cap(
            "图 3　混合模型预测值分箱。虚线为完全校准线。0.8～1.0 档共 86 个判断，实际出现 60 次，低于平均预测值 87.3%。"
        )
        + h("降低极端判断的代价")
        + paras(
            "事后增加一项探索性对照。对同一年、同层、同次数阈值的所有主题求全史概率均值 r，再用四个等效年份把每个频率 f 向 r 收缩。历史长度为 n 时，估计为 (nf＋4r)/(n＋4)。这给从未出现的主题保留了非零可能，也会压低频率过高的主题。",
            "收缩后 Brier 降至 0.1416，12 年中有 11 年低于全史值，平均改善约 4.1%。逐年选择的细主题配额没有变化。由于同年事件相互关联，不能把 2 160 个判断当作独立样本。",
        )
        + h("具体题目怎么使用这些数")
        + paras(
            "最高档 86 个判断全部来自单选。2027 年进入此档的是浮点、总线、运行模式与系统调用、调度、信道与传输五个宽主题。以浮点为例，2023·14 还原非规格化数，2025·13 解码正数，2026·14 处理就近取偶。本卷第 14 题考逐步舍入。四种问法不能共享一个具体题目的命中率。"
        )
        + note(
            "模型估的是逐项边际量。条件重现和混合未强制所有主题的估计次数之和等于试卷配额，因此不能把一列数解释成完整的联合分布。"
        ),
        "mild tight",
    )
    sen = load(OUT / "sensitivity.csv")
    tabs = []
    for name, k in [
        ("原设置", "base"),
        ("全部用第一轮", "first"),
        ("全部用第二轮", "second"),
        ("训练从 2010 开始", "no2009"),
        ("半衰期 2 年", "h2"),
        ("半衰期 8 年", "h8"),
        ("条件收缩 3 年", "k3"),
        ("条件收缩 12 年", "k12"),
    ]:
        z = next(x for x in sen if x["variant"] == k and x["method"] == "mix")
        tabs.append(
            [name, dec(z["annual"]), pct(float(z["rate"])), dec(z["brier"], 4), z["same_seats"]]
        )
    b.add(
        "08　稳健性",
        section("08　稳健性与模型边界", "换标注、删首年或改窗口，结论有多敏感？")
        + table(["混合模型变动", "题数 / 卷", "覆盖率", "Brier", "2027 同名额 / 47"], tabs, "slim")
        + cap(
            "表 5　最后一列按同科同题型的主题多重集与原设置比对。删去 2009 年可一并排查缺设问及当年名额不等的影响。"
        )
        + h("用年度而非单题计算波动")
        + paras(
            "将混合减全史的 12 个年度差排成环。从随机起点抽取连续 2 年的块，有放回抽 6 块，求均差。重复 20 000 次，随机种子 4082027，取第 2.5 和 97.5 百分位数作为描述性区间 [6]。均差 −0.67 题，区间 [−1.33, 0.00]。只去掉一个年度差再求均值，训练集不变，范围为 −0.82 至 −0.45。训练窗重叠且年份很少，区间没有严格的覆盖保证。"
        )
        + h("形式相同，结果也可能不同")
        + paras(
            "全史法有 52/96 个层年在名额截止处出现同次数、同频率的并列。将编码排序改为降序，累计命中由 284 变为 288，混合由 276 变为 275。对科内序位，历史共现最优匹配有时不唯一。若只为诊断而用真实答案求极端界，混合可在 91～120 之间，固定求解器给出 108。"
        )
        + h("另一个探索模型")
        + paras(
            "把所有科目的历史阈值事件放在一起，使用带 L2 惩罚的逻辑回归，输入旧频率、间隔、近年偏离、同章和另一题型的既往覆盖等变量。每折重训，平均 23.25 题，Brier 为 0.1431。只保留前三个阈值时为 23.08 题和 0.1427。均未替代主方案，算法细节见第 18 页。"
        ),
        "dense tight",
    )

    def hm(s, form):
        codes = [k for k in CHAPTER if k.startswith(s)]
        grid = {(z["code"], int(z["year"])): int(z[form]) for z in yearly}
        return heat(grid, codes, [k + " " + CHAPTER[k] for k in codes])

    def spec_table(s):
        stem = [z for z in pred if z["group"] == s + "S"]
        data = []
        for z in stem:
            data.append([z["q"], z["topic"], z["focus"], z["years"] + "/18", z["recent"] + "/5"])
        return table(["题号", "主码", "本卷单选的实际任务", "全期", "近五年"], data, "slim").replace(
            'class="tbl slim"', 'class="tbl slim spec"'
        )

    def lt(s):
        main = [z for z in pred if z["group"] == s + "L"]
        return table(
            ["题号", "主码", "本卷综合任务", "全期", "近五年"],
            [[z["q"], z["topic"], z["focus"], z["years"] + "/18", z["recent"] + "/5"] for z in main],
            "slim spec",
        )

    def heat_fine(codes, labels, f):
        grid = {
            (t, y): sum(int(r["year"]) == y and r["main"] == t and r["form"] == f for r in rows)
            for t in codes
            for y in YEARS
        }
        return heat(grid, codes, labels)

    b.add(
        "09　数据结构",
        section(
            "09　分科证据　／　数据结构",
            "树、图、查找、排序每年都有单选",
            "四个大章在 18 套单选里全部出现。细分到操作以后，红黑树的极值和 B 树分裂仍是两种不同任务，不能互相抵扣。",
        )
        + hm("D", "mc")
        + cap("图 4　数据结构单选按章计数。横向为 2009～2026 年，数字是当年题数，空格为 0，下同。")
        + h("每年都要求写程序，题号和数据结构会变")
        + paras(
            "18 道明确要求编程的题中，2009—2012 年在第 42 题，2016 年在第 43 题，其余在第 41 题。按题目主码，顺序表与数组算法 6 次、链表 4 次、图 3 次、树及搜索树 4 次、划分 1 次。最近六年有 3 道图题、2 道搜索树题和 1 道数组题。D21 在全部综合题中出现 7 次，多出的 2022 年第 42 题明确无须编程。"
        )
        + h("能否把近六年称为线性表的转折点？")
        + paras(
            "线性表编程题在前 12 年占 9/12，后 6 年占 1/6。先固定 10 个出现年份的总数，假设年份可交换，穷举 C(18,10)＝43 758 种排列。对每种排列，扫描两侧都至少 6 年的全部切点，计算两段比例绝对差的最大值。共有 3 672 种达到或超过实测的 7/12。"
        )
        + table(
            ["切点限制", "实测最大差", "至少同样极端的排列", "比例"],
            [
                ["两段均至少 6 年", "7/12", "3 672", "8.39%"],
                ["两段均至少 4 年", "8/13", "4 822", "11.02%"],
                ["两种限制联合扫描", "取较小尾概率", "4 619", "10.56%"],
            ],
            "slim",
        )
        + note(
            "联合扫描对每种排列也取两项中较小的尾概率。该检验只处理切点和两种窗口的选择，没有校正事后选择线性表这个主题。证据不足以推出链表“该轮到了”。本卷用数组双指针和图存储，另以链表重排检验迁移。"
        ),
        "mild tight",
    )
    b.add(
        "10　计算机组成原理",
        section(
            "10　分科证据　／　计算机组成原理",
            "两道计组综合题何时共用材料？",
            "在 18 年中，8 年的两道计组综合题显式共用机器、程序或数据通路。2023—2026 年连续 4 年出现这种联系。",
        )
        + heat_fine(
            ["C33", "C34", "C41", "C42", "C43", "C51", "C64"],
            [
                "C33　Cache",
                "C34　页表与快表",
                "C41　格式与指令集",
                "C42　寻址与字节序",
                "C43　机器级代码",
                "C51　数据通路",
                "C64　DMA 与方式比较",
            ],
            "L",
        )
        + cap("图 5　部分计组综合题主码。2015 年两题同归 C51。图中未列出的主题仍计入数据和模型。")
        + table(
            ["年份", "引用关系", "共用材料"],
            [
                ["2014、2019", "44→45、45→46", "循环指令、递归代码与指令地址"],
                ["2015、2017", "43→44", "单总线控制、函数与反汇编"],
                ["2023、2024", "43→44", "二维数组、机器指令与存储布局"],
                ["2025、2026", "43→44", "程序与机器、指令格式与数据通路"],
            ],
            "textual slim",
        )
        + cap(
            "表 6　箭头从题干来源指向引用题。2021 年两题虽都用字母 M，题设的地址位宽不同，没有计作复用。"
        )
        + h("单题主码与分问强调的内容不同")
        + paras(
            "计组的 36 道综合题中，以 Cache 或虚拟地址转换为主码的有 10 题。若看 134 个分问，两类共 37 项。其中以 C33 为主的综合题覆盖 7 年，但有 C33 分问的卷子覆盖 10 年。主卷沿用程序，先考通路编码，再用相同访存顺序改变数组布局。后一问只需要共用题设。"
        )
        + h("单选里的定位证据")
        + paras(
            "浮点主码共 15 题，都在第 13 或 14 题。总线 18 题分布在 15 年，均在第 19～21 题。第 21～22 题共 36 个位置，其中 24 个主码属于异常中断、中断 I/O 或 DMA 方式比较。三个主题合计每年都有，但具体一个题号没有固定答案。"
        ),
        "mild tight",
    )
    pairinfo = load(OUT / "long_pairs.csv")
    b.add(
        "11　操作系统",
        section(
            "11　分科证据　／　操作系统",
            "同年两道操作系统综合题均分属不同章",
            "18 年里，操作系统每年两道综合题的主章都不同。最常见的两组是进程与内存 6 年、进程与文件 5 年。",
        )
        + hm("O", "long")
        + cap(
            "图 6　操作系统两道综合题的主章。按主码计，进程 15 题，内存 9 题，文件 7 题，I/O 4 题，概述 1 题。"
        )
        + h("同年异章是否只是边际题数造成的？")
        + paras(
            "把一科 36 道大题的主章总数固定，将 36 个有区别的题随机两两配对。计算得到至少与观察值同样多的异章对的概率。设各章剩余题数构成向量 n，总数为 N，eᵢ 为第 i 个单位向量。先从任一非空章 i 固定一题，从其余 N−1 题等可能抽取配偶。异章配对不消耗同章容许数 b，同章配对则消耗 1。"
        )
        + formula("P(n,b) ＝ Σⱼ [(nⱼ − I{j＝i}) / (N−1)] P(n−eᵢ−eⱼ, b−I{j＝i})")
        + table(
            ["科目", "观察异章对", "同章容许数 b", "随机配对尾概率"],
            [
                [
                    SUBJECTS[r["subject"]],
                    r["distinct"] + "/18",
                    18 - int(r["distinct"]),
                    dec(r["observed_tail"], 5),
                ]
                for r in pairinfo
            ],
            "slim",
        )
        + cap(
            "表 7　只对还有可选题的章求和，b＜0 返回 0，配完且 b≥0 返回 1。数据结构的程序题分工、时间演变及多重探索均未被随机配对模型控制。"
        )
        + h("如何把观察转成可练的任务")
        + paras(
            "信号量与经典同步题作主码出现 11 年，计入另两年的互斥机制则为 13 年。分页与地址转换主码出现 6 年，和缺页置换合计 9 年。用“每个读者有自己的进度”训练同步，用“物理页已驻留但本进程尚未映射”训练缺页判断。其他章节仍用独立变式检验。"
        ),
        "mild tight",
    )
    b.add(
        "12　计算机网络",
        section(
            "12　分科证据　／　计算机网络",
            "单选与综合题常常互补",
            "在有可辨网络综合设问的 17 年中，传输层有 13 年只出现在单选主章，另 4 年只出现在综合分问，两边同时出现的年份为 0。",
        )
        + table(
            ["网络章节", "两者都考", "只见单选", "只见分问", "均未见"],
            [
                [r["chapter"], r["both"], r["mc_only"], r["tasks_only"], r["none"]]
                for r in cov
                if r["code"][0] == "N"
            ],
        )
        + cap(
            "表 8　2010—2026 年。单选按整题主章，综合按本学科综合题的分问。2009 年第 47 题缺设问，2018 年第 42 题的跨科 TTL 分问属于数据结构母题，均未纳入本表。"
        )
        + h("把互补关系限制在组卷阶段")
        + paras(
            "传输层未作单选主章的年份是 2012、2016、2023、2026，四卷都在综合题里问了 TCP。应用层空缺的 2011、2021、2023 年分别通过 Web、DNS 和 FTP 分问衔接。考试前并不知道当年单选，若把它们用作当年综合题预测输入，就会泄漏答案。本文只用这一现象控制模拟卷的学科覆盖。"
        )
        + h("为何第 47 题选编址与转发，仍要防 TCP")
        + paras(
            "N42 是一个较宽的主题，含子网、聚合与转发。它在单选出现 17 次，实际只分布于 12 年。作为综合主码出现 5 年，其中 1 年的设问残缺，最近 5 年为 0。2024 年第 47 题的下一跳推演归 N41，2025 年第 47 题的地址规划则在分问层记为 N42。"
        )
        + hint(
            "<b>网络综合题的风险　</b>12 次混合回测中，网络综合主题只中 2 次。自动清单依然把 N42 排在本层第一，原始边际估计只有 0.207。保留一个可被证伪的主选，同时把 TCP 窗口和失序确认安排到单选及独立练习。"
        ),
        "mild",
    )

    def tabSS(ss):
        return table(
            ["题号", "细主题", "本卷任务", "18 年", "近 5 年", "混合量"],
            [
                [r["q"], r["topic"], r["focus"], r["years"], r["recent"], dec(r["mix"], 3)]
                for r in pred
                if r["group"] in ss
            ],
            "slim spec",
        )

    b.add(
        "13　预测清单一",
        section(
            "13　预报　／　单选 01—22",
            "数据结构与计算机组成原理",
            "全期和近五年列按“至少出现 1 次”的年份计，混合量为相应主题出现在本学科单选中的边际估计。表中短语概括本卷实际任务。",
        )
        + tabSS(["DS", "CS"])
        + cap(
            "表 9　题号按本卷排序。主码首字母代表学科，第二位代表章。边际量不代表某道具体题的命中概率。"
        )
        + paras(
            "数据结构保留图的基本应用，以外部排序替代混合模型选出的图存储单选，图存储在第 42 题中完整展开。计组的 11 个单选主码与全史和混合两表相同。"
        ),
        "dense tight",
    )
    b.add(
        "14　预测清单二",
        section(
            "14　预报　／　单选 23—40",
            "操作系统与计算机网络",
            "把锁的正确性、TCP 在途数据和累计确认等任务独立列出，便于按解题步骤核对。同主题下的具体数值与设问均为原创。",
        )
        + tabSS(["OS", "NS"])
        + cap(
            "表 10　计数和边际量口径同表 9。如 O22 的 16 是出现年份，包含就绪队列、调度目标等多种问法。"
        )
        + h("两处人工取舍")
        + paras(
            "混合模型原本给 O12 两个单选名额，第二次出现的边际值约 0.380。主卷保留一个，另一个改为 O23 自旋锁，用来区分忙等与有界等待。网络将一个 N42 单选换成 N63，给持续连接的请求时延留下位置，地址规划交给综合题。"
        )
        + note(
            "连同第 14 页增加的外排，共三处改动，未经独立历史验证。全史及混合两法各与成卷重合 44 个名额，重合率不能解释为命中率。"
        ),
        "dense tight",
    )
    longstats = []
    for r in pred[-7:]:
        longstats.append(
            [
                r["q"],
                r["topic"],
                r["focus"],
                r["years"],
                r["recent"],
                dec(r["mix"], 3),
                dec(r["shrink4"], 3),
            ]
        )
    b.add(
        "15　综合题清单",
        section(
            "15　预报　／　综合题 41—47",
            "七道大题只登记七个主主题",
            "全史与混合在 2027 年给出了相同的七个综合题主题名额。不同任务的先后顺序、题面、图表和评分点由组卷时确定。",
        )
        + table(
            ["题号", "主码", "本卷任务", "18 年", "近 5 年", "混合", "收缩"], longstats, "slim spec"
        )
        + cap(
            "表 11　两列分数均针对同科综合中至少出现一次该主码。收缩法见第 8 页。出现率会因标签宽窄变化，尤其是把同一背景切分为多个主题时。"
        )
        + h("为什么程序与存储值得联练")
        + paras(
            "126 道综合题中有 12 道明确复用其他题的材料，共 13 条引用，分布于 10 年。按主要材料由人工区分文本、表格、图示、代码及图表与代码。把含代码的两类相加，按 6 年等长分段得到下图。"
        )
        + bars(
            ["2009—2014", "2015—2020", "2021—2026"],
            [
                sum(a <= int(r["year"]) <= a + 5 and "代码" in r["representation"] for r in ctx)
                for a in (2009, 2015, 2021)
            ],
            42,
            [ink, ink, teal],
            " / 42",
            0,
        )
        + cap(
            "图 7　代码材料包括类型、函数原型、汇编及伪代码。材料出现次数和要求考生完整写程序的次数是两种口径。"
        )
        + h("为什么附带考点不能另计命中")
        + paras(
            "以第 44 题为例，主码 C33 只计一次。题内还要用页内偏移确定组号，追踪 TLB，再分开计缺失与写回。未来若只考快表而不以 Cache 为重心，本题的 C33 不得抵扣它。第 47 题里附带的 ARP 和分片也不追加命中。"
        )
        + h("删去任一历史年份再排一次")
        + paras(
            "逐次删去一卷，用其余 17 卷重排全史频率。若遇同次数同频率，按最不利名次检查能否入选。在全部 18 次中仍有保证的主卷名额为 37/47。D51、C51 大题各有 14 次保证入选，O32 有 13 次。N42 大题虽 18 次均排入，近五年却从未作为整题主码，说明入选稳定与真正命中是两件事。"
        ),
        "mild tight",
    )
    b.add(
        "16　考前使用",
        section(
            "16　应用　／　考前练习路线",
            "用可观察的操作检查掌握程度",
            "完成主卷后，先复做原题检验错因，再选同科备用题补漏。下表所列的历史题只提供训练线索。",
        )
        + table(
            ["主题", "闭卷应能独立完成", "相关原卷", "换题后再练"],
            [
                ["数组", "证明两个边界只前进，处理重复和溢出", "2011·42、2020·41", "练习 1，链表"],
                ["图", "从存储还原所有弧，区分发现与累计", "2011·41、2023·41", "练习 2，B 树"],
                ["指令", "把机器字段和通路控制逐一对应", "2021·43、2026·44", "练习 3，流水线"],
                ["存储", "列组号序列，分别统计调块与写回", "2023·43、2025·43", "练习 4，DMA"],
                ["同步", "把每次 P 对应到一个资源或事件", "2022·46、2025·45", "练习 5，安全性"],
                ["内存", "从页表项地址算到数据物理地址", "2013·46、2024·45", "练习 6，文件"],
                ["网络", "跟踪每跳下一跳、载荷边界和偏移", "2014·43、2018·47", "练习 7，TCP"],
            ],
            "textual",
        )
        + cap(
            "表 12　“2013·41”表示 2013 年第 41 题。最后一列提供同科的备用训练方向，七题合计 70 分，独立评分。"
        )
        + note(
            "2020·41 按本版两项距离练习指针移动，勿套用其他版本的公式。2014·43 需同时阅读其第 42 题的网络拓扑。"
        )
        + h("建议的 180 分钟分配")
        + paras(
            "单选先用 65 分钟。遇到长计算，写下已经确定的中间量，再转下一题。综合题从 41 到 47 依次预留 18、14、15、18、12、10、13 分钟，共 100 分钟。最后 15 分钟留给涂卡和复查。用时依据本卷的作答量估计，没有考生实测。"
        )
        + h("复查时优先看三种错误")
        + paras(
            "<b>边界。</b>数组上界是否包含等号，循环窗口是否回绕，分片偏移的单位是字节还是 8 B。",
            "<b>状态。</b>每轮开始时谁占用缓冲区，谁持有锁，哪一块仍是脏块，哪些 TCP 字节已经累计确认。",
            "<b>计量。</b>区分周期和秒、字节和比特、逻辑页和物理页、指令地址和相对位移。先标单位，再做最后一次乘除。",
        ),
        "mild tight",
    )
    b.add(
        "17　统计复现",
        section("17　附录　／　估计与复算", "补充模型与独立核验细节")
        + h("补充模型的训练样本")
        + paras(
            "对每个目标年，以 2012 年到上一年为可用的既往预测起点。对每一起点只用它之前的数据生成特征，然后用该年结果生成二元标签。每个学科、题型、主题、重复阈值 j 构成一行。全部阈值下每年 1 075 行，限制 j≤3 时为 431 行。样本行共享试卷，不能视作独立年度。"
        )
        + h("变量及估计")
        + paras(
            "设 p 为达到阈值的历史比例，x 为达到次数。特征包括 p、p²、log[(x＋0.5)/(n−x＋0.5)]、同层平均率、同章至少出现一次的比例、末两年各自的指示量、近三年率减 p、连续未达到的年数（上限 6）、历史年数 n、另一题型中同主题至少出现一次的历史比例及上年指示量、单选指示量、阈值 j。",
            "训练折内按列减均值、除总体标准差，常量列除以 1。拟合共享系数的二元逻辑回归，最小化负对数似然之和加斜率平方和，截距免罚。按 j 递增取累计最小值以保持边际量不增。只用 j＝1 计算 Brier。",
        )
        + table(
            ["探索性比较", "每卷细主题匹配", "Brier"],
            [
                [labname, dec(z["hits"]) if z["hits"] else "不分配", dec(z["brier"], 5)]
                for z, labname in zip(
                    load(OUT / "extra_summary.csv"),
                    [
                        "恒报不出现",
                        "全史频率",
                        "向同层均值收缩",
                        "逻辑回归，全部阈值",
                        "逻辑回归，仅前三阈值",
                    ],
                )
            ],
            "slim",
        )
        + h("完整性与二次检验")
        + paras(
            "另一套标准库程序将第 j 次出现展开成独立编号，用集合交集抵扣，再用整数和有理数计算均匀参照。两套实现对 12 年×8 方法的主指标均一致，最大差低于 10⁻⁹ 题。将各验证年与未来标签替换后，该折预测不变。该检查只排除程序直接读入未来标签，不能消除研究者对试卷的既有认识。"
        )
        + h("并列与精度处理")
        + paras(
            "排序前将边际量保留 12 位小数。全史法与混合法的序位分配使用同一线性指派求解器。分配时只读训练折的历史次数，求解器返回的某个最优解用于正式序位分数。另在同等最优解内取真实匹配的最小值和最大值，只作敏感性检查。均匀参照不做历史重排，其序位列不用于比较。"
        ),
        "mild tight",
    )
    b.add(
        "18　约束与结论",
        section(
            "18　讨论　／　解释范围",
            "如何检验“准确率提高 100 倍”",
            "倍数必须对应同一个目标、分母和对照。若用全史细主题覆盖率 284/564 作基线，满覆盖也只能达到它的 564/284≈1.99 倍。",
        )
        + paras(
            "即使把基线放宽到层内均匀抽题，它在这 12 年的期望覆盖也是 14.01/47，满覆盖约为它的 3.36 倍。对尚未定义的“押中原题”无法给出同样推断。没有预先收集其他机构在相同日期发布的固定清单，也就没有全网排名证据。"
        )
        + h("限制与反例")
        + paras(
            "一份汇编不是 18 份独立核验的官方题本。2009 年第 47 题残缺，2011 年混排答案，2012 年 7 道和 2014 年 3 道综合题缺题首分值，2021 年综合题标分合计 68。其余疑点保留在勘误表。只用整题数，原标分不作补齐。",
            "90 个主题由研究者划分，编码会影响何谓命中。大纲、题目表述和各题的信息量会变。滚动训练窗重叠，最近五年是十二年回测的子集。探索性配对、分段和补充模型不是对独立新卷的确认。",
        )
        + h("尚未测量的三个量")
        + paras(
            "单次模考不能估计试题区分度、难度参数或复习的提分效果。若要研究这些问题，还需考生作答样本、统一评分及适当对照。本文的推荐顺序依赖题目内容和历史题位，不是基于考生表现的因果推断。"
        )
        + h("2027 年怎样判分")
        + paras(
            "在接触预测清单以前，由复核者按码表填写新卷 47 个题号、学科、主码及动作。先保留独立版本，再处理分歧。程序分别计算全史、混合和实际模拟卷的细主题、章、任务和科内序位指标，输出全卷、题型和八层结果。结构变化时需先报告不可直接比较的原因。"
        )
        + hint(
            "<b>结论　</b>历史信息能帮助决定复习范围。具体题型的不确定性很大，尤其是七道综合题。主卷只给一组可检查的选择，未命中的方向不能在考后用变式题或次主题补算。"
        )
        + note("本地清单摘要用于检查版本是否一致，不能证明外部存证时间。当前没有 2027 年观测值。"),
        "mild tight",
    )
    b.add(
        "19　来源与数据",
        section("19　附录　／　来源和材料", "复现路径与参考文献")
        + h("文件索引")
        + table(
            ["路径（相对 research/）", "内容"],
            [
                ["data/items.csv", "846 道题的两轮标签、主码、动作、分数来源与 PDF 定位。"],
                [
                    "data/tasks.csv<br>data/contexts.tsv",
                    "374 个分问或任务、126 道大题的材料与引用关系。",
                ],
                ["data/topics.tsv<br>data/issues.tsv", "90 个细主题的码表与原材料勘误。"],
                [
                    "results/folds.csv<br>results/picks.csv",
                    "逐年得分与各方法预测名额。均匀参照用精确期望。",
                ],
                ["results/forecast.csv", "180 个主题与题型组合的历史序列及未来边际估计。"],
                ["results/registered.csv", "全史、混合、成卷三个版本各 47 个题位。"],
                ["protocol.md、src/、tests/", "方案、实现、独立核验与回归测试。"],
            ],
            "textual slim",
        )
        + paras(
            "在项目根目录执行下列命令。提取坐标时需要原始 PDF，单独重算统计时只需标注表。依赖与完整命令见项目说明。"
        )
        + pre("python3 research/run.py --verify\npython3 research/src/score2027.py actual2027.csv")
        + note(
            "第二条命令仅用于考后。将 results/actual_template.csv 另存为 actual2027.csv，先独立填入学科、主码和动作。"
        )
        + h("参考资料")
        + """<div class="refs">
<p>[1]　《计算机 408 历年真题汇编 · 真题试卷》，仓库版本 3542f75。所附大纲见 PDF 第 3～16 页。2009—2026 年真题见第 17～204 页。各题页码可在数据表或离线索引中查询。</p>
<p>[2]　Cohen J. A coefficient of agreement for nominal scales. Educational and Psychological Measurement, 1960, 20(1), 37–46. <a href="https://doi.org/10.1177/001316446002000104">DOI 10.1177/001316446002000104</a>.</p>
<p>[3]　Tashman L J. Out-of-sample tests of forecasting accuracy: an analysis and review. International Journal of Forecasting, 2000, 16(4), 437–450. <a href="https://doi.org/10.1016/S0169-2070(00)00065-0">DOI 10.1016/S0169-2070(00)00065-0</a>.</p>
<p>[4]　Brier G W. Verification of forecasts expressed in terms of probability. Monthly Weather Review, 1950, 78(1), 1–3.</p>
<p>[5]　Gneiting T, Raftery A E. Strictly proper scoring rules, prediction, and estimation. Journal of the American Statistical Association, 2007, 102(477), 359–378. <a href="https://doi.org/10.1198/016214506000001437">DOI 10.1198/016214506000001437</a>.</p>
<p>[6]　Politis D N, Romano J P. A circular block-resampling procedure for stationary data. In LePage R, Billard L (eds.), Exploring the Limits of Bootstrap. Wiley, 1992, 263–270.</p></div>""",
        "dense tight",
    )
    return b


if __name__ == "__main__":
    build([study()])
