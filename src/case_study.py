# CS-251 T7 0/1 Knapsack
# Owner: Maier Ali
# Purpose: run and validate the flood-relief budget case study.
"""Flood-relief packages under a budget.

Input: an instance file where
  weight = package cost in units of PKR 500 (so a PKR 500,000 budget is W = 1000)
  value  = priority score from 1 to 100 (from the group's written rubric)
  label  = package name

  python src/case_study.py --input data/case_study/packages.txt

What it does
  1. Solves with DP (the exact answer) and greedy.
  2. Validates DP against exhaustive search on the first 20 packages
     (exhaustive is too slow on all ~30), and on the full set if n <= 20.
  3. Checks every answer stays within budget and its totals add up.
  4. Prints and saves a report: what to buy, cost in PKR, leftover budget,
     and what greedy would have bought instead.
"""
from __future__ import annotations

import argparse
import os

import dp
import exhaustive
import greedy
from knapsack_io import Instance, is_feasible, read_instance

VALIDATION_LIMIT = 20


def subset(inst: Instance, k: int) -> Instance:
    return Instance(inst.weights[:k], inst.values[:k], inst.capacity,
                    inst.labels[:k] if inst.labels else [], name=f"{inst.name} (first {k})")


def describe(inst: Instance, res, unit: int) -> list:
    lines = []
    for i in res.items:
        name = inst.labels[i] if inst.labels else f"item {i}"
        lines.append(f"    {name:<40} PKR {inst.weights[i] * unit:>10,}   priority {inst.values[i]:>3}")
    lines.append(f"    {'TOTAL':<40} PKR {res.total_weight * unit:>10,}   priority {res.total_value:>3}")
    lines.append(f"    leftover budget: PKR {(inst.capacity - res.total_weight) * unit:,}")
    return lines


def main() -> None:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = argparse.ArgumentParser(description="Run the relief-budget case study.")
    p.add_argument("--input", required=True)
    p.add_argument("--unit", type=int, default=500, help="PKR per cost unit (default 500)")
    p.add_argument("--out", default=os.path.join(root, "data", "case_study", "output.txt"))
    a = p.parse_args()

    inst = read_instance(a.input)
    best = dp.solve(inst)
    quick = greedy.solve(inst)

    report = [f"Case study: {a.input}",
              f"packages: {inst.n}, budget: PKR {inst.capacity * a.unit:,} (W = {inst.capacity})", ""]

    # Validation
    k = min(inst.n, VALIDATION_LIMIT)
    small = subset(inst, k)
    ex_small, dp_small = exhaustive.solve(small), dp.solve(small)
    checks = [
        (f"DP equals exhaustive on the first {k} packages", ex_small.total_value == dp_small.total_value),
        ("DP answer within budget and totals correct", is_feasible(inst, best)),
        ("Greedy answer within budget and totals correct", is_feasible(inst, quick)),
        ("Greedy does not beat DP", quick.total_value <= best.total_value),
    ]
    if inst.n <= VALIDATION_LIMIT:
        checks.append(("DP equals exhaustive on all packages",
                       exhaustive.solve(inst).total_value == best.total_value))
    report.append("Validation:")
    report += [f"    [{'PASS' if ok else 'FAIL'}] {text}" for text, ok in checks]
    report.append("")

    report.append("Optimal purchase (dynamic programming):")
    report += describe(inst, best, a.unit)
    report.append("")
    report.append("Greedy purchase (value per rupee):")
    report += describe(inst, quick, a.unit)
    gap = 0.0 if best.total_value == 0 else 100 * (best.total_value - quick.total_value) / best.total_value
    report.append(f"    greedy is {gap:.2f}% below the optimum in total priority")
    only_dp = [inst.labels[i] if inst.labels else str(i) for i in best.items if i not in quick.items]
    only_g = [inst.labels[i] if inst.labels else str(i) for i in quick.items if i not in best.items]
    report.append(f"    bought only in the optimal plan: {', '.join(only_dp) or '(none)'}")
    report.append(f"    bought only in the greedy plan : {', '.join(only_g) or '(none)'}")

    text = "\n".join(report)
    print(text)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(f"\nsaved to {a.out}")


if __name__ == "__main__":
    main()
