"""HTML print originals and PDF export. Run from any working directory."""

import json
import os
import shutil
import sys
from pathlib import Path

import fitz
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "research" / "src"))
from pathlib import Path

from common import DATA, OUT, SUBJECTS, TOPIC, load
from content import LONG, MC, ctrlhead, ctrlrows, paras, table

EXPORT = ROOT / "output"
PRINT = EXPORT / "pdf"
WEB = EXPORT / "html"
TMP = ROOT / "tmp" / "pdfs"
for p in (EXPORT, PRINT, WEB, TMP):
    p.mkdir(parents=True, exist_ok=True)
SOURCE_ITEMS = load(DATA / "items.csv")
STATS = {(r["group"], r["code"]): r for r in load(OUT / "forecast.csv")}


def header(title, deck=""):
    return (
        '<div class="sectionHead"><h2>'
        + title
        + "</h2>"
        + ('<div class="subdeck">' + deck + "</div>" if deck else "")
        + "</div>"
    )


def hint(t):
    return '<div class="hint">' + t + "</div>"


def cover(eyebrow, title, deck):
    return f'<div class="coverhead"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><div class="deck">{deck}</div></div>'


def mc_html(r):
    opts = "".join(
        f'<div class="opt"><b>{letter}.</b><span>{v}</span></div>'
        for letter, v in zip("ABCD", r["opts"])
    )
    return f'<div class="q q{r["n"]}"><span class="no">{r["n"]}.</span><div class="stem">{r["stem"]}</div><div class="options" style="grid-template-columns:repeat({r["cols"]},1fr)">{opts}</div></div>'


def big_html(r):
    sub = ""
    for i, (points, t) in enumerate(r["parts"], 1):
        first, _, rest = t.partition("<table")
        sub += (
            f'<div class="sub"><span class="idx">（{i}）</span><div class="sp">{first}<span class="pt">（{points} 分）</span>'
            + ("<table" + rest if rest else "")
            + "</div></div>"
        )
    return f'<div class="q longq q{r["n"]}"><div class="qtitle">{r["n"]}.<span class="value">（本题 {r["pts"]} 分）</span></div>{r["stem"]}{sub}</div>'


def lines(n, caption="草稿区"):
    return f'<div class="work">{caption}<div class="lines">' + ("<i></i>" * n) + "</div></div>"


class Book:
    def __init__(self, kind, id, title, footer, css=""):
        self.kind = kind
        self.id = id
        self.title = title
        self.pages = []
        self.footer = footer
        self.css = css

    def add(self, tag, content, cls="", footer=None):
        self.pages.append((tag, content, cls, footer or self.footer))

    def html(self):
        pages = ""
        for i, (tag, c, cls, ft) in enumerate(self.pages, 1):
            pages += f'''<section class="sheet {self.kind}" data-page="{i}" data-tag="{tag}">
<div class="run"><div class="mark"><b>408</b> 2027</div><span>／</span><span>{self.title}</span><span class="right">{tag}</span></div>
<main class="body {cls}"><div class="contents">{c}</div></main>
<div class="foot"><span>{ft}</span><span class="right pg">{i:02d} <span class="total">/ {len(self.pages):02d}</span></span></div></section>'''
        style = (
            (HERE / "style.css").read_text()
            + "\n.body>.contents{display:flow-root}.body.distribute>.contents{height:100%}\n"
            + self.css
        )
        return (
            '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>2027 考研 408 · '
            + self.title
            + "</title><style>"
            + style
            + "</style></head><body>"
            + pages
            + "</body></html>"
        )

    def print(self, br, qa=True):
        fn = WEB / (self.id + ".html")
        fn.write_text(self.html(), encoding="utf8")
        page = br.new_page()
        page.emulate_media(media="print")
        page.set_content(fn.read_text(encoding="utf8"), wait_until="load")
        page.evaluate("document.fonts.ready")
        verdict = page.evaluate("""() => [...document.querySelectorAll('section.sheet')].map(s=>{
            const body=s.querySelector('main'), box=body.getBoundingClientRect();
            let min=box.left,max=box.right,bottom=0,conflicts=[];
            for(const node of body.querySelectorAll('*:not(svg *)')){
                if(node.classList.contains('contents')||node.classList.contains('spread'))continue;
                const r=node.getBoundingClientRect();
                if(!r.height)continue;
                max=Math.max(r.right,max); min=Math.min(r.left,min); bottom=Math.max(bottom,r.bottom)
                if(node.scrollWidth>node.clientWidth+2 && node.clientWidth>0 && ['PRE','TD','TH','H1','P'].includes(node.tagName))conflicts.push(node.textContent.slice(0,20))
            }
            const spread=body.querySelector('.spread');
            let fill=bottom-box.top;
            if(spread)fill=[...spread.children].reduce((a,e)=>a+e.getBoundingClientRect().height,0);
            return {p:s.dataset.page,fill:Math.round(100*fill/box.height),over:Math.round(bottom-box.bottom),side:Math.round(Math.max(max-box.right,box.left-min)),conflicts};
        })""")
        print(self.id, " ".join(r["p"] + ":" + str(r["fill"]) + "%" for r in verdict))
        for r in verdict:
            if r["over"] > 1 or r["side"] > 1 or r["conflicts"]:
                print("OVERFLOW", r)
        (TMP / (self.id + "-metrics.json")).write_text(json.dumps(verdict, ensure_ascii=False))
        raw = page.pdf(
            format="A4",
            prefer_css_page_size=True,
            print_background=True,
            display_header_footer=False,
            tagged=True,
        )
        page.close()
        d = fitz.open(stream=raw, filetype="pdf")
        assert len(d) == len(self.pages), (self.id, len(d), len(self.pages))
        d.set_toc([[1, f"{i:02d}　{tag}", i] for i, (tag, *_) in enumerate(self.pages, 1)])
        d.set_metadata(
            {
                "title": "2027 考研 408 · " + self.title,
                "author": "408 试题研究",
                "subject": self.footer,
                "creator": "408-Oracle",
            }
        )
        d.save(PRINT / (self.id + ".pdf"), garbage=4, deflate=True)
        d.close()
        if qa:
            with fitz.open(PRINT / (self.id + ".pdf")) as d:
                for i, p in enumerate(d, 1):
                    pix = p.get_pixmap(matrix=fitz.Matrix(1.22, 1.22))
                    pix.save(TMP / f"{self.id}-{i:02}.png")
        return verdict


def paper():
    b = Book(
        "exam", "01-paper", "计算机学科专业基础综合 · 原创预测卷", "闭卷笔试　／　请在答题纸上作答"
    )
    start = (
        cover("全国硕士研究生招生考试　·　原创模拟试题", "计算机学科专业基础综合", "2027 考研预测卷")
        + """
<div class="info"><span>科目代码　<b>408</b></span><span>考试时间　<b>180 分钟</b></span><span>满分　<b>150 分</b></span></div>
<div class="part">一、单项选择题<span>第 1～40 题，每题 2 分，共 80 分</span></div>
<div class="inst">下列每题给出的四个选项中，只有一个选项符合题目要求。请将所选答案填在答题纸上。</div>"""
    )
    for i, (a, z) in enumerate([(1, 5), (6, 11), (12, 17), (18, 22), (23, 27), (28, 33), (34, 40)]):
        qs = "".join(mc_html(r) for r in MC[a - 1 : z])
        cls = ["", "", "", "", "roomy", "", "compact"][i]
        b.add(
            f"单项选择题　{a:02d}—{z:02d}",
            '<div class="spread">' + (("<div>" + start + "</div>") if not i else "") + qs + "</div>",
            "distribute " + cls,
        )
    intro = '<div class="part">二、综合应用题<span>第 41～47 题，共 70 分</span></div><div class="inst">按各题要求写出推导、步骤或理由。算法实现可用 C 或 C++。除非另有约定，1 KiB＝1 024 B。</div>'
    b.add("综合应用题　41—42", intro + big_html(LONG[0]) + big_html(LONG[1]), "compact")
    b.add("综合应用题　43", big_html(LONG[2]), "compact controls")
    b.add("综合应用题　44", big_html(LONG[3]) + lines(5, "可在此处记录两次实验的访问轨迹。"), "roomy")
    b.add("综合应用题　45—46", big_html(LONG[4]) + big_html(LONG[5]), "")
    b.add(
        "综合应用题　47",
        big_html(LONG[6])
        + lines(3)
        + """<div class="coach" style="margin-top:4mm;text-align:center">试题结束　请检查题号与答题位置</div>""",
        "roomy",
    )
    return b


def refq(r):
    cand = [a for a in SOURCE_ITEMS if a["main"] == r["tag"] and a["form"] == "S"]
    chosen = (list(filter(lambda a: a["action"] == r["act"], cand)) or cand)[-1]
    return f"同主题　{chosen['year']} 年第 {chosen['q']} 题"


def explain_short(r):
    return f"""<div class="short"><h3><span>{r["n"]:02d}</span><span class="pick">{r["ans"]}</span>{r["title"]}<span class="anchor">{refq(r)}</span></h3>
<div class="why">{r["why"]}</div>{('<div class="mininote">' + r["tip"] + "</div>") if r["tip"] else ""}</div>"""


def explain_big(r, number=None):
    t = header(
        f"{number or r['n']}　{r['title']}",
        f"本题 {r['pts']} 分　·　{SUBJECTS[r['tag'][0]]}　／　{TOPIC[r['tag']]}",
    )
    for i, (s, ru, (p, _)) in enumerate(zip(r["solutions"], r["rubrics"], r["parts"]), 1):
        t += f'<div class="answerPart"><h3>第 {i} 问　{p} 分</h3>{s}<div class="rubric"><b>评分</b>{ru}</div></div>'
    return (
        t
        + hint("<b>复盘　</b>" + r["tip"])
        + '<div class="boxref"><b>相关真题</b><span>'
        + r["refs"]
        + "</span></div>"
    )


def answers():
    b = Book("answer", "03-solutions", "参考答案与评分指南", "原创模拟卷　／　评分细则供自测使用")
    key = '<table class="tbl keytbl">'
    for j in range(0, 40, 10):
        key += (
            "<tr><th>题号</th>"
            + "".join(f"<th>{r['n']}</th>" for r in MC[j : j + 10])
            + "</tr><tr><td>答案</td>"
            + "".join(f"<td>{r['ans']}</td>" for r in MC[j : j + 10])
            + "</tr>"
        )
    key += "</table>"
    score = table(
        ["科目", "单选题号", "单选满分", "综合题及分值", "科目满分"],
        [
            ["数据结构", "1～11", "22", "41（13）　42（10）", "45"],
            ["计算机组成原理", "12～22", "22", "43（12）　44（11）", "45"],
            ["操作系统", "23～32", "20", "45（7）　46（8）", "35"],
            ["计算机网络", "33～40", "16", "47（9）", "25"],
            ["总计", "1～40", "80", "41～47（70）", "150"],
        ],
        "breakdown",
    )
    b.add(
        "速查与计分",
        cover("2027 考研 408　／　原创预测卷", "参考答案与评分指南", "单项选择题答案速查")
        + key
        + "<h3>按科目记录成绩</h3>"
        + score
        + hint(
            "<b>自评原则　</b>单选每题 2 分，错选、漏选或多选不得分。综合题按各小问独立给分。若后续推导只沿用了前问的错误数值，步骤正确时可保留相应的过程分。"
        )
        + paras(
            "参考解答展示一种可行写法。算法、同步和设计题如有其他方案，只要满足题设并说明正确性，也可按对应得分点评分。评分标准为本卷自拟。",
            "单选解析右上角列出一题同主题真题，综合题页末列出相关训练题。“2025·41”表示汇编中 2025 年第 41 题，可用索引查到原 PDF 页码。",
        ),
    )
    for a, z in [(1, 7), (8, 16), (17, 24), (25, 32), (33, 40)]:
        b.add(
            f"单项选择题解析　{a:02d}—{z:02d}",
            '<div class="spread">' + "".join(explain_short(r) for r in MC[a - 1 : z]) + "</div>",
            "distribute",
        )
    for r in LONG:
        b.add(
            "综合应用题解析　" + str(r["n"]),
            explain_big(r),
            {41: "compact", 42: "", 43: "", 44: "micro", 45: "", 46: "roomy", 47: "micro"}[r["n"]],
        )
    return b


def response():
    b = Book("write", "02-response", "答题纸", "2027 考研 408　／　仅供模拟训练")
    gg = '<div class="formgrid">'
    for g in range(0, 40, 5):
        gg += (
            '<div class="form5">'
            + "".join(
                f"<div><b>{i:02d}</b><span>A</span><span>B</span><span>C</span><span>D</span></div>"
                for i in range(g + 1, g + 6)
            )
            + "</div>"
        )
    gg += "</div>"
    t = (
        cover("2027 考研 408　／　原创预测卷", "答题纸", "一、单项选择题　·　80 分")
        + '<div class="info"><span>姓名　　　　　　　　　</span><span>日期　　　　　　　　</span><span>开始　　　　结束　　　　</span></div>'
        + gg
    )
    t += (
        '<h3 style="margin-top:7mm">交卷后填写</h3>'
        + table(
            ["科目", "选择题得分", "综合题得分", "合计", "错题号 / 复习方向"],
            [
                ["数据结构", "　　/ 22", "　　/ 23", "　　/ 45", ""],
                ["计算机组成原理", "　　/ 22", "　　/ 23", "　　/ 45", ""],
                ["操作系统", "　　/ 20", "　　/ 15", "　　/ 35", ""],
                ["计算机网络", "　　/ 16", "　　/ 9", "　　/ 25", ""],
                ["总分", "　　/ 80", "　　/ 70", "　　/ 150", ""],
            ],
            "blank breakdown",
        )
        + lines(3, "下次需要避免的错误")
    )
    b.add("单选填涂与总分", t)

    def title(n):
        return f'<div class="wtitle"><h3>第 {n} 题</h3><span>满分 {LONG[n - 41]["pts"]} 分</span><span>得分　<i class="sbox"></i></span></div>'

    def box(n, i, k, blank=False):
        v = LONG[n - 41]["parts"][i - 1][0]
        rulings = "" if blank else "<i></i>" * k
        return f'<div class="writing"><div class="pentry"><b>（{i}）</b><span>{v} 分</span></div><div class="{"blankzone" if blank else "lines"}" style="height:{k * 8}mm">{rulings}</div></div>'

    b.add("综合应用题　41", title(41) + box(41, 1, 5) + box(41, 2, 17, True) + box(41, 3, 3))
    b.add(
        "综合应用题　42—43",
        title(42)
        + box(42, 1, 2)
        + box(42, 2, 2)
        + box(42, 3, 5)
        + title(43)
        + box(43, 1, 2)
        + '<div class="writing"><div class="pentry"><b>（2）</b><span>5 分</span></div>'
        + table(ctrlhead, [[r[0]] + ["　"] * 5 for r in ctrlrows], "blank breakdown")
        + "</div>"
        + box(43, 3, 4),
    )
    b.add("综合应用题　44", title(44) + box(44, 1, 4) + box(44, 2, 4) + box(44, 3, 8) + box(44, 4, 7))
    b.add(
        "综合应用题　45—46",
        title(45)
        + box(45, 1, 2)
        + box(45, 2, 8, True)
        + box(45, 3, 3)
        + title(46)
        + box(46, 1, 3)
        + box(46, 2, 2)
        + box(46, 3, 2),
    )
    b.add(
        "综合应用题　47",
        title(47)
        + box(47, 1, 4)
        + box(47, 2, 3)
        + box(47, 3, 3)
        + box(47, 4, 6)
        + lines(6, "补充作答区　请先标明对应题号和小问号"),
    )
    return b


def build(books):
    with sync_playwright() as pw:
        opts = dict(headless=True, args=["--no-sandbox"])
        exe = os.environ.get("CHROMIUM") or shutil.which("chromium") or shutil.which("google-chrome")
        if exe:
            opts["executable_path"] = exe
        br = pw.chromium.launch(**opts)
        for b in books:
            b.print(br)
        br.close()


if __name__ == "__main__":
    choices = {"paper": paper, "response": response, "solutions": answers}
    build([choices[k]() for k in (sys.argv[1:] or choices)])
