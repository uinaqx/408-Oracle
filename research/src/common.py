"""Shared file schema and checks for 408-Oracle."""

import csv
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parents[1]
DATA = R / "data"
OUT = R / "results"
SUBJECTS = {"D": "数据结构", "C": "计算机组成原理", "O": "操作系统", "N": "计算机网络"}
FORMS = {"S": "单项选择", "L": "综合应用"}
GROUPS = {"DS": 11, "CS": 11, "OS": 10, "NS": 8, "DL": 2, "CL": 2, "OL": 2, "NL": 1}
ACTIONS = {"判别", "计算", "推演", "设计", "解释"}
YEARS = tuple(range(2009, 2027))


def load(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t" if Path(path).suffix == ".tsv" else ","))


def save(path, rows, fields=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(rows)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=fields or list(rows[0]),
            delimiter="\t" if path.suffix == ".tsv" else ",",
            lineterminator="\n",
        )
        w.writeheader()
        w.writerows(rows)


def key(r):
    return (int(r["year"]), int(r["q"]))


def unique(rows):
    d = {key(row): row for row in rows}
    assert len(rows) == len(d)
    return d


TOPIC = {row["code"]: row["topic"] for row in load(DATA / "topics.tsv")}
CHAPTER = {row["code"][:2]: row["chapter_name"] for row in load(DATA / "topics.tsv")}
assert len(CHAPTER) == 24 and len(TOPIC) == 90


def form(q):
    return "S" if int(q) <= 40 else "L"


def commonest(c):
    return min(c, key=lambda x: (-c[x], x)) if c else "-"


def kappa(a, b):
    assert len(a) == len(b) and a
    ca, cb = Counter(a), Counter(b)
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b)) / n
    expected = sum(v * cb[k] for k, v in ca.items()) / (n * n)
    return observed, expected, (observed - expected) / (1 - expected)
