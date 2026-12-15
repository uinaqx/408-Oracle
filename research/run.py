#!/usr/bin/env python3
"""Recompute the frozen retrospective analysis without overwriting the published outputs."""

import os
import sys
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(FOLDER / "src"))
import argparse
import hashlib
import math
import subprocess
import tempfile
from pathlib import Path

import assemble
import diagnostics
import exploration
import forecast
import register
from common import DATA, OUT, R, load


def compare(new, expected):
    if not expected.is_file():
        raise FileNotFoundError(expected)
    if new.read_bytes() == expected.read_bytes():
        return
    if new.suffix not in [".csv", ".tsv"]:
        raise ValueError(f"Changed content in {expected.name}")
    left = load(new)
    right = load(expected)
    if len(left) != len(right):
        raise ValueError(f"Row counts differ in {expected.name}")
    for i, (a, b) in enumerate(zip(left, right), 2):
        if a.keys() != b.keys():
            raise ValueError(f"Headers differ in {expected.name}")
        for k, v in a.items():
            if v == b[k]:
                continue
            if k not in {
                "score",
                "brier",
                "fine",
                "mean",
                "rate",
                "mean_pred",
                "low",
                "high",
                "uniform",
                "proportion",
                "overlap",
                "y_pt",
            }:
                raise ValueError(f"{expected.name} row {i} column {k} differs: {v} != {b[k]}")
            if not math.isclose(float(v), float(b[k]), rel_tol=1e-8, abs_tol=1e-9):
                raise ValueError(f"{expected.name} row {i} column {k} differs beyond tolerance")


def run(temp, pdf=None, verify=False):
    temp.mkdir(parents=True, exist_ok=True)
    data = temp / "data"
    res = temp / "results"
    data.mkdir(exist_ok=True)
    res.mkdir(exist_ok=True)
    for row in (R / "design.sha256").read_text().splitlines():
        sha, filename = row.split()
        path = R.parent / filename
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha, filename
    if pdf is not None:
        import extract

        with tempfile.TemporaryDirectory() as private:
            path = Path(private)
            records, pages = extract.extract(pdf)
            extract.write(records, pages, path)
            compare(path / "boundaries.csv", DATA / "boundaries.csv")
        print("PDF digest, two extraction paths, mark fields and page coordinates match.")
    assemble.main(data, res)
    compare(data / "items.csv", DATA / "items.csv")
    compare(data / "tasks.csv", DATA / "tasks.csv")
    forecast.main(res)
    exploration.main(res)
    register.freeze(res)
    diagnostics.main(res)
    p = subprocess.run(
        [
            sys.executable,
            str(R / "src" / "independent.py"),
            str(data / "items.csv"),
            str(DATA / "topics.tsv"),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    (res / "replication.csv").write_text(p.stdout, encoding="utf-8")
    official = {(r["year"], r["method"]): float(r["fine"]) for r in load(res / "folds.csv")}
    err = [
        abs(official[z["year"], k] - float(v))
        for z in load(res / "replication.csv")
        for k, v in z.items()
        if k != "year"
    ]
    assert len(err) == 96 and max(err) < 1e-9
    print(f"Independent 12×8 replication matched. Largest absolute difference: {max(err):.3g}")
    if verify:
        for p in sorted(res.iterdir()):
            compare(p, OUT / p.name)
        existing = {p.name for p in OUT.iterdir() if p.suffix in (".csv", ".sha256")}
        generated = {p.name for p in res.iterdir()}
        assert existing == generated, (existing - generated, generated - existing)
        print("All published result files match recomputation.")
        subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(R / "tests"), "-v"], check=True
        )


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument(
        "--verify", action="store_true", help="compare regenerated tables and execute tests"
    )
    arg.add_argument(
        "--pdf",
        type=Path,
        help="optionally re-extract all page coordinates from the original compilation",
    )
    arg.add_argument("--out", type=Path, help="save the regenerated tables to a NEW folder")
    opt = arg.parse_args()
    if opt.out:
        if opt.out.exists():
            arg.error("--out must point to a new directory.")
        run(opt.out, opt.pdf, opt.verify)
    else:
        with tempfile.TemporaryDirectory() as folder:
            run(Path(folder), opt.pdf, opt.verify)
