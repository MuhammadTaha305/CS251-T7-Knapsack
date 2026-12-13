# CS-251 T7 0/1 Knapsack
# Owner: Muhammad Taha
# Purpose: greedy heuristic by value/weight ratio (fast, not always optimal).
"""Greedy by value-to-weight ratio.

1. Sort items from highest to lowest value/weight ratio.
2. Go down the sorted list and take each item that still fits.

Ratios are compared exactly with cross-multiplication
(v_a * w_b versus v_b * w_a), so no floating-point rounding is involved.
Tie rule: equal ratio -> higher value first -> lower index first.

The answer is always feasible but can be far from optimal: a small item
with a great ratio can use up room that a larger, more valuable item needed.
"""
from __future__ import annotations

from functools import cmp_to_key
from typing import List

from knapsack_io import Instance, Result, make_result


def ratio_order(inst: Instance) -> List[int]:
    w, v = inst.weights, inst.values

    def compare(a: int, b: int) -> int:
        lhs, rhs = v[a] * w[b], v[b] * w[a]
        if lhs != rhs:
            return -1 if lhs > rhs else 1          # higher ratio first
        if v[a] != v[b]:
            return -1 if v[a] > v[b] else 1        # tie: higher value first
        return a - b                               # tie: lower index first

    return sorted(range(inst.n), key=cmp_to_key(compare))


def solve(inst: Instance) -> Result:
    remaining = inst.capacity
    chosen = []
    for i in ratio_order(inst):
        if inst.weights[i] <= remaining:
            chosen.append(i)
            remaining -= inst.weights[i]
    return make_result("greedy", inst, chosen)
