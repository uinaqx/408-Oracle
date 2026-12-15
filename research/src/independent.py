"""Independent audit of the year-by-year topic count overlaps, standard library only.
Usage: python replicate.py questions.csv topics.tsv > audit.csv
"""

import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb, fsum

# (subject, is_multiple_choice) -> target question count per year
QUOTAS = {
    (s, mc): k
    for s, n, m in zip("DCON", [11, 11, 10, 8], [2, 2, 2, 1])
    for mc, k in [(True, n), (False, m)]
}
METHODS = ("full", "recent", "decay", "conditional", "mix", "avoid")


def load(questions, codebook):
    codes = defaultdict(set)
    with open(codebook, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            code = row["code"].strip()
            if code in codes[code[0]]:
                raise ValueError(f"duplicate code {code}")
            codes[code[0]].add(code)
    if "C25" not in codes["C"]:
        raise ValueError("Missing historical C25 in topic dictionary")
    seen, data = set(), defaultdict(Counter)
    with open(questions, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            year, q = int(row["year"]), int(row["q"])
            subject, topic = row["subject"].strip(), row["main"].strip()
            if (year, q) in seen or topic not in codes[subject]:
                raise ValueError(f"Invalid or repeated item: {year}-{q}, {subject}, {topic}")
            seen.add((year, q))
            data[year, (subject, q <= 40)][topic] += 1
    if seen != {(year, q) for year in range(2009, 2027) for q in range(1, 48)}:
        raise ValueError("Expected exactly 2009-2026 x questions 1-47")
    for year in range(2009, 2027):
        for group, k in QUOTAS.items():
            delta = {("D", True): -1, ("C", True): 1}.get(group, 0) if year == 2009 else 0
            if sum(data[year, group].values()) != k + delta:
                raise ValueError(f"Unexpected allocation: {year}, {group}")
    return codes, data


def tickets(counts):
    # Each extra copy of a topic gets a unique occurrence number.
    return {(j, code) for code, n in counts.items() for j in range(1, n + 1)}


def forecast(history, codes, k):
    """No target labels accepted here. Return sets for exact one-to-one overlap."""
    ranks = {name: [] for name in METHODS}
    n = len(history)
    weights = [2 ** ((i + 1 - n) / 4) for i in range(n)]
    for code in codes:
        counts = [year[code] for year in history]
        next_counts = [b for a, b in zip(counts, counts[1:]) if bool(a) == bool(counts[-1])]
        for j in range(1, k + 1):
            freq = sum(x >= j for x in counts) / n
            recent = sum(x >= j for x in counts[-5:]) / 5
            decay = fsum(w for w, x in zip(weights, counts) if x >= j) / fsum(weights)
            cond = (sum(x >= j for x in next_counts) + 6 * freq) / (len(next_counts) + 6)
            mix = fsum((freq, decay, cond)) / 3
            avoid = freq / (2 if counts[-1] else 1)
            for key, score in zip(METHODS, (freq, recent, decay, cond, mix, avoid)):
                ranks[key].append((-round(score, 12), j, code))
    result = {key: {(j, code) for _, j, code in sorted(items)[:k]} for key, items in ranks.items()}
    result["last"] = tickets(history[-1])
    for selected in result.values():
        if len(selected) != k or any(j > 1 and (j - 1, c) not in selected for j, c in selected):
            raise ValueError("Invalid multiplicity allocation")
    return result


def random_overlap(actual, t, k):
    """Binomial marginal for each actual topic, using integer path counts."""
    hits = sum(
        comb(k, j) * (t - 1) ** (k - j) * sum(min(j, m) for m in actual.values())
        for j in range(1, k + 1)
    )
    return Fraction(hits, t**k)


def report(questions, codebook):
    codes, data = load(questions, codebook)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("year", *METHODS, "last", "uniform"))
    for year in range(2015, 2027):
        hit = Counter()
        expected = Fraction()
        for group, k in QUOTAS.items():
            labels = codes[group[0]]
            history = [data[y, group] for y in range(2009, year)]
            pred = forecast(history, labels, k)
            actual = data[year, group]
            observed = tickets(actual)
            for method, choices in pred.items():
                hit[method] += len(choices & observed)
            expected += random_overlap(actual, len(labels), k)
        out.writerow((year, *(hit[m] for m in METHODS), hit["last"], float(expected)))


if __name__ == "__main__":
    report(*sys.argv[1:])
