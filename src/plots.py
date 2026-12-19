# CS-251 T7 0/1 Knapsack
# Owner: Muhammad Taha
# Purpose: turn raw CSVs into summary tables and labelled figures.
"""Make figures and summary tables from the raw experiment CSVs.

  python src/plots.py                      reads data/raw, writes results/
  python src/plots.py --raw data/raw_quick reads the quick-run results

Runtime is summarised as the median over all timed runs (5 instances x 5
repeats) for each setting. Rows marked over_limit or skipped are excluded
from medians and listed in the runtime table instead.
"""
from __future__ import annotations

import argparse
import csv
import os
import statistics
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ALGO_STYLE = {
    "exhaustive": dict(color="#c0392b", marker="o", label="Exhaustive search"),
    "dp": dict(color="#2c7fb8", marker="s", label="Dynamic programming"),
    "greedy": dict(color="#27ae60", marker="^", label="Greedy (ratio)"),
}


def read_csv(path: str):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: str, fields, rows) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def median_runtimes(rows, by_w=True):
    """{(algorithm, n, W): (median_ms, run_count, status)} from run rows.

    With by_w=False all capacities for the same n are pooled (used for the
    small-n experiment, where W differs per instance: half its total weight).
    """
    groups = defaultdict(list)
    status = {}
    for r in rows:
        key = (r["algorithm"], int(r["n"]), r["W"] if by_w else "half of total weight")
        if r["status"] == "ok":
            groups[key].append(int(r["runtime_ns"]) / 1e6)
        else:
            status[key] = r["status"]
            groups.setdefault(key, [])
    out = {}
    for key, ms in groups.items():
        med = statistics.median(ms) if ms else None
        out[key] = (med, len(ms), status.get(key, "ok"))
    return out


def save(fig, path: str) -> None:
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
    print(f"  wrote {path}")


def plot_exhaustive_n(raw: str, figdir: str, tabdir: str) -> None:
    rows = read_csv(os.path.join(raw, "exhaustive_n.csv"))
    if not rows:
        return
    med = median_runtimes(rows, by_w=False)
    table = []
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for algo in ("exhaustive", "dp", "greedy"):
        pts = sorted((n, m) for (a, n, _), (m, _, _) in med.items() if a == algo and m is not None)
        if pts:
            ax.plot([p[0] for p in pts], [p[1] for p in pts], **ALGO_STYLE[algo])
    for (a, n, W), (m, cnt, st) in sorted(med.items()):
        table.append(dict(algorithm=a, n=n, W=W, median_ms=f"{m:.4f}" if m else "",
                          runs=cnt, status=st))
    ax.set_yscale("log")
    ax.set_xticks(sorted({n for (_, n, _) in med}))   # tick exactly at the sizes tested
    ax.set_xlabel("Number of items n")
    ax.set_ylabel("Median runtime (ms, log scale)")
    ax.set_title("Runtime on small inputs (uncorrelated, W = half total weight)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    save(fig, os.path.join(figdir, "fig1_small_n_runtime.png"))
    write_csv(os.path.join(tabdir, "runtime_small_n.csv"),
              ["algorithm", "n", "W", "median_ms", "runs", "status"], table)


def plot_grid(raw: str, figdir: str, tabdir: str) -> None:
    rows = read_csv(os.path.join(raw, "grid.csv"))
    if not rows:
        return
    med = median_runtimes(rows)
    Ws = sorted({int(W) for (_, _, W) in med})
    ns = sorted({n for (_, n, _) in med})
    table = [dict(algorithm=a, n=n, W=W, median_ms=f"{m:.4f}" if m else "", runs=c, status=s)
             for (a, n, W), (m, c, s) in sorted(med.items(), key=lambda kv: (kv[0][0], int(kv[0][2]), kv[0][1]))]
    write_csv(os.path.join(tabdir, "runtime_grid.csv"),
              ["algorithm", "n", "W", "median_ms", "runs", "status"], table)

    # Figure 2: runtime vs n, one line per W, DP and greedy side by side.
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax, algo in zip(axes, ("dp", "greedy")):
        for W in Ws:
            pts = sorted((n, m) for (a, n, w), (m, _, _) in med.items()
                         if a == algo and int(w) == W and m is not None)
            if pts:
                ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", label=f"W = {W:,}")
        ax.set_xlabel("Number of items n")
        ax.set_ylabel("Median runtime (ms)")
        ax.set_title(ALGO_STYLE[algo]["label"])
        ax.grid(True, alpha=0.3)
        ax.legend()
    fig.suptitle("Runtime as n grows, for each capacity W (uncorrelated)")
    save(fig, os.path.join(figdir, "fig2_runtime_vs_n.png"))

    # Figure 3: DP runtime vs W, one line per n.
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for n in ns:
        pts = sorted((int(w), m) for (a, nn, w), (m, _, _) in med.items()
                     if a == "dp" and nn == n and m is not None)
        if pts:
            ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="s", label=f"n = {n}")
    ax.set_xlabel("Capacity W")
    ax.set_ylabel("Median runtime (ms)")
    ax.set_title("Dynamic programming runtime as W grows")
    ax.grid(True, alpha=0.3)
    ax.legend()
    save(fig, os.path.join(figdir, "fig3_dp_runtime_vs_W.png"))


def plot_quality(raw: str, figdir: str, tabdir: str) -> None:
    rows = read_csv(os.path.join(raw, "quality.csv"))
    if not rows:
        return
    groups = defaultdict(list)
    for r in rows:
        groups[(r["family"], int(r["n"]))].append(float(r["gap_percent"]))
    table = []
    for (fam, n), gaps in sorted(groups.items()):
        table.append(dict(family=fam, n=n, instances=len(gaps), mean_gap_percent=f"{statistics.mean(gaps):.3f}",
                          max_gap_percent=f"{max(gaps):.3f}",
                          optimal_count=sum(1 for g in gaps if g == 0)))
    write_csv(os.path.join(tabdir, "greedy_quality.csv"),
              ["family", "n", "instances", "mean_gap_percent", "max_gap_percent", "optimal_count"], table)

    # Left panel: every family. Right panel: the same data without the
    # adversarial family, on its own scale, so the small gaps are readable.
    fams = sorted({f for f, _ in groups})
    colors = {fam: f"C{i}" for i, fam in enumerate(fams)}
    ns = sorted({n for _, n in groups})
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    panels = [(axes[0], fams, "All five families"),
              (axes[1], [f for f in fams if f != "adversarial"], "Without the adversarial family (zoomed)")]
    for ax, shown, title in panels:
        for fam in shown:
            pts = sorted((n, statistics.mean(g)) for (f, n), g in groups.items() if f == fam)
            ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", color=colors[fam], label=fam)
        ax.set_xscale("log")
        ax.set_xticks(ns)
        ax.set_xticklabels([str(n) for n in ns])
        ax.minorticks_off()
        ax.set_ylim(bottom=0)
        ax.set_xlabel("Number of items n (log scale)")
        ax.set_ylabel("Mean optimality gap of greedy (%)")
        ax.set_title(title)
        ax.grid(True, alpha=0.3)
        ax.legend(title="Input family")
    fig.suptitle("How far greedy falls short of the optimum (W = 1,000, 5 instances per point)")
    save(fig, os.path.join(figdir, "fig5_greedy_gap.png"))


def plot_memory(raw: str, figdir: str, tabdir: str) -> None:
    rows = read_csv(os.path.join(raw, "memory.csv"))
    if not rows:
        return
    table = [dict(algorithm=r["algorithm"], n=r["n"], W=r["W"],
                  peak_kib=f"{int(r['peak_bytes']) / 1024:.1f}") for r in rows]
    write_csv(os.path.join(tabdir, "memory.csv"), ["algorithm", "n", "W", "peak_kib"], table)

    grid_rows = [r for r in rows if r["algorithm"] == "dp" and int(r["n"]) >= 50]
    if not grid_rows:
        return
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for n in sorted({int(r["n"]) for r in grid_rows}):
        pts = sorted((int(r["W"]), int(r["peak_bytes"]) / 2**20) for r in grid_rows if int(r["n"]) == n)
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="s", label=f"n = {n}")
    ax.set_xlabel("Capacity W")
    ax.set_ylabel("Peak memory (MiB)")
    ax.set_title("Dynamic programming peak memory")
    ax.grid(True, alpha=0.3)
    ax.legend()
    save(fig, os.path.join(figdir, "fig4_dp_memory.png"))


def main() -> None:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = argparse.ArgumentParser(description="Make figures and tables from raw CSVs.")
    p.add_argument("--raw", default=os.path.join(root, "data", "raw"))
    p.add_argument("--out", default=os.path.join(root, "results"))
    a = p.parse_args()
    figdir, tabdir = os.path.join(a.out, "figures"), os.path.join(a.out, "tables")
    os.makedirs(figdir, exist_ok=True)
    os.makedirs(tabdir, exist_ok=True)
    plot_exhaustive_n(a.raw, figdir, tabdir)
    plot_grid(a.raw, figdir, tabdir)
    plot_quality(a.raw, figdir, tabdir)
    plot_memory(a.raw, figdir, tabdir)


if __name__ == "__main__":
    main()
