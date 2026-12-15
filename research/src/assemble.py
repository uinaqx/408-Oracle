"""Join two annotation passes, hand adjudications, and independent PDF coordinates."""

from collections import Counter

from common import (
    ACTIONS,
    CHAPTER,
    DATA,
    GROUPS,
    OUT,
    SUBJECTS,
    TOPIC,
    YEARS,
    form,
    kappa,
    key,
    load,
    save,
    unique,
)

A = DATA / "annotations"


def reliability(rows):
    for label in ["all", "S", "L", *SUBJECTS, *GROUPS]:
        subset = [
            r for r in rows if label in ["all", r["subject"], r["form"], r["subject"] + r["form"]]
        ]
        for k in [2, 3]:
            a = [r["first"][:k] for r in subset]
            b = [r["second"][:k] for r in subset]
            o, e, h = kappa(a, b)
            yield dict(
                group=label,
                level=("chapter" if k == 2 else "topic"),
                n=len(a),
                diff=sum(x != y for x, y in zip(a, b)),
                agreement=round(o, 8),
                expected=round(e, 8),
                kappa=round(h, 8),
            )


def main(data=DATA, out=OUT):
    anchors = unique(load(DATA / "boundaries.csv"))
    assert set(anchors) == {(y, q) for y in YEARS for q in range(1, 48)}
    first = unique(sum((load(A / f"{s}.tsv") for s in SUBJECTS), []))
    second = unique(sum((load(A / f"second_{s}.tsv") for s in ["DC", "ON"]), []))
    assert set(anchors) == set(first) == set(second)
    disputes = unique(load(DATA / "adjudication.tsv"))
    assert {k for k in first if first[k]["main"] != second[k]["main"]} == set(disputes)
    rows = []
    pos = Counter()
    for k, r in sorted(anchors.items()):
        y, q = k
        a = first[k]
        b = second[k]
        s = r["subject"]
        f = form(q)
        t = disputes.get(k, a)["main"]
        assert a["main"] in TOPIC and b["main"] in TOPIC and a["main"][0] == s == b["main"][0]
        assert t in (a["main"], b["main"])
        assert a["action"] in ACTIONS and a["confidence"] in ["高", "中", "低"]
        sec = [] if a["secondary"] == "-" else a["secondary"].split(",")
        assert (
            all(h in TOPIC for h in sec) and a["main"] not in sec and len(set(sec)) == len(sec) <= 2
        ), (k, sec)
        if t != a["main"]:
            sec = [a["main"]] + [x for x in sec if x != t]
        pos[y, s, f] += 1
        rows.append(
            dict(
                year=y,
                q=q,
                subject=s,
                subject_zh=SUBJECTS[s],
                form=f,
                position=pos[y, s, f],
                main=t,
                chapter=CHAPTER[t[:2]],
                topic=TOPIC[t],
                action=a["action"],
                focus=a["focus"],
                secondary=",".join(sec[:2]) or "-",
                confidence=a["confidence"],
                first=a["main"],
                second=b["main"],
                pdf_page=r["pdf_page"],
                end_page=r["end_page"],
                printed_page=int(r["pdf_page"]) - 16,
                y_pt=r["y_pt"],
                points=r["points"],
                origin=r["origin"],
            )
        )
    parts = sorted(
        sum((load(A / f"{s}_long.tsv") for s in SUBJECTS), []), key=lambda r: (key(r), int(r["part"]))
    )
    nos = Counter()
    for p in parts:
        k = key(p)
        nos[k] += 1
        assert (
            k in anchors
            and k[1] > 40
            and int(p["part"]) == nos[k]
            and p["tag"] in TOPIC
            and p["skill"]
        ), p
    assert set(nos) == {k for k in anchors if k[1] > 40} - {(2009, 47)}
    save(data / "items.csv", rows)
    save(data / "tasks.csv", [dict(**p, topic=TOPIC[p["tag"]]) for p in parts])
    save(
        out / "decisions.csv",
        [
            dict(
                year=k[0],
                q=k[1],
                first=first[k]["main"],
                second=second[k]["main"],
                main=disputes[k]["main"],
                reason=disputes[k]["reason"],
            )
            for k in sorted(disputes)
        ],
    )
    rel = list(reliability(rows))
    save(out / "agreement.csv", rel)
    print(len(rows), "items;", len(parts), "subtasks;", len(disputes), "decisions")
    for x in rel[:6]:
        print(x)


if __name__ == "__main__":
    main()
