"""Exploratory sensitivity: overlap decomposition and single-year deletions."""

from collections import Counter, defaultdict

from common import DATA, GROUPS, OUT, TOPIC, YEARS, load, save


def compare_policies(out=OUT):
    tickets = defaultdict(set)
    for r in load(out / "picks.csv"):
        if int(r["year"]) == 2027 or r["method"] not in ("mix", "full"):
            continue
        tickets[r["method"]].add((int(r["year"]), r["group"], r["topic"], int(r["repeat"])))
    actual = Counter(
        (int(r["year"]), r["subject"] + r["form"], r["main"]) for r in load(DATA / "items.csv")
    )
    a = tickets["full"]
    b = tickets["mix"]
    assert len(a) == len(b) == 564
    rows = []
    for category, ss in [("common", a & b), ("full_only", a - b), ("mix_only", b - a)]:
        for form in ["all", "S", "L"]:
            section = [t for t in ss if form == "all" or t[1][1] == form]
            count = sum(actual[y, g, t] >= j for y, g, t, j in section)
            rows.append(
                dict(
                    category=category,
                    form=form,
                    hits=count,
                    seats=len(section),
                    ratio=round(count / len(section), 8),
                )
            )
    save(out / "shared_seats.csv", rows)


def deletions(out=OUT):
    """Drop one year and examine full-history ranking. A tie on score and j can go either way."""
    counts = Counter(
        (int(r["year"]), r["subject"] + r["form"], r["main"]) for r in load(DATA / "items.csv")
    )
    results = []
    for g, K in GROUPS.items():
        T = sorted(t for t in TOPIC if t[0] == g[0])
        survive = Counter()
        possible = Counter()
        fixed = Counter()
        for drop in YEARS:
            rank = sorted(
                (-sum(counts[y, g, t] >= j for y in YEARS if y != drop), j, t)
                for t in T
                for j in range(1, K + 1)
            )
            for i, (value, j, t) in enumerate(rank):
                if j != 1:
                    continue
                survive[t] += int((value, j) < rank[K][:2])
                possible[t] += int((value, j) <= rank[K - 1][:2])
                fixed[t] += int(i < K)
        for t in T:
            assert 0 <= survive[t] <= fixed[t] <= possible[t] <= 18
            results.append(
                dict(group=g, topic=t, guaranteed=survive[t], selected=fixed[t], possible=possible[t])
            )
    save(out / "deletion2027.csv", results)


def main(out=OUT):
    compare_policies(out)
    deletions(out)


if __name__ == "__main__":
    main()
