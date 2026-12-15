"""Fixed rolling-origin evaluations. The predictor never receives the validation year."""

import argparse
from collections import Counter
from math import comb
from pathlib import Path
from statistics import mean

import numpy as np
from common import DATA, GROUPS, OUT, TOPIC, YEARS, commonest, form, key, load, save
from scipy.optimize import linear_sum_assignment

METHODS = {
    "full": "全史频率",
    "recent": "近五年",
    "decay": "四年半衰",
    "conditional": "条件重现",
    "mix": "等权混合",
    "avoid": "隔年回避",
    "last": "照用上年",
    "uniform": "均匀抽题",
}
PROB = [m for m in METHODS if m != "avoid"]


def bin_tail(n, p):
    """P(Bin(n,p)>=j) for j=1..n."""
    return np.asarray(
        [
            sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(j, n + 1))
            for j in range(1, n + 1)
        ]
    )


def scores(counts, K, half=4, pool=6):
    """Row n is a paper. Columns are topics in this subject and item type."""
    n, T = counts.shape
    assert n >= 2
    indicators = counts[:, :, None] >= np.arange(1, K + 1)
    # Same units across topics. No normalization across distinct occurrence events.
    f = indicators.mean(axis=0)
    old = np.arange(n - 1, -1, -1)
    w = np.exp2(-old / half)
    decay = np.average(indicators, weights=w, axis=0)
    states = counts > 0
    mask = states[:-1] == states[-1]
    cond = ((indicators[1:] * mask[:, :, None]).sum(axis=0) + pool * f) / (
        mask.sum(axis=0)[:, None] + pool
    )
    return dict(
        full=f,
        recent=indicators[-5:].mean(axis=0),
        decay=decay,
        conditional=cond,
        mix=(f + decay + cond) / 3,
        avoid=f * np.where(states[-1, :, None], 0.5, 1.0),
        last=indicators[-1].astype(float),
        uniform=np.tile(bin_tail(K, 1 / T), (T, 1)),
    )


def choose(matrix, topics, K):
    """Return exactly K seats. Respect topic multiplicities and recover mathematical ties."""
    assert matrix.shape == (len(topics), K)
    assert np.all(np.diff(matrix, axis=1) <= 1e-12)
    rank = sorted(
        [(-round(float(matrix[i, j]), 12), j + 1, t) for i, t in enumerate(topics) for j in range(K)]
    )
    return [(topic, j, -s) for s, j, topic in rank[:K]]


def overlap(pred, truth):
    return sum((Counter(pred) & Counter(truth)).values())


def aligned(pred, history):
    """Assemble the within-subject positions from a fixed multiset."""
    K = len(pred)
    table = np.zeros((K, K), dtype=int)
    for rr in history:
        for i, x in enumerate(pred):
            for j, r in enumerate(rr[:K]):
                if r[0] == x[0]:
                    table[i, j] += 1
    i, j = linear_sum_assignment(-table)
    return [pred[u] for v, u in sorted(zip(j, i))]


def observations(rows, field="main"):
    d = {y: {g: [] for g in GROUPS} for y in YEARS}
    for r in sorted(rows, key=key):
        y, q = key(r)
        g = r["subject"] + form(q)
        d[y][g].append((r[field], r["action"]))
    return d


def forecasts(history, g, half=4, pool=6):
    """History is already sliced, from earliest to latest. No validation data passed in."""
    K = GROUPS[g]
    topics = sorted(t for t in TOPIC if t[0] == g[0])
    hist_ct = [Counter(a for a, _ in v) for v in history]
    counts = np.array([[c[t] for t in topics] for c in hist_ct])
    modal = {t: commonest(Counter(b for v in history for a, b in v if a == t)) for t in topics}
    margins = scores(counts, K, half, pool)
    seats = {m: aligned(choose(A, topics, K), history) for m, A in margins.items() if m != "uniform"}
    return topics, counts, modal, margins, seats


def evaluate(d, years=range(2015, 2028), start=2009, half=4, pool=6):
    # All entries in 'folds' are predictions on years that have already happened.
    folds = []
    picks = []
    events = []
    future = []
    details = []
    for year in years:
        tally = {m: Counter() for m in METHODS}
        for g, K in GROUPS.items():
            h = [d[y][g] for y in range(start, year)]
            topics, counts, actions, probs, seats = forecasts(h, g, half, pool)
            observed = d.get(year, {}).get(g, [])
            truth = [t for t, a in observed]
            if year < 2027:
                assert len(truth) == K
            for m, assignment in seats.items():
                for j, (t, repeat, s) in enumerate(assignment, 1):
                    picks.append(
                        dict(
                            year=year,
                            method=m,
                            group=g,
                            position=j,
                            topic=t,
                            task=actions[t],
                            repeat=repeat,
                            marginal=s,
                        )
                    )
            for i, t in enumerate(topics):
                c = counts[:, i]
                if year == 2027:
                    future.append(
                        dict(
                            group=g,
                            code=t,
                            topic=TOPIC[t],
                            items=sum(c),
                            years=int((c > 0).sum()),
                            last5=int((c[-5:] > 0).sum()),
                            last_year=max([start + j for j, z in enumerate(c) if z] or ["-"]),
                            action=actions[t],
                            **{m: round(float(probs[m][i, 0]), 8) for m in PROB},
                            second=round(float(probs["mix"][i, 1]), 8) if K > 1 else 0,
                            picked=sum(x[0] == t for x in seats["mix"]),
                            series=" ".join(map(str, c)),
                        )
                    )
                else:
                    events.append(
                        dict(
                            year=year,
                            group=g,
                            topic=t,
                            actual=truth.count(t),
                            **{m: round(float(probs[m][i, 0]), 10) for m in PROB},
                        )
                    )
            if year == 2027:
                continue
            # Marginal binomial expectation under uniform draws with replacement.
            # No arbitrary random paper is substituted for this analytic mean.
            actual = np.array([truth.count(t) for t in topics])
            for m in METHODS:
                z = tally[m]
                if m == "uniform":
                    fine = sum(float(probs[m][i, :c].sum()) for i, c in enumerate(actual))
                    act = 0.0
                    for i, t in enumerate(topics):
                        c = observed.count((t, actions[t]))
                        act += float(probs[m][i, :c].sum())
                    chapter = sum(
                        float(bin_tail(K, sum(t[:2] == k for t in topics) / len(topics))[:c].sum())
                        for k, c in Counter(t[:2] for t in truth).items()
                    )
                    # Uniform positional expectation uses native draw order, without assignment.
                    slot = K / len(topics)
                else:
                    pred = [t for t, _, _ in seats[m]]
                    fine = overlap(pred, truth)
                    act = overlap([(t, actions[t]) for t in pred], observed)
                    chapter = overlap([t[:2] for t in pred], [t[:2] for t in truth])
                    slot = sum(a == b for a, b in zip(pred, truth))
                z[g] += fine
                z["fine"] += fine
                z[g[1]] += fine
                z["chapter"] += chapter
                z["action"] += act
                z["slot"] += slot
                if m in PROB:
                    z["sq"] += float(np.sum((probs[m][:, 0] - (actual > 0)) ** 2))
                    z["bins"] += len(topics)
                details.append(
                    dict(
                        year=year,
                        group=g,
                        method=m,
                        K=K,
                        hits=round(fine, 10),
                        chapter=round(chapter, 10),
                        action=round(act, 10),
                        slot=round(slot, 10),
                    )
                )
        if year == 2027:
            continue
        for m, z in tally.items():
            assert z["action"] <= z["fine"] + 1e-6 and z["fine"] <= z["chapter"] + 1e-6
            folds.append(
                dict(
                    year=year,
                    method=m,
                    **{
                        k: round(z[k], 10)
                        for k in ["fine", "S", "L", "chapter", "action", "slot", *GROUPS]
                    },
                    brier=round(z["sq"] / z["bins"], 10) if m in PROB else "",
                )
            )
    return dict(folds=folds, picks=picks, events=events, forecast=future, groups=details)


def paired(x, block=2, B=20000, seed=4082027):
    """Circular moving block interval over *years*, not independent questions."""
    x = np.asarray(x, dtype=float)
    m = len(x)
    starts = np.random.default_rng(seed).integers(0, m, size=(B, (m + block - 1) // block))
    idx = ((starts[:, :, None] + np.arange(block)) % m).reshape(B, -1)[:, :m]
    return list(np.quantile(x[idx].mean(axis=1), [0.025, 0.975]))


def summary(folds):
    out = []
    for m in METHODS:
        rows = [z for z in folds if z["method"] == m]
        out.append(
            dict(
                method=m,
                method_zh=METHODS[m],
                years=len(rows),
                total=round(sum(z["fine"] for z in rows), 8),
                **{
                    k: round(mean([z[k] for z in rows]), 8) if rows[0][k] != "" else ""
                    for k in ["fine", "S", "L", "chapter", "action", "slot", "brier", *GROUPS]
                },
                last5=round(mean([z["fine"] for z in rows[-5:]]), 8),
            )
        )
    return out


def contrasts(folds):
    by = {m: np.array([z["fine"] for z in folds if z["method"] == m], dtype=float) for m in METHODS}
    for m in METHODS:
        if m == "mix":
            continue
        diff = by["mix"] - by[m]
        l, u = paired(diff)
        yield dict(
            reference=m,
            delta=round(diff.mean(), 8),
            low=round(l, 8),
            high=round(u, 8),
            wins=int((diff > 1e-8).sum()),
            ties=int((abs(diff) <= 1e-8).sum()),
            losses=int((diff < -1e-8).sum()),
        )


def calibration(events):
    for m in PROB:
        for a in range(0, 10, 2):
            rows = [r for r in events if a / 10 <= r[m] < (a + 2) / 10 or (a == 8 and r[m] == 1)]
            if rows:
                yield dict(
                    method=m,
                    lower=a / 10,
                    upper=(a + 2) / 10,
                    n=len(rows),
                    yes=sum(r["actual"] > 0 for r in rows),
                    mean_pred=round(mean(r[m] for r in rows), 8),
                    observed=round(mean(r["actual"] > 0 for r in rows), 8),
                )


def main(out=OUT):
    rows = load(DATA / "items.csv")
    d = observations(rows)
    results = evaluate(d)
    for name, r in results.items():
        save(out / (name + ".csv"), r)
    folds = results["folds"]
    save(out / "summary.csv", summary(folds))
    save(out / "contrasts.csv", contrasts(folds))
    save(out / "calibration.csv", calibration(results["events"]))
    save(
        out / "auto2027.csv",
        [r for r in results["picks"] if r["year"] == 2027 and r["method"] == "mix"],
    )
    sg = []
    for name, field, start, half, pool in [
        ("base", "main", 2009, 4, 6),
        ("first", "first", 2009, 4, 6),
        ("second", "second", 2009, 4, 6),
        ("no2009", "main", 2010, 4, 6),
        ("h2", "main", 2009, 2, 6),
        ("h8", "main", 2009, 8, 6),
        ("k3", "main", 2009, 4, 3),
        ("k12", "main", 2009, 4, 12),
    ]:
        alt = (
            results
            if name == "base"
            else evaluate(observations(rows, field), start=start, half=half, pool=pool)
        )
        su = {r["method"]: r for r in summary(alt["folds"])}
        baseline = [
            (r["group"], r["topic"])
            for r in results["picks"]
            if r["year"] == 2027 and r["method"] == "mix"
        ]
        altset = [
            (r["group"], r["topic"])
            for r in alt["picks"]
            if r["year"] == 2027 and r["method"] == "mix"
        ]
        for m in ["mix", "full", "last"]:
            z = su[m]
            sg.append(
                dict(
                    variant=name,
                    method=m,
                    first_year=start,
                    half=half,
                    pool=pool,
                    annual=z["fine"],
                    rate=round(z["fine"] / 47, 8),
                    brier=z["brier"],
                    same_seats=overlap(baseline, altset) if m == "mix" else "",
                )
            )
    save(out / "sensitivity.csv", sg)
    x = [
        a["fine"] - b["fine"]
        for a, b in zip(
            [z for z in folds if z["method"] == "mix"], [z for z in folds if z["method"] == "full"]
        )
    ]
    save(
        out / "block_lengths.csv",
        [
            dict(length=k, mean=mean(x), low=l, high=u)
            for k in [1, 2, 3, 4]
            for l, u in [paired(x, k)]
        ],
    )
    for r in summary(folds):
        print(r["method"], r["fine"], r["brier"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT)
    main(ap.parse_args().out)
