"""Record this year's predictions independently of the future scoring input."""

import argparse
import hashlib
import sys
from collections import Counter
from pathlib import Path

from common import ACTIONS, DATA, GROUPS, OUT, TOPIC, R, form, load, save


def freeze(out=OUT):
    sys.path.insert(0, str(R.parent / "materials" / "src"))
    from content import LONG, MC

    items = load(DATA / "items.csv")
    fcasts = {(r["group"], r["code"]): r for r in load(out / "forecast.csv")}
    fsh = {
        (r["group"], r["topic"]): r["score"]
        for r in load(out / "extra_events.csv")
        if r["method"] == "shrink4" and r["year"] == "2027" and r["repeat"] == "1"
    }
    forecast = load(out / "picks.csv")
    registries = {
        m: [r for r in forecast if r["year"] == "2027" and r["method"] == m] for m in ("full", "mix")
    }
    assert len(MC) == 40 and len(LONG) == 7
    manual = []
    seen = Counter()
    subpt = Counter()
    for z in MC + LONG:
        q = z["n"]
        t = z["tag"]
        g = t[0] + form(q)
        seen[g] += 1
        a = fcasts[g, t]
        point = z.get("pts", 2)
        subpt[t[0]] += point
        assert z["act"] in ACTIONS
        refs = [r for r in items if r["form"] == form(q) and r["main"] == t]
        manual.append(
            dict(
                year=2027,
                q=q,
                group=g,
                position=seen[g],
                topic=t,
                task=z["act"],
                points=point,
                focus=z["title"],
                definition=TOPIC[t],
                years=a["years"],
                recent=a["last5"],
                mix=a["mix"],
                shrink4=fsh[g, t],
                anchors=" ".join(r["year"] + "." + r["q"] for r in refs),
            )
        )
    assert seen == Counter(GROUPS) and subpt == Counter(D=45, C=45, O=35, N=25)
    save(out / "paper2027.csv", manual)
    registries["paper"] = manual
    frozen = []
    for name, rows in registries.items():
        assert len(rows) == 47
        for r in rows:
            frozen.append(
                dict(
                    version=name,
                    group=r["group"],
                    position=r["position"],
                    topic=r["topic"],
                    task=r["task"],
                )
            )
    save(out / "registered.csv", frozen)
    changes = []

    def by_group(l, g):
        return Counter(r["topic"] for r in l if r["group"] == g)

    for m in ("full", "mix"):
        for g in GROUPS:
            base = by_group(registries[m], g)
            cur = by_group(manual, g)
            changes.append(
                dict(
                    model=m,
                    group=g,
                    count=GROUPS[g],
                    common=sum((base & cur).values()),
                    remove=" ".join(sorted((base - cur).elements())),
                    add=" ".join(sorted((cur - base).elements())),
                )
            )
    save(out / "adjustments.csv", changes)
    save(
        out / "actual_template.csv",
        [dict(year=2027, q=q, subject="", main="", action="") for q in range(1, 48)],
    )
    digest = hashlib.sha256((out / "registered.csv").read_bytes()).hexdigest()
    (out / "registered.sha256").write_text(digest + "  registered.csv\n")
    print("Forecast content digest (local check only)", digest)
    print(
        "Shared with auto",
        [(m, sum(a["common"] for a in changes if a["model"] == m)) for m in ("full", "mix")],
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT)
    freeze(ap.parse_args().out)
