import copy
import itertools
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import mean

import exploration as e
import forecast as f
import numpy as np
import score2027 as score
from common import DATA, GROUPS, OUT, TOPIC, YEARS, key, load, save, unique


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = load(DATA / "items.csv")
        cls.d = f.observations(cls.items)

    def test_sample_and_boundaries(self):
        self.assertEqual(len(unique(self.items)), 846)
        self.assertEqual({key(r) for r in self.items}, set(itertools.product(YEARS, range(1, 48))))
        self.assertEqual(
            Counter(r["subject"] for r in self.items), Counter(D=233, C=235, O=216, N=162)
        )
        for y in YEARS:
            for g in GROUPS:
                plus = {("DS", 2009): -1, ("CS", 2009): 1}.get((g, y), 0)
                self.assertEqual(len(self.d[y][g]), GROUPS[g] + plus)
        self.assertEqual(sum(not r["points"] for r in self.items), 10)
        self.assertEqual(sum(int(r["points"]) for r in self.items if r["year"] == "2021"), 148)
        self.assertEqual(len(load(DATA / "tasks.csv")), 374)
        self.assertEqual(len(load(DATA / "contexts.tsv")), 126)
        self.assertEqual(sum(r["first"] != r["second"] for r in self.items), 15)

    def test_multiplicity_and_tie(self):
        self.assertEqual(f.overlap("AABC", "ABCC"), 3)
        self.assertEqual(f.overlap("AAAA", "ABCD"), 1)
        self.assertEqual(
            [z[0] for z in f.choose(np.full((3, 3), 0.5), ["Z", "A", "D"], 3)], ["A", "D", "Z"]
        )
        self.assertEqual(
            [(z[0], z[1]) for z in f.choose(np.array([[1, 0.7], [0.6, 0]]), ["A", "B"], 2)],
            [("A", 1), ("A", 2)],
        )

    def test_uniform_expectation_exhaustive(self):
        for T in range(1, 6):
            for K in range(1, 5):
                tail = f.bin_tail(K, 1 / T)
                for actual in itertools.combinations_with_replacement(range(T), K):
                    exact = mean(f.overlap(actual, s) for s in itertools.product(range(T), repeat=K))
                    analytic = sum(tail[:n].sum() for n in Counter(actual).values())
                    self.assertAlmostEqual(exact, analytic, places=10)

    def test_greedy_global_optimum_small(self):
        rng = np.random.default_rng(408)
        for T, K in itertools.product([2, 3, 4], [1, 2, 3, 4]):
            for _ in range(12):
                h = rng.multinomial(K, [1 / T] * T, 7)
                for typ, est in f.scores(h, K).items():
                    labels = list(range(T))
                    pick = f.choose(est, labels, K)
                    for i, j, _ in pick:
                        self.assertTrue(j == 1 or any(k == i and m == j - 1 for k, m, v in pick))

                    def val(ids):
                        return sum(est[t, :c].sum() for t, c in Counter(ids).items())

                    optimum = max(
                        val(ids) for ids in itertools.combinations_with_replacement(labels, K)
                    )
                    self.assertAlmostEqual(optimum, val([z[0] for z in pick]), places=10)

    def test_no_lookahead(self):
        # Do not evaluate mutated targets with different quotas; retain row structure.
        for y in range(2015, 2027):
            d2 = copy.deepcopy(self.d)
            for yr in range(y, 2027):
                for g in GROUPS:
                    t = min(t for t in TOPIC if t[0] == g[0])
                    d2[yr][g] = [(t, "解释")] * len(d2[yr][g])
            r = f.evaluate(self.d, [y])
            q = f.evaluate(d2, [y])
            self.assertEqual(r["picks"], q["picks"])
            self.assertEqual(
                [{k: v for k, v in a.items() if k != "actual"} for a in r["events"]],
                [{k: v for k, v in a.items() if k != "actual"} for a in q["events"]],
            )
            for cap in [None, 3]:
                t, X, _, B = e.features(self.d, y, cap)
                t2, X2, _, B2 = e.features(d2, y, cap)
                self.assertEqual(t, t2)
                np.testing.assert_equal(X, X2)
                np.testing.assert_equal(B, B2)

    def test_allocation_and_tv_identity(self):
        picks = load(OUT / "picks.csv")
        scores = load(OUT / "folds.csv")
        for r in scores:
            y, m = int(r["year"]), r["method"]
            if m == "uniform":
                continue
            pick = [p for p in picks if p["method"] == m and int(p["year"]) == y]
            self.assertEqual(Counter(p["group"] for p in pick), Counter(GROUPS))
            a = Counter((p["group"], p["topic"]) for p in pick)
            b = Counter((g, t) for g, rows in self.d[y].items() for t, z in rows)
            self.assertEqual(
                int(r["fine"]), 47 - sum(abs(a[k] - b[k]) for k in a.keys() | b.keys()) / 2
            )
            self.assertLessEqual(int(r["slot"]), int(r["fine"]))
            self.assertLessEqual(int(r["action"]), int(r["fine"]))
            self.assertLessEqual(int(r["fine"]), int(r["chapter"]))

    def test_permutation_and_matching(self):
        self.assertEqual(e.distinct_probability((2, 2)), Fraction(2, 3))
        self.assertEqual(e.distinct_probability((3, 1), 1), Fraction(1))
        self.assertEqual(e.distinct_probability((3, 1), 0), Fraction(0))
        self.assertEqual(e.distinct_probability((2, 2, 2)), Fraction(8, 15))
        self.assertEqual([int(r["at_least"]) for r in load(OUT / "scan.csv")], [4822, 3672])
        self.assertEqual(int(load(OUT / "scan_joint.csv")[0]["extreme"]), 4619)

    def test_2027_evaluation_and_blanks(self):
        with self.assertRaises(ValueError):
            score.read_actual(OUT / "actual_template.csv")
        rows = [
            dict(year=2027, q=r["q"], subject=r["group"][0], main=r["topic"], action=r["task"])
            for r in load(OUT / "paper2027.csv")
        ]
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "artificial_input.csv"
            save(p, rows)
            res = {r["method"]: r for r in score.score(p) if r["scope"] == "all"}
            self.assertEqual([res[m]["hits"] for m in ["paper", "mix", "full"]], [47, 44, 44])
            self.assertEqual(res["paper"]["position"], 47)
            rows[1]["q"] = "1"
            save(p, rows)
            with self.assertRaises(ValueError):
                score.read_actual(p)

    def test_frozen_aggregate(self):
        d = {r["method"]: r for r in load(OUT / "summary.csv")}
        self.assertEqual([int(d[m]["total"]) for m in ["full", "mix", "last"]], [284, 276, 221])
        self.assertEqual(
            sum(int(r["L"]) for r in load(OUT / "folds.csv") if r["method"] == "full"), 22
        )
        self.assertEqual(len(load(OUT / "events.csv")), 2160)
        self.assertEqual(len(load(OUT / "registered.csv")), 141)


if __name__ == "__main__":
    unittest.main()
