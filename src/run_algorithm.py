# CS-251 T7 0/1 Knapsack
# Owner: Maier Ali
# Purpose: command-line interface in the brief's standard form.
"""Run one algorithm on one input file.

  python src/run_algorithm.py --algorithm dp --input tests/cases/greedy_fails.txt
  python src/run_algorithm.py --algorithm exhaustive --input FILE --memory

Prints the algorithm, input size, chosen items, totals and runtime.
With --memory it also reports peak memory (measured in a second, separate
run so that memory tracking does not slow down the timed run).
"""
from __future__ import annotations

import argparse
import sys
import time
import tracemalloc

import dp
import exhaustive
import greedy
from knapsack_io import is_feasible, read_instance

SOLVERS = {"exhaustive": exhaustive.solve, "dp": dp.solve, "greedy": greedy.solve}


def main() -> None:
    p = argparse.ArgumentParser(description="0/1 knapsack: run one algorithm on one input file.")
    p.add_argument("--algorithm", choices=sorted(SOLVERS), required=True)
    p.add_argument("--input", required=True, help="instance file (see knapsack_io.py for the format)")
    p.add_argument("--memory", action="store_true", help="also measure peak memory")
    a = p.parse_args()

    try:
        inst = read_instance(a.input)
    except (OSError, ValueError) as e:
        sys.exit(f"error: cannot read the instance: {e}")
    solve = SOLVERS[a.algorithm]

    start = time.perf_counter_ns()
    try:
        res = solve(inst)
    except ValueError as e:                       # e.g. exhaustive search refuses n > 30
        sys.exit(f"error: {e}")
    elapsed_ns = time.perf_counter_ns() - start

    kind = "heuristic, may be below the optimum" if a.algorithm == "greedy" else "exact"
    print(f"algorithm     : {a.algorithm} ({kind})")
    print(f"input         : {a.input} (n = {inst.n}, W = {inst.capacity})")
    names = [inst.labels[i] or str(i) for i in res.items] if inst.labels else [str(i) for i in res.items]
    print(f"chosen items  : {', '.join(names) if names else '(none)'}")
    print(f"total value   : {res.total_value}")
    print(f"total weight  : {res.total_weight} / {inst.capacity}")
    print(f"feasible      : {is_feasible(inst, res)}")
    print(f"runtime       : {elapsed_ns / 1e6:.3f} ms")

    if a.memory:
        tracemalloc.start()
        solve(inst)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        print(f"peak memory   : {peak / 1024:.1f} KiB")


if __name__ == "__main__":
    main()
