"""2027 independent scoring. No modification of the history, template or forecasts."""

import argparse
import hashlib
from collections import Counter
from pathlib import Path

from common import ACTIONS, GROUPS, OUT, SUBJECTS, TOPIC, form, key, load


def overlap(a, b):
    return sum((Counter(a) & Counter(b)).values())


def read_actual(path):
    rows = load(path)
    if len(rows) != 47 or {key(r) for r in rows} != {(2027, q) for q in range(1, 48)}:
        raise ValueError("需 47 道主问题，年度为 2027，题号 1 至 47 各一次。")
    actual = []
    count = Counter()
    for r in sorted(rows, key=key):
        s = r["subject"]
        t = r["main"]
        a = r["action"]
        if s not in SUBJECTS or t not in TOPIC or t[0] != s or a not in ACTIONS:
            raise ValueError(f"{r['q']} 题的学科、主标签或动作不符合码表。")
        g = s + form(r["q"])
        count[g] += 1
        actual.append((g, count[g], t, a))
    if count != Counter(GROUPS):
        raise ValueError("新卷科目或题型配额已变。请另立可比方案，不能沿用分母。")
    return actual


def score(path, out=OUT):
    actual = read_actual(path)
    registered = out / "registered.csv"
    if (out / "registered.sha256").read_text().split()[0] != hashlib.sha256(
        registered.read_bytes()
    ).hexdigest():
        raise ValueError("清单摘要不一致，停止评分。")
    forecasts = load(registered)
    for m in ["full", "mix", "paper"]:
        plan = [
            (r["group"], int(r["position"]), r["topic"], r["task"])
            for r in forecasts
            if r["version"] == m
        ]
        if len(set((g, pos) for g, pos, _, _ in plan)) != 47:
            raise ValueError("清单题位缺失。")
        for layer in ["all", "S", "L", *GROUPS]:
            P, A = ([r for r in X if layer in ["all", r[0], r[0][-1]]] for X in (plan, actual))

            def val(func):
                return overlap(map(func, P), map(func, A))

            h = val(lambda r: (r[0], r[2]))
            yield dict(
                method=m,
                scope=layer,
                n=len(P),
                hits=h,
                rate=round(h / len(P), 6),
                chapter=val(lambda r: (r[0], r[2][:2])),
                position=val(lambda r: r[:3]),
                action=val(lambda r: (r[0], r[2], r[3])),
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("actual", type=Path)
    p.add_argument("--out", type=Path, default=OUT)
    a = p.parse_args()
    for r in score(a.actual, a.out):
        print(", ".join(str(k) + "=" + str(v) for k, v in r.items()))
