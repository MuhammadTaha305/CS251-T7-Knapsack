# CS-251 T7 0/1 Knapsack
# Owner: Muhammad Taha
# Purpose: experiment runner. Writes raw results as CSV, one row per run.
"""Run the controlled experiments from the proposal and save raw CSVs.

  python src/experiments.py --exp all            full run (slow: tens of minutes)
  python src/experiments.py --exp all --quick    smoke test (about a minute)
  python src/experiments.py --exp grid           one experiment only

Experiments
  correctness   1,000 random small instances: DP must equal exhaustive,
                every output must be feasible, greedy must not beat DP.
  exhaustive_n  all three algorithms at n = 5, 10, 15, 18, 20, 22
                (uncorrelated, R = 1000, W = half the total weight).
  grid          DP and greedy at n = 50..1000 x W = 1000, 5000, 10000
                (uncorrelated, R = W / 10).
  quality       greedy vs DP on all five families, n = 50..1000, W = 1000.
  memory        peak memory (tracemalloc) of each algorithm, in separate runs.

Measurement rules
  - Only the solve() call is timed: generation, file I/O and plotting are not.
  - time.perf_counter_ns, garbage collector paused during each timed call.
  - 5 instances per setting (seeds 0..4) x 5 timed runs each.
  - 60 s limit: a run that takes longer is marked over_limit, its remaining
    repeats and all larger sizes for that algorithm are skipped.
"""
from __future__ import annotations

import argparse
import csv
import gc
import os
import platform
import random
import sys
import time
import tracemalloc
from typing import Callable, Dict, List

import dp
import exhaustive
import greedy
from generator import FAMILIES, generate
from knapsack_io import Instance, is_feasible

SOLVERS: Dict[str, Callable] = {"exhaustive": exhaustive.solve, "dp": dp.solve, "greedy": greedy.solve}

FULL = dict(
    exh_sizes=[5, 10, 15, 18, 20, 22],
    dpg_sizes=[50, 100, 200, 500, 1000],
    capacities=[1000, 5000, 10000],
    instances=5,
    repeats=5,
    correctness_cases=1000,
)
QUICK = dict(
    exh_sizes=[5, 10, 15],
    dpg_sizes=[50, 100, 200],
    capacities=[1000, 5000],
    instances=1,
    repeats=2,
    correctness_cases=100,
)

RUN_FIELDS = ["experiment", "family", "algorithm", "n", "W", "R", "seed", "repeat",
              "runtime_ns", "value", "weight", "status"]


# ---------------------------------------------------------------- helpers

def timed(solve: Callable, inst: Instance):
    """Time one call of solve(inst) with the garbage collector paused."""
    gc_was_on = gc.isenabled()
    gc.disable()
    try:
        start = time.perf_counter_ns()
        res = solve(inst)
        elapsed = time.perf_counter_ns() - start
    finally:
        if gc_was_on:
            gc.enable()
    return res, elapsed


def peak_memory(solve: Callable, inst: Instance) -> int:
    """Peak bytes allocated during one call of solve(inst)."""
    gc.collect()
    tracemalloc.start()
    solve(inst)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak


class CsvOut:
    def __init__(self, path: str, fields: List[str]):
        self.f = open(path, "w", newline="", encoding="utf-8")
        self.w = csv.DictWriter(self.f, fieldnames=fields)
        self.w.writeheader()

    def row(self, **kw) -> None:
        self.w.writerow(kw)
        self.f.flush()

    def close(self) -> None:
        self.f.close()


def run_timing(out: CsvOut, exp: str, family: str, algo: str, inst: Instance,
               R: int, seed: int, repeats: int, limit_ns: int) -> bool:
    """Time `repeats` runs. Returns False if a run went over the limit."""
    for r in range(repeats):
        res, ns = timed(SOLVERS[algo], inst)
        over = ns > limit_ns
        out.row(experiment=exp, family=family, algorithm=algo, n=inst.n, W=inst.capacity,
                R=R, seed=seed, repeat=r, runtime_ns=ns, value=res.total_value,
                weight=res.total_weight, status="over_limit" if over else "ok")
        if over:
            return False
    return True


def skip_row(out: CsvOut, exp: str, family: str, algo: str, n: int, W, R: int, seed: int) -> None:
    out.row(experiment=exp, family=family, algorithm=algo, n=n, W=W, R=R, seed=seed,
            repeat="", runtime_ns="", value="", weight="", status="skipped")


# ------------------------------------------------------------ experiments

def exp_correctness(cfg, outdir: str) -> None:
    rng = random.Random(2026)
    out = CsvOut(os.path.join(outdir, "correctness.csv"),
                 ["case", "family", "n", "W", "exhaustive_value", "dp_value", "greedy_value",
                  "dp_matches_exhaustive", "all_feasible", "greedy_not_above_dp"])
    failures = 0
    for case in range(cfg["correctness_cases"]):
        n = rng.randint(0, 12)
        family = rng.choice(FAMILIES if n >= 2 else FAMILIES[:-1])
        R = rng.choice([5, 10, 50, 100])
        inst = generate(family, n, seed=case, R=R)
        ex, d, g = exhaustive.solve(inst), dp.solve(inst), greedy.solve(inst)
        match = ex.total_value == d.total_value
        feasible = all(is_feasible(inst, x) for x in (ex, d, g))
        not_above = g.total_value <= d.total_value
        failures += not (match and feasible and not_above)
        out.row(case=case, family=family, n=n, W=inst.capacity, exhaustive_value=ex.total_value,
                dp_value=d.total_value, greedy_value=g.total_value, dp_matches_exhaustive=match,
                all_feasible=feasible, greedy_not_above_dp=not_above)
    out.close()
    print(f"  correctness: {cfg['correctness_cases']} cases, {failures} failures")
    if failures:
        sys.exit("correctness check failed - fix before running timing experiments")


def exp_exhaustive_n(cfg, outdir: str, limit_ns: int) -> None:
    out = CsvOut(os.path.join(outdir, "exhaustive_n.csv"), RUN_FIELDS)
    R, family = 1000, "uncorrelated"
    stopped = set()
    for n in cfg["exh_sizes"]:
        for seed in range(cfg["instances"]):
            inst = generate(family, n, seed, R=R)
            for algo in ("exhaustive", "dp", "greedy"):
                if algo in stopped:
                    skip_row(out, "exhaustive_n", family, algo, n, inst.capacity, R, seed)
                    continue
                if not run_timing(out, "exhaustive_n", family, algo, inst, R, seed,
                                  cfg["repeats"], limit_ns):
                    stopped.add(algo)
        print(f"  exhaustive_n: n = {n} done")
    out.close()


def exp_grid(cfg, outdir: str, limit_ns: int) -> None:
    out = CsvOut(os.path.join(outdir, "grid.csv"), RUN_FIELDS)
    family = "uncorrelated"
    for W in cfg["capacities"]:
        R = max(10, W // 10)
        stopped = set()
        for n in cfg["dpg_sizes"]:
            for seed in range(cfg["instances"]):
                inst = generate(family, n, seed, R=R, capacity=W)
                for algo in ("dp", "greedy"):
                    if algo in stopped:
                        skip_row(out, "grid", family, algo, n, W, R, seed)
                        continue
                    if not run_timing(out, "grid", family, algo, inst, R, seed,
                                      cfg["repeats"], limit_ns):
                        stopped.add(algo)
            print(f"  grid: W = {W}, n = {n} done")
    out.close()


def exp_quality(cfg, outdir: str) -> None:
    out = CsvOut(os.path.join(outdir, "quality.csv"),
                 ["family", "n", "W", "R", "seed", "dp_value", "greedy_value", "gap_percent"])
    W = 1000
    R = W // 10
    for family in FAMILIES:
        for n in cfg["dpg_sizes"]:
            for seed in range(cfg["instances"]):
                inst = generate(family, n, seed, R=R, capacity=W)
                best = dp.solve(inst).total_value
                g = greedy.solve(inst).total_value
                gap = 0.0 if best == 0 else 100.0 * (best - g) / best
                out.row(family=family, n=n, W=inst.capacity, R=R, seed=seed,
                        dp_value=best, greedy_value=g, gap_percent=f"{gap:.4f}")
        print(f"  quality: {family} done")
    out.close()


def exp_memory(cfg, outdir: str) -> None:
    out = CsvOut(os.path.join(outdir, "memory.csv"),
                 ["algorithm", "family", "n", "W", "R", "seed", "peak_bytes"])
    family, seed = "uncorrelated", 0
    for n in cfg["exh_sizes"]:
        inst = generate(family, n, seed, R=1000)
        for algo in ("exhaustive", "dp", "greedy"):
            out.row(algorithm=algo, family=family, n=n, W=inst.capacity, R=1000, seed=seed,
                    peak_bytes=peak_memory(SOLVERS[algo], inst))
    for W in cfg["capacities"]:
        R = max(10, W // 10)
        for n in cfg["dpg_sizes"]:
            inst = generate(family, n, seed, R=R, capacity=W)
            for algo in ("dp", "greedy"):
                out.row(algorithm=algo, family=family, n=n, W=W, R=R, seed=seed,
                        peak_bytes=peak_memory(SOLVERS[algo], inst))
    out.close()
    print("  memory: done")


def hardware() -> Dict[str, str]:
    """Laptop model, CPU and RAM, read from the operating system ('unknown' if not available)."""
    info = {"model": "unknown", "cpu": platform.processor() or "unknown", "ram": "unknown"}
    try:
        if sys.platform == "win32":
            import ctypes
            import winreg

            def reg(path: str, name: str) -> str:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                    return str(winreg.QueryValueEx(key, name)[0]).strip()

            info["model"] = reg(r"HARDWARE\DESCRIPTION\System\BIOS", "SystemProductName")
            info["cpu"] = reg(r"HARDWARE\DESCRIPTION\System\CentralProcessor\0", "ProcessorNameString")
            kib = ctypes.c_ulonglong(0)
            if ctypes.windll.kernel32.GetPhysicallyInstalledSystemMemory(ctypes.byref(kib)):
                info["ram"] = f"{kib.value / 2**20:.0f} GiB"
        elif sys.platform == "darwin":
            import subprocess

            def sysctl(name: str) -> str:
                return subprocess.run(["sysctl", "-n", name], capture_output=True, text=True, check=True).stdout.strip()

            info["model"] = sysctl("hw.model")
            info["cpu"] = sysctl("machdep.cpu.brand_string")
            info["ram"] = f"{int(sysctl('hw.memsize')) / 2**30:.0f} GiB"
        else:
            with open("/proc/cpuinfo", encoding="utf-8") as f:
                info["cpu"] = next((ln.split(":", 1)[1].strip() for ln in f if ln.startswith("model name")), info["cpu"])
            info["ram"] = f"{os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2**30:.0f} GiB"
    except Exception:              # hardware details are a convenience; never stop an experiment for them
        pass
    return info


def write_environment(outdir: str, cfg, limit_s: float, quick: bool) -> None:
    try:
        import matplotlib
        mpl = matplotlib.__version__
    except ImportError:
        mpl = "not installed"
    hw = hardware()
    lines = [
        f"date: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"mode: {'quick' if quick else 'full'}",
        f"platform: {platform.platform()}",
        f"machine: {platform.machine()}",
        f"processor: {platform.processor() or 'unknown'}",
        f"laptop model: {hw['model']}",
        f"cpu: {hw['cpu']}",
        f"ram: {hw['ram']}",
        f"python: {sys.version.split()[0]} ({platform.python_implementation()})",
        f"matplotlib: {mpl}",
        f"settings: {cfg}",
        f"time limit per run: {limit_s} s",
        "timer: time.perf_counter_ns, gc paused during timed calls",
        "memory: tracemalloc, measured in separate untimed runs",
    ]
    with open(os.path.join(outdir, "environment.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main() -> None:
    p = argparse.ArgumentParser(description="Run the knapsack experiments and write raw CSVs.")
    p.add_argument("--exp", default="all",
                   choices=["all", "correctness", "exhaustive_n", "grid", "quality", "memory"])
    p.add_argument("--quick", action="store_true", help="small settings for a fast smoke test")
    p.add_argument("--limit", type=float, default=60.0, help="time limit per run in seconds")
    p.add_argument("--out", default=None, help="output folder (default data/raw or data/raw_quick)")
    a = p.parse_args()

    cfg = QUICK if a.quick else FULL
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    outdir = a.out or os.path.join(root, "data", "raw_quick" if a.quick else "raw")
    os.makedirs(outdir, exist_ok=True)
    limit_ns = int(a.limit * 1e9)
    write_environment(outdir, cfg, a.limit, a.quick)

    todo = ["correctness", "exhaustive_n", "grid", "quality", "memory"] if a.exp == "all" else [a.exp]
    t0 = time.time()
    for name in todo:
        print(f"running {name} ...")
        if name == "correctness":
            exp_correctness(cfg, outdir)
        elif name == "exhaustive_n":
            exp_exhaustive_n(cfg, outdir, limit_ns)
        elif name == "grid":
            exp_grid(cfg, outdir, limit_ns)
        elif name == "quality":
            exp_quality(cfg, outdir)
        elif name == "memory":
            exp_memory(cfg, outdir)
    print(f"done in {time.time() - t0:.1f} s; raw results in {outdir}")


if __name__ == "__main__":
    main()
