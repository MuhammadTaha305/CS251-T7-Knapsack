# CS-251 T7 0/1 Knapsack
# Owner: Maier Ali
# Purpose: dynamic programming with traceback (exact).
"""Dynamic programming over items and capacities.

table[i][c] = best total value using only the first i items (items 0..i-1)
              with a capacity of c.

Row 0 is all zeros (no items -> value 0). For item i-1 with weight wt and
value val, each cell picks the better of two choices:
    leave it:  table[i-1][c]
    take it:   table[i-1][c - wt] + val      (only when wt <= c)

The answer is table[n][W]. To recover the items, walk back from row n:
if table[i][c] differs from table[i-1][c], item i-1 must have been taken,
so record it and reduce c by its weight.

Each row is an array('q') of 64-bit integers, so a cell costs 8 bytes
instead of a full Python int object.
"""
from __future__ import annotations

from array import array
from typing import List

from knapsack_io import Instance, Result, make_result


def build_table(inst: Instance) -> List[array]:
    n, cap = inst.n, inst.capacity
    table = [array("q", [0]) * (cap + 1)]            # row 0: no items
    for i in range(1, n + 1):
        wt, val = inst.weights[i - 1], inst.values[i - 1]
        prev = table[i - 1]
        cur = array("q", prev)                        # start as "leave it" for every c
        for c in range(wt, cap + 1):                  # "take it" is only possible when wt <= c
            take = prev[c - wt] + val
            if take > cur[c]:
                cur[c] = take
        table.append(cur)
    return table


def traceback(inst: Instance, table: List[array]) -> List[int]:
    chosen = []
    c = inst.capacity
    for i in range(inst.n, 0, -1):
        if table[i][c] != table[i - 1][c]:            # value changed, so item i-1 was taken
            chosen.append(i - 1)
            c -= inst.weights[i - 1]
    return chosen


def solve(inst: Instance) -> Result:
    table = build_table(inst)
    return make_result("dp", inst, traceback(inst, table))
