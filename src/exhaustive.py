# CS-251 T7 0/1 Knapsack
# Owner: Abdul Moiz
# Purpose: exhaustive search (exact, small n only).
"""Exhaustive search: try every subset of items, keep the best one that fits.

The search walks a binary decision tree. At depth i it decides item i:
first "take it", then "leave it". Each of the 2^n leaves is one subset.
At a leaf, the subset is kept if it fits and beats the best value so far.

No pruning is done on purpose, so every subset really is examined.
Tie rule: the first best subset found (in take-before-leave order) is kept.
"""
from __future__ import annotations

import sys
from typing import List

from knapsack_io import Instance, Result, make_result

MAX_N = 30   # 2^30 subsets is already far beyond a reasonable run time


def solve(inst: Instance) -> Result:
    n = inst.n
    if n > MAX_N:
        raise ValueError(f"exhaustive search refuses n > {MAX_N} (got {n})")
    w, v, cap = inst.weights, inst.values, inst.capacity

    best_value = -1
    best_set: List[int] = []
    current: List[int] = []          # items taken on the current path

    # Recursion depth is n + 1, which is small because n <= MAX_N.
    sys.setrecursionlimit(max(1000, n + 100))

    def explore(i: int, weight: int, value: int) -> None:
        nonlocal best_value, best_set
        if i == n:                                   # leaf: one complete subset
            if weight <= cap and value > best_value:
                best_value = value
                best_set = current.copy()
            return
        current.append(i)                            # branch 1: take item i
        explore(i + 1, weight + w[i], value + v[i])
        current.pop()
        explore(i + 1, weight, value)                # branch 2: leave item i

    explore(0, 0, 0)
    return make_result("exhaustive", inst, best_set)
