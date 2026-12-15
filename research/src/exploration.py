"""Declared exploratory analyses following the fixed historical comparison."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from statistics import mean

import numpy as np
from common import CHAPTER, DATA, GROUPS, OUT, TOPIC, YEARS, key, load, save, unique
from forecast import observations, scores
from scipy.optimize import minimize
from scipy.special import expit


@lru_cache(None)
def distinct_probability(counts, allowed=0):
    """P(number of equal pairs <= allowed) under a uniform labelled matching."""
    if not sum(counts):
        return Fraction(1)
    if allowed < 0 or max(counts) > sum(counts) // 2 + allowed:
        return Fraction()
    first = list(counts)
    i = first.index(max(first))
    first[i] -= 1
    result = Fraction()
    for j, n in enumerate(first):
        if n == 0 or (j == i and not allowed):
            continue
        left = first.copy()
        left[j] -= 1
        result += Fraction(n, sum(first)) * distinct_probability(
            tuple(sorted(left)), allowed - int(j == i)
        )
    return result


def scan(placements, n, shortest):
    return max(
        abs(
            Fraction(sum(x < t for x in placements), t)
            - Fraction(sum(x >= t for x in placements), n - t)
        )
        for t in range(shortest, n - shortest + 1)
    )


def scan_test(series, shortest):
    n = len(series)
    s = sum(series)
    t = scan([i for i, x in enumerate(series) if x], n, shortest)
    # All possible locations, comparisons with the rational cutoff by cross multiplication.
    exceed = 0
    total = 0
    for subset in combinations(range(n), s):
        total += 1
        for j in range(shortest, n - shortest + 1):
            a = sum(x < j for x in subset)
            if abs(a * n - s * j) * t.denominator >= t.numerator * j * (n - j):
                exceed += 1
                break
    return dict(
        min_length=shortest,
        observed=str(t),
        at_least=exceed,
        permutations=total,
        proportion=exceed / total,
    )


def structural(out, rows):
    tasks = load(DATA / "tasks.csv")
    ctx = unique(load(DATA / "contexts.tsv"))
    items = unique(rows)
    assert len(ctx) == 126 and set(ctx) == {k for k in items if k[1] > 40}
    peryear = []
    code_years = []
    for y in YEARS:
        yy = [(k, r) for k, r in ctx.items() if k[0] == y]
        coding = [k for k, r in yy if r["implementation"] == "C"]
        assert len(coding) == 1 and items[coding[0]]["subject"] == "D"
        code_years.append(items[coding[0]]["main"].startswith("D2"))

        def paired_themes(s, n):
            return " ".join(items[k]["main"][:n] for k, r in yy if items[k]["subject"] == s)

        links = [(k[1], int(z)) for k, r in yy if r["uses"] != "-" for z in r["uses"].split(",")]
        for later, earlier in links:
            assert earlier < later
        peryear.append(
            dict(
                year=y,
                code_q=coding[0][1],
                code_theme=items[coding[0]]["main"],
                D=paired_themes("D", 3),
                C=paired_themes("C", 3),
                O=paired_themes("O", 3),
                N=paired_themes("N", 3),
                users=len(set(k for k, t in links)),
                links=len(links),
                co_shared=int(
                    any(items[y, a]["subject"] == "C" == items[y, b]["subject"] for a, b in links)
                ),
                references=",".join(f"{q}←{other}" for q, other in links) or "-",
            )
        )
    save(out / "longitudinal.csv", peryear)
    save(out / "scan.csv", [scan_test(code_years, k) for k in (4, 6)])
    # Joint sensitivity to searching both choices of the minimum window.
    # Use rational arithmetic for every possible maximum absolute contrast.
    cuts = (4, 6)
    group = Counter()
    n = len(code_years)
    s = sum(code_years)
    options = {
        (x, j): Fraction(abs(x * n - j * s), j * (n - j))
        for j in range(4, n - 3)
        for x in range(s + 1)
    }
    for ids in combinations(range(n), s):
        ds = [options[sum(x < j for x in ids), j] for j in range(4, n - 3)]
        group[max(ds), max(ds[2:-2])] += 1
    freq = [Counter(), Counter()]
    for ks, v in group.items():
        for j, k in enumerate(ks):
            freq[j][k] += v
    tail = [{z: sum(v for t, v in f.items() if t >= z) for z in f} for f in freq]

    def best(Z):
        return min(tail[i][z] for i, z in enumerate(Z))

    threshold = best([scan([i for i, x in enumerate(code_years) if x], n, k) for k in cuts])
    count = sum(v for z, v in group.items() if best(z) <= threshold)
    save(
        out / "scan_joint.csv",
        [
            dict(
                choices="4,6",
                observed_min_tail=threshold,
                extreme=count,
                total=sum(group.values()),
                rate=count / sum(group.values()),
            )
        ],
    )
    pairs = []
    for s in "DCO":
        pairs_by_year = [tuple(sorted(n[:2] for n in r[s].split())) for r in peryear]
        counts = Counter(a for pair in pairs_by_year for a in pair)
        allowance = sum(a == b for a, b in pairs_by_year)
        p = distinct_probability(tuple(sorted(counts.values())), allowance)
        pairs.append(
            dict(
                subject=s,
                distinct=sum(a != b for a, b in pairs_by_year),
                chapter_counts=" ".join(f"{k}={v}" for k, v in sorted(counts.items())),
                observed_tail=float(p),
                exact=str(p),
            )
        )
    save(out / "long_pairs.csv", pairs)
    chapter = []
    grid = []
    for ch, title in CHAPTER.items():

        def year_count(y, form):
            return sum(
                r["main"][:2] == ch and int(r["year"]) == y and r["form"] == form for r in rows
            )

        S = [year_count(y, "S") for y in YEARS]
        L = [year_count(y, "L") for y in YEARS]
        # Restrict to tasks belonging to a question of the same subject. 2018-42
        # is a DS question with one network subtask. It does not inflate the N stratum.
        U = [
            sum(
                int(r["year"]) == y and items[key(r)]["subject"] == ch[0] and r["tag"][:2] == ch
                for r in tasks
            )
            for y in YEARS
        ]
        valid = [j for j, y in enumerate(YEARS) if (ch[0], y) != ("N", 2009)]
        chapter.append(
            dict(
                code=ch,
                chapter=title,
                mc=sum(S),
                mc_years=sum(bool(n) for n in S),
                long=sum(L),
                long_years=sum(bool(n) for n in L),
                either_form_years=sum(a + b > 0 for a, b in zip(S, L)),
                tasks=sum(U),
                task_years=sum(bool(n) for n in U),
                valid=len(valid),
                both=sum(S[j] > 0 and U[j] > 0 for j in valid),
                mc_only=sum(S[j] > 0 and U[j] == 0 for j in valid),
                tasks_only=sum(S[j] == 0 and U[j] > 0 for j in valid),
                none=sum(S[j] == 0 and U[j] == 0 for j in valid),
            )
        )
        for j, y in enumerate(YEARS):
            grid.append(
                dict(
                    year=y, code=ch, title=title, mc=S[j], long=L[j], tasks=U[j] if j in valid else ""
                )
            )
    save(out / "chapters.csv", chapter)
    save(out / "chapter_year.csv", grid)
    # All fine themes in each within-subject sequence position. Descriptive, full corpus only.
    pos = []
    for g, k in GROUPS.items():
        for j in range(1, k + 1 + (g == "CS")):
            a = [r for r in rows if r["subject"] + r["form"] == g and int(r["position"]) == j]
            ct = Counter(r["main"] for r in a)
            for t, v in sorted(ct.items(), key=lambda x: (-x[1], x[0])):
                pos.append(
                    dict(
                        group=g,
                        position=j,
                        topic=t,
                        count=v,
                        available=len(a),
                        years=",".join(r["year"] for r in a if r["main"] == t),
                    )
                )
    save(out / "sequence.csv", pos)
    freq = load(out / "agreement.csv")
    f = [r for r in freq if r["group"] in GROUPS and r["level"] == "topic"]
    expected = sum(int(r["n"]) * float(r["expected"]) for r in f) / len(rows)
    observed = 1 - sum(int(r["diff"]) for r in f) / len(rows)
    save(
        out / "conditional_agreement.csv",
        [
            dict(
                n=len(rows),
                observed=observed,
                expected=expected,
                kappa=(observed - expected) / (1 - expected),
            )
        ],
    )


def logistic_fit(X, y, penalty=2.0):
    """L2 penalty on standardized slopes. Every training row predates the target."""
    center = X.mean(axis=0)
    scale = X.std(axis=0)
    scale[scale < 1e-8] = 1
    Z = np.column_stack((np.ones(len(X)), (X - center) / scale))

    def objective(b):
        z = Z @ b
        return (
            np.logaddexp(0, z).sum() - y @ z + 0.5 * penalty * (b[1:] @ b[1:]),
            Z.T @ (expit(z) - y) + penalty * np.r_[0, b[1:]],
        )

    fit = minimize(
        objective,
        np.zeros(Z.shape[1]),
        method="L-BFGS-B",
        jac=True,
        options=dict(maxiter=500, ftol=1e-12),
    )
    if not fit.success:
        raise ArithmeticError(fit.message)
    return lambda F: expit(np.column_stack((np.ones(len(F)), (F - center) / scale)) @ fit.x)


def features(d, year, cap=None):
    """One row per available threshold. A cap of 3 is used in a separate sensitivity fit."""
    result = []
    X = []
    target = []
    base = []
    for g, k in GROUPS.items():
        ts = sorted(t for t in TOPIC if t[0] == g[0])
        other = g[0] + ("S" if g[1] == "L" else "L")
        h = [Counter(z for z, u in d[a][g]) for a in range(2009, year)]
        alt = [Counter(z for z, u in d[a][other]) for a in range(2009, year)]
        actual = Counter(z for z, u in d.get(year, {}).get(g, []))
        ct = np.array([[r[t] for t in ts] for r in h])
        n = len(h)
        for i, t in enumerate(ts):
            for j in range(1, min(cap or k, k) + 1):
                z = (ct[:, i] >= j).astype(float)
                p = z.mean()
                cross = mean(int(x[t] > 0) for x in alt)
                r0 = (ct >= j).mean()
                ch = [i2 for i2, u in enumerate(ts) if u[:2] == t[:2]]
                chapter = (ct[:, ch].sum(axis=1) > 0).mean()
                gap = next((l for l, v in enumerate(z[::-1]) if v), n)
                # Coefficients are common across all subjects and thresholds.
                X.append(
                    [
                        p,
                        p**2,
                        np.log((z.sum() + 0.5) / (n - z.sum() + 0.5)),
                        r0,
                        chapter,
                        z[-1],
                        z[-2],
                        z[-3:].mean() - p,
                        min(gap, 6),
                        n,
                        cross,
                        int(alt[-1][t] > 0),
                        int(g[1] == "S"),
                        j,
                    ]
                )
                result.append((g, t, j))
                target.append(int(actual[t] >= j))
                base.append([p, r0, (n * p + 4 * r0) / (n + 4)])
    return result, np.array(X), np.array(target), np.array(base)


def explorations(d, out):
    """Secondary only. Fixed extrapolation choices, not a redefinition of the primary endpoint."""
    folds = []
    rows = []
    feat = {y: features(d, y) for y in range(2012, 2028)}
    short = {y: features(d, y, 3) for y in range(2012, 2028)}
    for y in range(2015, 2028):
        past = [feat[a] for a in range(2012, y)]
        current, F, target, base = feat[y]
        train_X = np.vstack([v[1] for v in past])
        train_y = np.concatenate([v[2] for v in past])
        ridge = logistic_fit(train_X, train_y)(F)
        seen = defaultdict(lambda: 1.0)
        for i, (g, t, j) in enumerate(current):
            ridge[i] = seen[g, t] = min(seen[g, t], ridge[i])
        limited = [short[a] for a in range(2012, y)]
        lx = np.vstack([v[1] for v in limited])
        ly = np.concatenate([v[2] for v in limited])
        small = logistic_fit(lx, ly)(short[y][1])
        by_key = {z: v for z, v in zip(short[y][0], small)}
        r3 = np.array([by_key.get(z, 0.0) for z in current])
        prior = defaultdict(lambda: 1.0)
        for i, (g, t, j) in enumerate(current):
            r3[i] = prior[g, t] = min(prior[g, t], r3[i])
        pc = {"full": base[:, 0], "shrink4": base[:, 2], "ridge": ridge, "ridge3": r3}
        present = np.array([j == 1 for g, t, j in current])
        truth = {x for x, z in zip(current, target) if z}
        if y < 2027:
            folds.append(dict(year=y, method="zero", hits="", brier=float(target[present].mean())))
        for name, p in pc.items():
            picks = []
            for g, k in GROUPS.items():
                rank = sorted(
                    (-round(float(prob), 12), j, t) for (g1, t, j), prob in zip(current, p) if g1 == g
                )
                picks += [(g, t, j) for sc, j, t in rank[:k]]
            assert len(picks) == 47
            if y < 2027:
                folds.append(
                    dict(
                        year=y,
                        method=name,
                        hits=len(set(picks) & truth),
                        brier=round(float(np.mean((p[present] - target[present]) ** 2)), 10),
                    )
                )
            for (g, t, j), v, l in zip(current, p, target):
                if j == 1 or (g, t, j) in picks:
                    rows.append(
                        dict(
                            year=y,
                            method=name,
                            group=g,
                            topic=t,
                            repeat=j,
                            score=round(v, 10),
                            picked=int((g, t, j) in picks),
                            actual=l if y < 2027 else "",
                        )
                    )
        if y < 2027:
            # Tie sensitivity using the complete set of possible j for original frequency.
            for m in ("full", "mix"):
                orig = 0
                rev = 0
                ties = 0
                for g, k in GROUPS.items():
                    topics = sorted(t for t in TOPIC if t[0] == g[0])
                    actual = Counter(t for t, _ in d[y][g])
                    h = [Counter(z for z, a in d[Y][g]) for Y in range(2009, y)]
                    margin = scores(np.array([[c[t] for t in topics] for c in h]), k)[m]
                    rank = sorted(
                        (-round(float(v), 12), j, i)
                        for i, row in enumerate(margin)
                        for j, v in enumerate(row)
                    )
                    ties += int(rank[k - 1][:2] == rank[k][:2])
                    orig += sum(actual[topics[i]] > j for _, j, i in rank[:k])
                    rev += sum(
                        actual[topics[i]] > j
                        for _, j, i in sorted(rank, key=lambda a: (a[0], a[1], -a[2]))[:k]
                    )
                yield dict(year=y, method=m, tied_cutoffs=ties, base=orig, reversed=rev)
    save(out / "extra_models.csv", folds)
    save(out / "extra_events.csv", rows)
    save(
        out / "extra_summary.csv",
        [
            dict(
                method=m,
                n=len(a),
                hits=mean(r["hits"] for r in a) if m != "zero" else "",
                brier=mean(r["brier"] for r in a),
            )
            for m in ["zero", "full", "shrink4", "ridge", "ridge3"]
            for a in [[r for r in folds if r["method"] == m]]
        ],
    )


def position_uncertainty(d, out):
    from scipy.optimize import linear_sum_assignment

    picks = load(out / "picks.csv")
    intervals = []
    for y in range(2015, 2027):
        for g, k in GROUPS.items():
            truth = [t for t, _ in d[y][g]]
            for m in ["mix", "full"]:
                offered = [
                    r["topic"]
                    for r in picks
                    if r["year"] == str(y) and r["method"] == m and r["group"] == g
                ]
                A = np.array(
                    [
                        [
                            sum(j < len(d[z][g]) and d[z][g][j][0] == t for z in range(2009, y))
                            for j in range(k)
                        ]
                        for t in offered
                    ]
                )
                B = np.array([[int(t == x) for x in truth] for t in offered])
                # Secondary objective uses realized labels ONLY to bound the diagnostic,
                # never for model predictions, tie breaking, or selection.
                lo = B[linear_sum_assignment(-A * (k + 1) + B)].sum()
                hi = B[linear_sum_assignment(-A * (k + 1) - B)].sum()
                mid = int(np.trace(B))
                assert lo <= mid <= hi
                intervals.append(
                    dict(year=y, group=g, method=m, minimum=lo, observed=mid, maximum=hi)
                )
    save(out / "assignment_bounds.csv", intervals)


def main(out):
    rows = load(DATA / "items.csv")
    structural(out, rows)
    position_uncertainty(observations(rows), out)
    save(out / "ties.csv", list(explorations(observations(rows), out)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT)
    main(ap.parse_args().out)
