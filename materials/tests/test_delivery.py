"""Read final artefacts back from disk. No workbook authoring occurs here."""

import csv
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as xml
import zipfile
from pathlib import Path

import fitz

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "materials/src"))
from content import LONG, MC

EXP = BASE / "output"


def main():
    counts = [12, 6, 13, 20, 14]
    results = BASE / "research/results"
    pages = {}
    for n, c in enumerate(counts, 1):
        (pdf,) = list((EXP / "pdf").glob(f"{n:02}-*.pdf"))
        with fitz.open(pdf) as doc:
            assert len(doc) == len(doc.get_toc()) == c
            pages[n] = [p.get_text() for p in doc]
            for i, pg in enumerate(doc):
                assert 594 < pg.rect.width < 597 and 840 < pg.rect.height < 844
                t = pages[n][i]
                assert f"{i + 1:02} / {c:02}" in t and "�" not in t and len(t) > 60
                assert not any(
                    x in t for x in ["undefined", "NaN", "/workspace/", "__CORPUS__", "TODO"]
                )
                allwords = pg.get_text("words")
                assert all(
                    w[0] > 20
                    and w[2] < pg.rect.width - 20
                    and w[1] > 10
                    and w[3] < pg.rect.height - 8
                    for w in allwords
                ), (pdf, i)
            if n == 1:
                nums = [
                    int(w[4][:-1])
                    for pg in doc
                    for w in pg.get_text("words")
                    if 48 < w[0] < 52 and re.fullmatch(r"[1-9][0-9]?\.", w[4])
                ]
                assert nums == list(range(1, 48))
                assert all("参考答案" not in t and "评分" not in t for t in pages[n])
            if n == 4:
                assert (
                    len(
                        [
                            x
                            for pg in doc
                            for x in pg.get_links()
                            if x.get("uri", "").startswith("https://doi.org/")
                        ]
                    )
                    == 3
                )
        fm = BASE / "tmp" / "pdfs" / (pdf.stem + "-metrics.json")
        if fm.exists():
            for measure in json.loads(fm.read_text()):
                assert measure["over"] <= 1 and measure["side"] <= 1 and not measure["conflicts"], (
                    pdf,
                    measure,
                )
    start = pages[3][0].split("按科目记录成绩")[0]
    keys = re.findall(r"^[ABCD]$", start, re.M)
    assert keys == [r["ans"] for r in MC]
    ansinfo = re.findall(r"^(\d\d)\s+([ABCD])\s+", "\n".join(pages[3][1:6]), re.M)
    assert ansinfo == [(f"{x['n']:02}", x["ans"]) for x in MC], ansinfo
    assert "1480FFF7H" in pages[3][8] and "00ABC23AH" in pages[3][11]
    for x in LONG:
        assert x["title"] in pages[3][x["n"] - 35]
    assert "50.4%" in pages[4][0] and "276" in pages[4][5] and "0.1416" in pages[4][7]
    assert "524" in pages[4][6] and "37/47" in pages[4][15]
    a = (EXP / "07-408-lab.html").read_text(encoding="utf8")
    embedded = json.loads(
        re.search(r'<script id="source" type="application/json">(.*?)</script>', a, re.S)[1]
    )
    assert embedded["questions"] == json.loads(json.dumps(MC + LONG))
    assert len(embedded["items"]) == 846 and len(embedded["folds"]) == 96
    assert sum(len(x["tasks"]) for x in embedded["items"]) == 374
    assert sum(bool(x["reason"]) for x in embedded["items"]) == 15
    assert "__LOGIC__" not in a
    with (results / "paper2027.csv").open(encoding="utf8") as f:
        plan = list(csv.DictReader(f))
    assert [(r["topic"], r["task"]) for r in plan] == [(q["tag"], q["act"]) for q in MC + LONG]
    digest = hashlib.sha256((results / "registered.csv").read_bytes()).hexdigest()
    assert digest == "f9a6995a7770860e19996d80d8676ef535828ec51438fb3e03477eb2574f22cc"
    source = BASE / "outputs/408-2027/06-dataset.xlsx"
    ns = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(source) as z:
        assert z.testzip() is None
        book = xml.fromstring(z.read("xl/workbook.xml"))
        assert len(book.findall(".//x:sheet", ns)) == 6
        tables = [p for p in z.namelist() if re.fullmatch(r"xl/tables/table[0-9]+\.xml", p)]
        assert len(tables) == 5
        nform = 0
        for i, n in enumerate([36, 52, 185, 851, 379, 28], 1):
            sh = xml.fromstring(z.read("xl/worksheets/sheet%d.xml" % i))
            assert len(sh.findall(".//x:row", ns)) >= n
            assert not sh.findall('.//x:c[@t="e"]', ns)
            for c in sh.findall(".//x:c", ns):
                if c.find("x:f", ns) is not None:
                    nform += 1
                    assert c.find("x:v", ns) is not None
        assert nform == 3932, nform
    print(
        "PASS 65 bookmarked PDF pages, 47 questions, key and guide, HTML, registered topics, six sheets and 3932 cached formulas"
    )


if __name__ == "__main__":
    main()
