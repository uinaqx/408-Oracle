"""Audit question boundaries from the supplied PDF. Keep raw material local."""

import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "all-cs408-questions.pdf"
SHA = "bcb8eec0572db339148e9e14588ee87cb96b4e0d5aa9f25cb49beec151675777"
COVERS = [17, 25, 35, 51, 62, 73, 82, 92, 102, 113, 122, 131, 141, 151, 161, 171, 182, 193, 205]


def subject(year, q):
    if q <= 40:
        if q <= 10 + (year != 2009):
            return "D"
        if q <= 22:
            return "C"
        if q <= 32:
            return "O"
        return "N"
    return {2014: "DDNCCOO", 2016: "NDDCCOO", 2019: "DDOOCCN"}.get(year, "DDCCOON")[q - 41]


def extract(path=SOURCE):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA, (
        "Expected the repository PDF, version 3542f75"
    )
    pages = [""] + subprocess.check_output(["pdftotext", "-layout", str(path), "-"]).decode(
        "utf-8"
    ).split("\f")[:-1]
    assert len(pages) == 205
    records = []
    for year, (a, b) in enumerate(zip(COVERS, COVERS[1:]), 2009):
        assert str(year) in pages[a] + pages[a + 1]
        q = 0
        between = False
        for p in range(a + 1, b):
            lines = pages[p].rstrip().splitlines()
            if lines and lines[-1].strip() == str(p - 16):
                lines.pop()
            for i, line in enumerate(lines, 1):
                m = re.match(r"^\s*([1-9][0-9]?)[.．、]\s*(.*)", line)
                if m and int(m[1]) == q + 1 and q < 47:
                    q += 1
                    between = False
                    r = dict(
                        year=year, q=q, subject=subject(year, q), page=p, end=p, line=i, lines=[]
                    )
                    records.append(r)
                if q == 40 and "综合应用题" in line:
                    line = re.split(r"(?:二、)?综合应用题", line)[0]
                    if line.strip():
                        r["lines"].append(line)
                    between = True
                if q and line.strip() and not between:
                    r["lines"].append(line.rstrip())
                    r["end"] = p
        assert q == 47
    # Independent spatial extraction. This edition sets all question number tokens
    # at x=79.37 pt, and continuation markers, decimals and IPs are not standalone.
    anchors = []
    with fitz.open(path) as pdf:
        for p in pdf[17:]:
            for w in p.get_text("words"):
                if abs(w[0] - 79.37) < 0.1 and re.fullmatch(r"[1-9][0-9]?\.", w[4]):
                    anchors.append((p.number + 1, int(w[4][:-1]), round(w[1], 2)))
    assert [(r["page"], r["q"]) for r in records] == [(p, q) for p, q, y in anchors]
    for r, (_, _, y) in zip(records, anchors):
        r["y"] = y
        r["text"] = "\n".join(r.pop("lines")).strip()
        assert r["q"] > 40 or re.search(r"[DＤ][.．、:：)]", re.sub(r"\s+", "", r["text"]))
        if r["q"] <= 40:
            r["points"], r["origin"] = 2, "单选统一"
        elif r["year"] == 2026:
            points = re.findall(r"（(\d+)分）", re.sub(r"\s", "", r["text"]))
            r["points"], r["origin"] = sum(map(int, points)), "小问合计"
        else:
            score = re.match(r"\d+\.[（(](?:本题)?(\d+)分[）)]", re.sub(r"\s", "", r["text"]))
            r["points"], r["origin"] = (int(score[1]), "卷面标注") if score else ("", "未标分值")
    return records, pages


def write(records, pages, out):
    out.mkdir(exist_ok=True, parents=True)
    for s in "DCON":
        rows = [r for r in records if r["subject"] == s]
        (out / f"{s}.txt").write_text(
            "".join(
                f"\n### {r['year']}-{r['q']:02}  p.{r['page']}-{r['end']}\n{r['text']}\n"
                for r in rows
            ),
            encoding="utf8",
        )
    (out / "records.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf8"
    )
    (out / "syllabus.txt").write_text("\n".join(pages[3:17]), encoding="utf8")
    with (out / "boundaries.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            ["year", "q", "subject", "pdf_page", "end_page", "line", "y_pt", "points", "origin"]
        )
        w.writerows(
            [r[k] for k in ["year", "q", "subject", "page", "end", "line", "y", "points", "origin"]]
            for r in records
        )
    print(len(records), Counter(r["subject"] for r in records))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", type=Path, default=SOURCE)
    ap.add_argument("--out", type=Path, default=ROOT / "tmp" / "audit")
    a = ap.parse_args()
    write(*extract(a.pdf), a.out)
