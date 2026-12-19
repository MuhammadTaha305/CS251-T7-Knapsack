# CS-251 T7 0/1 Knapsack
# Purpose: compare the main experiment run with the repeat on a second laptop.
"""Check which results carry over from one machine to another.

  python src/compare_runs.py        compares data/raw with data/replication_windows

Two different things are checked:
  1. Answers (values, gaps, feasibility) must be IDENTICAL on both machines:
     the seeds are fixed and the algorithms are deterministic.
  2. Runtimes differ by a constant factor, but the growth ratios (how much
     slower when n or W is scaled up) should be close on both machines.

Writes results/tables/replication.csv.
"""
from __future__ import annotations

import argparse
import os
import sys

from plots import median_runtimes, read_csv, write_csv

# (label, algorithm, file, smaller setting, larger setting, ratio predicted by theory)
# A setting is (n, W); W is None in the small-n experiment, where it varies per instance.
GROWTH = [
    ("Exhaustive, n 18 to 20", "exhaustive", "exhaustive_n.csv", (18, None), (20, None), 4.0),
    ("Exhaustive, n 20 to 22", "exhaustive", "exhaustive_n.csv", (20, None), (22, None), 4.0),
    ("DP, n 500 to 1000 (W = 10000)", "dp", "grid.csv", (500, 10000), (1000, 10000), 2.0),
    ("DP, W 1000 to 5000 (n = 1000)", "dp", "grid.csv", (1000, 1000), (1000, 5000), 5.0),
    ("DP, W 5000 to 10000 (n = 1000)", "dp", "grid.csv", (1000, 5000), (1000, 10000), 2.0),
    ("Greedy, W 1000 to 10000 (n = 1000)", "greedy", "grid.csv", (1000, 1000), (1000, 10000), 1.0),
]


def answers(folder: str) -> dict:
    """Every computed answer, keyed by setting, without the timings."""
    out = {}
    for name in ("exhaustive_n.csv", "grid.csv"):
        for r in read_csv(os.path.join(folder, name)):
            if r["status"] == "ok":
                out[(name, r["algorithm"], r["n"], r["W"], r["seed"], r["repeat"])] = (r["value"], r["weight"])
    for r in read_csv(os.path.join(folder, "quality.csv")):
        out[("quality.csv", r["family"], r["n"], r["seed"])] = (r["dp_value"], r["greedy_value"])
    for r in read_csv(os.path.join(folder, "correctness.csv")):
        out[("correctness.csv", r["case"])] = tuple(r.values())
    return out


def median_of(folder: str, name: str, algo: str, setting) -> float:
    n, W = setting
    med = median_runtimes(read_csv(os.path.join(folder, name)), by_w=W is not None)
    return next(m for (a, nn, w), (m, _, _) in med.items()
                if a == algo and nn == n and (W is None or int(w) == W))


def main() -> None:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = argparse.ArgumentParser(description="Compare two experiment runs.")
    p.add_argument("--first", default=os.path.join(root, "data", "raw"))
    p.add_argument("--second", default=os.path.join(root, "data", "replication_windows"))
    p.add_argument("--out", default=os.path.join(root, "results", "tables", "replication.csv"))
    a = p.parse_args()

    one, two = answers(a.first), answers(a.second)
    different = [k for k in one.keys() | two.keys() if one.get(k) != two.get(k)]
    print(f"answers compared: {len(one.keys() | two.keys())}, different: {len(different)}")

    rows = []
    print(f"{'growth ratio':<38}{'theory':>8}{'first':>8}{'second':>8}")
    for label, algo, name, small, large, theory in GROWTH:
        r1, r2 = (median_of(f, name, algo, large) / median_of(f, name, algo, small) for f in (a.first, a.second))
        rows.append(dict(change=label, theory=f"{theory:.2f}", first_run=f"{r1:.2f}", second_run=f"{r2:.2f}"))
        print(f"{label:<38}{theory:>8.2f}{r1:>8.2f}{r2:>8.2f}")
    write_csv(a.out, ["change", "theory", "first_run", "second_run"], rows)
    print(f"saved to {a.out}")
    if different:
        sys.exit(f"answers differ, for example at {different[:3]}")


if __name__ == "__main__":
    main()
