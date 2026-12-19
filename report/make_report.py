# CS-251 T7 0/1 Knapsack
# Builds report/CS251_T7_Knapsack_Report.pdf from the committed results.
#   pip install reportlab
#   python report/make_report.py
"""Final report generator. Numbers quoted in the text come from results/tables and
data/case_study, which are produced by src/plots.py and src/case_study.py."""
from __future__ import annotations

import csv
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, Image, KeepTogether, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIG = os.path.join(ROOT, "results", "figures")
OUT = os.path.join(HERE, "CS251_T7_Knapsack_Report.pdf")

# matplotlib ships the DejaVu fonts, so the report looks the same on every machine.
import matplotlib  # noqa: E402

FONT_DIR = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
try:
    pdfmetrics.registerFont(TTFont("Body", os.path.join(FONT_DIR, "DejaVuSerif.ttf")))
    pdfmetrics.registerFont(TTFont("Body-Bold", os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("Body-Italic", os.path.join(FONT_DIR, "DejaVuSerif-Italic.ttf")))
    pdfmetrics.registerFont(TTFont("Sans", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("Sans-Bold", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("Mono", os.path.join(FONT_DIR, "DejaVuSansMono.ttf")))
    from reportlab.lib.fonts import addMapping
    addMapping("Body", 0, 0, "Body"); addMapping("Body", 1, 0, "Body-Bold"); addMapping("Body", 0, 1, "Body-Italic")
    addMapping("Sans", 1, 0, "Sans-Bold")
    BODY, SANS, SANSB, MONO = "Body", "Sans", "Sans-Bold", "Mono"
except Exception:                      # fall back to built-in fonts on machines without DejaVu
    BODY, SANS, SANSB, MONO = "Times-Roman", "Helvetica", "Helvetica-Bold", "Courier"

INK = colors.HexColor("#1b2430")
MUTED = colors.HexColor("#5d6b7a")
RULE = colors.HexColor("#c9d1da")

body = ParagraphStyle("body", fontName=BODY, fontSize=10, leading=13.9, textColor=INK, spaceAfter=5)
small = ParagraphStyle("small", parent=body, fontSize=9, leading=11.5, textColor=MUTED)
cap = ParagraphStyle("cap", parent=small, spaceBefore=2, spaceAfter=9)
h1 = ParagraphStyle("h1", fontName=SANSB, fontSize=13, leading=16, textColor=INK, spaceBefore=10, spaceAfter=5, keepWithNext=1)
h2 = ParagraphStyle("h2", fontName=SANSB, fontSize=10.8, leading=14, textColor=INK, spaceBefore=6, spaceAfter=3, keepWithNext=1)
title = ParagraphStyle("title", fontName=SANSB, fontSize=18, leading=22, alignment=TA_CENTER, textColor=INK)
sub = ParagraphStyle("sub", fontName=SANS, fontSize=10, leading=13, alignment=TA_CENTER, textColor=MUTED)
code = ParagraphStyle("code", fontName=MONO, fontSize=8.6, leading=10.6, textColor=INK,
                      backColor=colors.HexColor("#f3f5f8"), borderPadding=(5, 6, 5, 6),
                      spaceBefore=3, spaceAfter=8, leftIndent=4)
cell = ParagraphStyle("cell", fontName=SANS, fontSize=8.6, leading=10.8, textColor=INK)
cellb = ParagraphStyle("cellb", parent=cell, fontName=SANSB)


N_TESTS = 402          # pytest tests/ : update when tests are added


def P(text, style=body):
    return Paragraph(text, style)


def PP(text):
    """Several paragraphs from one string, split at the ¶ mark."""
    return [Paragraph(t.strip(), body) for t in text.split("¶")]


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def table(rows, widths, header=True, zebra=True):
    data = [[Paragraph(str(c), cellb if (header and r == 0) else cell) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=widths, hAlign="LEFT", repeatRows=1 if header else 0)
    style = [("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LINEBELOW", (0, 0), (-1, 0), 0.8, INK),
             ("LINEBELOW", (0, -1), (-1, -1), 0.5, RULE),
             ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    if zebra:
        for r in range(2, len(rows), 2):
            style.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#f5f7f9")))
    t.setStyle(TableStyle(style))
    return t


def code_block(text, style):
    return KeepTogether([Preformatted(text, style)])


def figure(name, width_cm, caption):
    path = os.path.join(FIG, name) if not os.path.isabs(name) else name
    from reportlab.lib.utils import ImageReader
    iw, ih = ImageReader(path).getSize()
    w = width_cm * cm
    return KeepTogether([Image(path, width=w, height=w * ih / iw), P(caption, cap)])


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(SANS, 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(2 * cm, 1.2 * cm, "CS-251 Design and Analysis of Algorithms · Topic T7: 0/1 Knapsack")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"{doc.page}")
    canvas.restoreState()


def build():
    small_n = {(r["algorithm"], int(r["n"])): float(r["median_ms"]) for r in read("results/tables/runtime_small_n.csv")}
    grid = {(r["algorithm"], int(r["n"]), int(r["W"])): float(r["median_ms"]) for r in read("results/tables/runtime_grid.csv")}
    quality = read("results/tables/greedy_quality.csv")
    mem = {(r["algorithm"], int(r["n"]), int(r["W"])): float(r["peak_kib"]) for r in read("results/tables/memory.csv")}
    corr = read("data/raw/correctness.csv")
    sweep = read("data/case_study/budget_sweep.csv")
    n_corr = len(corr)
    n_pass = sum(r["dp_matches_exhaustive"] == r["all_feasible"] == r["greedy_not_above_dp"] == "True" for r in corr)
    n_greedy_short = sum(int(r["greedy_value"]) < int(r["dp_value"]) for r in corr)
    ns_per_cell = grid[("dp", 1000, 10000)] * 1e6 / (1001 * 10001)
    dp_bytes_theory = 1001 * 10001 * 8 / 2**20
    dp_bytes_meas = mem[("dp", 1000, 10000)] / 1024
    from statistics import median
    win = {}
    for r in read("data/replication_windows/exhaustive_n.csv"):
        win.setdefault((r["algorithm"], int(r["n"])), []).append(int(r["runtime_ns"]) / 1e6)
    win_small = {k: median(v) for k, v in win.items()}
    lots = read("data/case_study/packages.csv")
    total_cost = sum(-(-int(r["quantity"]) * int(r["unit_price_pkr"]) // 500) * 500 for r in lots)
    at500 = next(r for r in sweep if r["budget_pkr"] == "500000")
    n_opt = sum(float(r["gap_percent"]) == 0 for r in sweep)
    pkr = lambda x: f"{int(x):,}"
    worst_sweep = max(sweep, key=lambda r: float(r["gap_percent"]))

    s = []
    s += [P("National University of Sciences and Technology (NUST)", ParagraphStyle("uni", parent=sub, fontName=SANSB, textColor=INK)),
          P("School of Electrical Engineering and Computer Science (SEECS) · Department of Computing", sub), Spacer(1, 7),
          P("0/1 Knapsack: Exhaustive Search, Dynamic Programming and Greedy", title), Spacer(1, 5),
          P("CS-251 Design and Analysis of Algorithms · BSCS-13A · Fall 2026 · Topic T7", sub),
          P("Submitted to Dr. Adnan Rashid", sub),
          P("Abdul Moiz (465932, coordinator) · Maier Ali (481889) · Muhammad Taha (467244)", sub), Spacer(1, 8)]

    s.append(P("<b>Central question.</b> Which of three knapsack algorithms is most suitable under which input conditions, "
               "and why? We implement exhaustive search, dynamic programming (DP) and a value-to-weight greedy heuristic "
               "in Python, test them against each other, time them on five controlled input families, and apply them to "
               "buying flood-relief supplies on a PKR 500,000 budget. In short: exhaustive search is only usable up to "
               "about n = 20; DP is exact and fast whenever n·W is moderate, but its time and memory grow with the "
               "<i>numeric</i> capacity W; greedy is hundreds of times faster and within 2% of optimal on average on "
               "random inputs, but it can lose half the value on adversarial inputs."))

    # ------------------------------------------------------------------ 1
    s.append(P("1. Problem model", h1))
    s += PP(("<b>Input.</b> n items with positive integer weights w<sub rise='2.5' size='7'>1..n</sub> and non-negative integer values "
               "v<sub rise='2.5' size='7'>1..n</sub>, and a non-negative integer capacity W. <b>Output.</b> A set S of item indices, its total "
               "value V(S) = Σ<sub rise='2.5' size='7'>i∈S</sub> v<sub rise='2.5' size='7'>i</sub> and total weight Σ<sub rise='2.5' size='7'>i∈S</sub> w<sub rise='2.5' size='7'>i</sub>. "
               "<b>Constraint.</b> Each item is taken once or not at all, and Σ<sub rise='2.5' size='7'>i∈S</sub> w<sub rise='2.5' size='7'>i</sub> ≤ W. "
               "<b>Goal.</b> Maximise V(S). ¶<b>Correctness criteria.</b> Every output must be feasible (no repeated or "
               "invalid index, weight within W, reported totals equal to the recomputed sums); an exact algorithm must "
               "also reach the maximum value; for the heuristic we report the optimality gap "
               "100·(OPT − V)/OPT %%. All three algorithms read the same <font face='%s'>Instance</font> and return the "
               "same <font face='%s'>Result</font> (src/knapsack_io.py), so every comparison uses identical inputs. "
               "Integer weights are an assumption the DP relies on (it indexes an array by capacity)." % (MONO, MONO)))

    # ------------------------------------------------------------------ 2
    s.append(P("2. Algorithms, correctness and complexity", h1))
    s.append(P("2.1 Exhaustive search (src/exhaustive.py)", h2))
    s.append(code_block(
        "EXPLORE(i, weight, value):            # current = items taken on this path\n"
        "  if i = n:                            # leaf = one complete subset\n"
        "      if weight <= W and value > best: best <- value; bestSet <- copy(current)\n"
        "      return\n"
        "  push i;  EXPLORE(i+1, weight+w[i], value+v[i]);  pop      # take item i\n"
        "  EXPLORE(i+1, weight, value)                               # leave item i", code))
    s += PP(("<b>Correctness.</b> By induction on depth, the calls at depth i correspond one-to-one with the 2<sup>i</sup> "
               "take/leave choices for items 0..i−1, and the running weight and value equal the sums of the taken items. "
               "So the 2<sup>n</sup> leaves are exactly the 2<sup>n</sup> subsets. The leaf test keeps a subset only if it "
               "is feasible and strictly better than all earlier ones, so after the search bestSet is a feasible subset of "
               "maximum value (the first one found, under take-before-leave order). No pruning is used, so nothing is skipped. "
               "¶<b>Complexity.</b> The recursion tree has 2<sup>n+1</sup> − 1 calls, each O(1) apart from the copy at an "
               "improvement, which costs O(n). Improvements can occur at most once per leaf, so the worst case is "
               "O(n·2<sup>n</sup>) and the typical cost Θ(2<sup>n</sup>). Space is the recursion stack plus "
               "<font face='%s'>current</font> and <font face='%s'>bestSet</font>: Θ(n). The code refuses n > 30." % (MONO, MONO)))

    s.append(CondPageBreak(4.5 * cm))
    s.append(P("2.2 Dynamic programming with traceback (src/dp.py)", h2))
    s.append(code_block(
        "table[0][c] <- 0 for c = 0..W                       # no items, no value\n"
        "for i = 1..n:                                       # item i-1 has weight wt, value val\n"
        "    cur <- copy(table[i-1])                         # 'leave it' for every c\n"
        "    for c = wt..W: cur[c] <- max(cur[c], table[i-1][c-wt] + val)   # 'take it'\n"
        "    table[i] <- cur\n"
        "c <- W; for i = n..1: if table[i][c] != table[i-1][c]: take item i-1; c <- c - w[i-1]", code))
    s += PP(("<b>Correctness.</b> Claim: table[i][c] is the best value using only items 0..i−1 with capacity c. "
               "Row 0 is correct (value 0). Assume row i−1 is correct. An optimal set for (i, c) either leaves item i−1, "
               "and is then optimal for (i−1, c), or takes it (only if w<sub rise='2.5' size='7'>i−1</sub> ≤ c), and then the rest is optimal "
               "for (i−1, c − w<sub rise='2.5' size='7'>i−1</sub>), since otherwise swapping in a better rest would improve it (optimal "
               "substructure). The recurrence takes the larger of these two cases, so row i is correct, and "
               "table[n][W] = OPT. ¶<b>Traceback.</b> If table[i][c] ≠ table[i−1][c], leaving item i−1 cannot reach the "
               "value, so it must be taken and c drops by its weight. Otherwise leaving it is optimal. Each step keeps the "
               "invariant 'value still needed = table[i][c]', so the chosen items sum to OPT and fit in W. "
               "¶<b>Complexity.</b> Two nested loops over n rows and at most W+1 columns, with O(1) work per cell: "
               "Θ(nW) time. The copy of each row is also Θ(W). The whole table is kept for the traceback: (n+1)(W+1) cells "
               "stored as 8-byte <font face='%s'>array('q')</font> integers, Θ(nW) space. This is "
               "<i>pseudo-polynomial</i>: W is a number, so doubling W doubles the work although the input grows by only "
               "one bit." % MONO))

    s.append(P("2.3 Greedy by value-to-weight ratio (src/greedy.py)", h2))
    s.append(code_block(
        "order <- items sorted by v/w descending     # compare v_a*w_b with v_b*w_a\n"
        "                                            # ties: larger v, then lower index\n"
        "remaining <- W\n"
        "for i in order: if w[i] <= remaining: take i; remaining <- remaining - w[i]", code))
    s += PP(("<b>Correctness (feasibility only).</b> Invariant: remaining = W − (weight taken so far) ≥ 0. It holds "
               "initially and an item is taken only if it fits, so every output is feasible. Greedy is <i>not</i> optimal: "
               "with W = 10 and items A (6, 30), B (5, 20), C (5, 20), it takes A (ratio 5) and then nothing fits, giving 30, "
               "while B + C gives 40 (tests/cases/greedy_fails.txt). Ratios are compared by cross-multiplication, "
               "so no floating-point rounding can change the order. ¶<b>Complexity.</b> Sorting with "
               "<font face='%s'>cmp_to_key</font> is O(n log n) comparisons of O(1) each; the scan is O(n). Time "
               "O(n log n), extra space O(n) for the order. It does not depend on W. "
               "¶<b>How much can it lose?</b> Ignore items heavier than W, and let k be the first item in ratio order that "
               "does not fit. Filling the remaining room with a fraction of item k gives the best possible fractional "
               "packing, so OPT is at most (greedy's value so far) plus that fraction of v<sub rise='2.5' size='7'>k</sub>. The loss is "
               "therefore always less than v<sub rise='2.5' size='7'>k</sub>, the value of one item. This is small when the optimum holds "
               "many items and large when a single item is worth most of it." % MONO))

    s.append(P("2.4 Validation", h2))
    s.append(P("tests/test_correctness.py (%d pytest cases) covers the hand-checkable cases from the proposal: no items, "
               "zero capacity, one item, an exact fit, an oversized item, ties, the greedy tie rule, a greedy-fails case and "
               "a textbook case. It also cross-checks DP against exhaustive search on 300 random instances, rejects invalid "
               "input, and checks the loss bound of Section 2.3, the command line, "
               "and that the case-study file is rebuilt identically. The experiment runner repeats the "
               "cross-check on %d further random instances (data/raw/correctness.csv): all %d agree, all outputs are "
               "feasible, and greedy never beats DP. Greedy was strictly worse in %d of them (%.0f%%)."
               % (N_TESTS, n_corr, n_pass, n_greedy_short, 100 * n_greedy_short / n_corr)))

    # ------------------------------------------------------------------ 3
    s.append(P("3. Experimental design", h1))
    s.append(P("Each family tests a different input characteristic. Uncorrelated and weakly correlated inputs are the "
               "'typical' case. Strong correlation and subset-sum make all ratios nearly or exactly equal, so packing, "
               "not ratio, decides the answer. The adversarial family is the stress case built to defeat greedy. "
               "Raw per-run rows are in data/raw/*.csv and every figure is regenerated by src/plots.py."))
    s.append(table([
        ["Setting", "Value"],
        ["Families (src/generator.py)", "uncorrelated (v, w independent); weak (v = w ± R/10); strong (v = w + R/10); "
         "subset_sum (v = w); adversarial (a weight-1 'bait' with the best ratio, one item of weight W and value W, "
         "and fillers of ratio ≈ 0.5). R is the largest weight."],
        ["Small-n runs", "all three algorithms, n = 5, 10, 15, 18, 20, 22; uncorrelated, R = 1000, W = half the total weight"],
        ["Grid runs", "DP and greedy, n = 50, 100, 200, 500, 1000 × W = 1000, 5000, 10000; uncorrelated, R = W/10"],
        ["Quality runs", "greedy vs DP on all five families, n = 50 to 1000, W = 1000"],
        ["Repetitions", "5 instances per setting (seeds 0 to 4) × 5 timed runs; median reported; 60 s limit per run"],
        ["Timing", "time.perf_counter_ns around solve() only; garbage collector paused; generation, file I/O and plotting not timed"],
        ["Memory", "tracemalloc peak, measured in separate untimed runs"],
        ["Main machine", "Apple Silicon laptop (arm64), macOS 26.6.1, CPython 3.14.6, matplotlib 3.11.2 "
         "(data/raw/environment.txt)"],
        ["Second machine", "HP OmniBook X Flip 14, Intel Core Ultra 7 256V, 16 GiB RAM, Windows 11, CPython 3.14.2 "
         "(data/replication_windows/environment.txt)"],
    ], [3.6 * cm, 13.4 * cm]))
    s.append(Spacer(1, 4))
    # ------------------------------------------------------------------ 4
    s.append(P("4. Results and interpretation", h1))
    s.append(figure("fig1_small_n_runtime.png", 11.5,
                    "Figure 1. Median runtime on small inputs (log scale). Exhaustive search grows by about ×4 for every two "
                    "extra items; DP and greedy grow slowly. Exhaustive search becomes slower than DP between n = 10 and n = 15."))
    s.append(P("<b>Exhaustive search (Fig. 1).</b> From n = 18 to 20 the median time rises from %.1f to %.1f ms, and from "
               "20 to 22 to %.0f ms: ×%.2f and ×%.2f per two items, matching the factor 2<sup>2</sup> = 4 predicted by "
               "Θ(2<sup>n</sup>). At n = 5 it is the faster of the two exact methods (%.3f ms against %.3f ms for DP), because it touches "
               "only 63 calls while DP fills a table of (n+1)(W+1) cells with W ≈ 540. The crossover lies between n = 10 "
               "and n = 15, but it depends on W: with a smaller capacity DP would win earlier."
               % (small_n[("exhaustive", 18)], small_n[("exhaustive", 20)], small_n[("exhaustive", 22)],
                  small_n[("exhaustive", 20)] / small_n[("exhaustive", 18)],
                  small_n[("exhaustive", 22)] / small_n[("exhaustive", 20)],
                  small_n[("exhaustive", 5)], small_n[("dp", 5)])))
    s.append(figure("fig2_runtime_vs_n.png", 15,
                    "Figure 2. Median runtime against n for each capacity (uncorrelated). Left: DP grows linearly in n, with "
                    "a slope proportional to W. Right: greedy is under 1 ms even at n = 1000, whatever W is."))
    s += PP(("<b>DP (Fig. 2 and 3).</b> At n = 1000 the median is %.0f, %.0f and %.0f ms for W = 1000, 5000 and 10000: "
               "×%.2f when W goes ×5 and ×%.2f when it goes ×2 again. Along n the curves are straight lines. Both "
               "observations match Θ(nW). The cost is about %.0f ns per table cell, the cost of one interpreted Python "
               "loop iteration. ¶<b>Memory (Fig. 4)</b> confirms the space bound almost exactly: (1001 × 10001) cells × 8 B "
               "= %.1f MiB predicted, %.1f MiB measured at n = 1000, W = 10000. Memory, not time, is the first limit: "
               "W = 10<sup>6</sup> with n = 1000 would need about 7.5 GiB. "
               "<b>Greedy</b> takes %.2f ms at n = 1000 and its time hardly changes with W, as O(n log n) predicts."
               % (grid[("dp", 1000, 1000)], grid[("dp", 1000, 5000)], grid[("dp", 1000, 10000)],
                  grid[("dp", 1000, 5000)] / grid[("dp", 1000, 1000)], grid[("dp", 1000, 10000)] / grid[("dp", 1000, 5000)],
                  ns_per_cell, dp_bytes_theory, dp_bytes_meas, grid[("greedy", 1000, 10000)])))
    s.append(KeepTogether([
        Table([[Image(os.path.join(FIG, "fig3_dp_runtime_vs_W.png"), width=8.2 * cm, height=8.2 * cm * 0.62),
                Image(os.path.join(FIG, "fig4_dp_memory.png"), width=8.2 * cm, height=8.2 * cm * 0.62)]],
              colWidths=[8.5 * cm, 8.5 * cm]),
        P("Figure 3 (left). DP runtime against W for each n: straight lines through the origin, so runtime is proportional "
          "to W. Figure 4 (right). DP peak memory (MiB) against W: also linear, and equal to the 8 bytes per table cell "
          "predicted by the implementation.", cap)]))
    q = {(r["family"], int(r["n"])): r for r in quality}
    adv = [float(q[("adversarial", n)]["mean_gap_percent"]) for n in (50, 100, 200, 500, 1000)]
    s.append(P("<b>Greedy quality (Fig. 5).</b> On the adversarial family the mean gap stays between %.1f%% and %.1f%% at "
               "every n: greedy takes the bait (ratio 2), after which the item of weight W no longer fits. A larger value "
               "gap is possible: raising W with the same bait and no fillers pushes greedy's share of the optimum towards "
               "zero. On strongly correlated inputs the gap is the largest of the other families (mean %.2f%% at n = 50, "
               "worst instance %.2f%%), because all ratios are close to 1 and the answer depends on how well the weights "
               "fill W, which greedy ignores. Subset-sum inputs (all ratios exactly 1) are almost always solved: the tie rule "
               "takes the largest values first and small items then fill the last gap. The gap tends to fall as n grows "
               "(strong: %.2f%% to %.2f%%), as the bound in Section 2.3 suggests: the loss is less than one item's value, "
               "while the optimum holds more and more items. In the adversarial family that one item <i>is</i> the optimum, "
               "so a larger n does not help."
               % (min(adv), max(adv), float(q[("strong", 50)]["mean_gap_percent"]),
                  max(float(r["max_gap_percent"]) for r in quality if r["family"] == "strong"),
                  float(q[("strong", 50)]["mean_gap_percent"]), float(q[("strong", 1000)]["mean_gap_percent"]))))
    s.append(figure("fig5_greedy_gap.png", 15,
                    "Figure 5. Mean greedy optimality gap (5 instances per point, W = 1000). Left: the adversarial family "
                    "costs greedy about half the optimum. Right, zoomed: on the other families the gap is below 1.7% and "
                    "tends to shrink as n grows."))
    s.append(P("<b>Do the results hold on another machine?</b> We repeated every experiment on the second laptop. All 2,325 "
               "computed answers were identical, as expected with fixed seeds. The second machine was about %.1f times "
               "slower, but the growth ratios, which the theory predicts, agree:"
               % (win_small[("exhaustive", 22)] / small_n[("exhaustive", 22)])))
    s.append(table([["Change", "Predicted ratio", "Main machine", "Second machine"]] +
                   [[r["change"], r["theory"], r["first_run"], r["second_run"]] for r in read("results/tables/replication.csv")],
                   [6.8 * cm, 3.2 * cm, 3.3 * cm, 3.7 * cm]))
    s.append(Spacer(1, 4))

    # ------------------------------------------------------------------ 5
    s.append(P("5. Case study: flood-relief supplies under a budget", h1))
    s.append(P("A relief group has PKR 500,000 for the first two weeks after a flood in Punjab. Suppliers sell 30 fixed "
               "lots (for example 50 mosquito nets, or 1000 ORS sachets); a lot is bought whole or not at all. "
               "<b>Mapping:</b> weight = lot cost in units of PKR 500, rounded up so that a plan never under-states its "
               "cost; value = a priority score of 1 to 100, the sum of four rubric parts fixed before any algorithm was "
               "run: urgency (0 to 40), reach (0 to 30), gap or replaceability (0 to 20) and logistics (0 to 10); "
               "W = 1000. Prices come from 13 cited public sources (retail listings, charity appeals and press reports; "
               "data/case_study/SOURCES.md). The lots cost PKR %s in total, so more than half the cost must be dropped. "
               "<b>Assumptions:</b> priorities add up (no diminishing returns), prices are not bulk tenders, and transport "
               "is ignored." % pkr(total_cost)))
    s.append(P("<b>Result and validation.</b> DP selects 20 lots costing PKR %s with total priority %s. Validation "
               "(data/case_study/output.txt): DP equals exhaustive search on the first 20 lots, both plans are within "
               "budget with correct totals, and greedy does not beat DP. The plan buys purification tablets, ORS, water "
               "filters, medicine, first-aid kits, mosquito nets, the medical camp, infant formula and tents. The large "
               "food and blanket lots are dropped because they cost a lot for their score: ten monthly food packs cost "
               "PKR 100,000, a fifth of the budget. In context, this budget goes first to preventing water-borne "
               "disease and treating the sick, and bulk food would need another donor or a second phase. That follows from "
               "the rubric, so the plan should be re-run if the priorities change."
               % (pkr(at500["dp_spent_pkr"]), pkr(at500["dp_priority"]))))
    s.append(P("<b>Why greedy falls short.</b> Greedy reaches %s, which is %s%% less. It buys 600 bottles of water "
               "(PKR 45,000, 1.60 points per PKR 1,000) before the basic tents (1.55) because the ratio is slightly higher. "
               "After that no remaining lot fits and PKR %s is left unspent. DP gives up the bottles and buys the tents and "
               "ten solar lanterns instead: 107 points in place of 72. The trade-off is real: the optimal plan has shelter "
               "and light but relies on tablets, filters and 200 bottles for water. Figure 6 repeats the comparison at budgets "
               "from PKR 50,000 to 600,000: greedy is optimal at %d of %d budgets and at worst %s%% short (PKR %s). An exact "
               "solve takes a few milliseconds here, so DP should make the final decision."
               % (pkr(at500["greedy_priority"]), at500["gap_percent"],
                  pkr(500000 - int(at500["greedy_spent_pkr"])), n_opt, len(sweep), worst_sweep["gap_percent"],
                  pkr(worst_sweep["budget_pkr"]))))
    s.append(figure("fig6_case_study_budget.png", 15,
                    "Figure 6. The 30 case-study lots solved at different budgets. Left: total priority bought by DP and "
                    "greedy. Right: greedy's shortfall in %%. Whether greedy is optimal depends on the exact budget; the worst "
                    "case is %s%% at PKR %s." % (worst_sweep["gap_percent"], pkr(worst_sweep["budget_pkr"]))))

    # ------------------------------------------------------------------ 6
    s.append(P("6. Conclusions: which algorithm, when", h1))
    s.append(table([
        ["Situation", "Best choice", "Why (evidence)"],
        ["n up to about 15, or up to about 22 when W is too large for a table", "Exhaustive search",
         "Exact; cost Θ(2ⁿ) is independent of W (Fig. 1); impractical past n ≈ 22"],
        ["n·W up to about 10⁷ cells", "Dynamic programming",
         "Exact; Θ(nW) time and 8 B per cell (Fig. 2, 3, 4); 0.4 s and 77 MiB at n = 1000, W = 10⁴"],
        ["Very large n or W, or a quick estimate", "Greedy",
         "Under 1 ms at n = 1000; mean gap < 2% on random families but ≈ 50% on adversarial inputs (Fig. 5)"],
        ["Real decisions (case study)", "DP, greedy as a check", "Greedy loses up to %s%% depending on the budget (Fig. 6)" % worst_sweep["gap_percent"]],
    ], [5.2 * cm, 3.4 * cm, 8.4 * cm]))
    s.append(Spacer(1, 5))
    s.append(P("<b>Limitations.</b> Timings are for CPython on two laptops and include interpreter overhead, so constants "
               "would be much smaller in C++; only the growth rates should be compared. The DP keeps the whole table so "
               "that it can trace back; a one-row version would use Θ(W) memory but would need extra work to recover "
               "the chosen items. The case-study priorities are the group's judgement."))

    # ------------------------------------------------------------------ 7
    s.append(P("7. Contributions, AI use and reproduction", h1))
    s.append(table([
        ["Member", "Responsibility"],
        ["Abdul Moiz (465932)", "Exhaustive search, correctness tests, README"],
        ["Maier Ali (481889)", "Dynamic programming, command-line interface, case study"],
        ["Muhammad Taha (467244)", "Greedy, instance generator, experiments and graphs"],
    ], [5.2 * cm, 11.8 * cm]))
    s.append(Spacer(1, 4))
    s.append(P("<b>Use of generative AI.</b> With the course instructor's verbal permission, the group used an AI "
               "assistant (Claude, by Anthropic) for the case-study price research, data files and draft rubric scores, the optional browser "
               "demo (src/web_demo.py), the second-machine comparison, command-line error handling, additional tests, and drafting this report (including the written correctness "
               "and complexity sections) and the slides. "
               "Each member has reviewed the code and analysis for their own part and is prepared to explain it in the viva."))
    s.append(P("<b>Reproduction.</b> From the project folder; the README describes each command and output file."))
    s.append(code_block(
        "pip install -r requirements.txt\n"
        "pytest tests/                                                         # correctness\n"
        "python src/run_algorithm.py --algorithm dp --input tests/cases/greedy_fails.txt\n"
        "python src/experiments.py --exp all                                   # raw results\n"
        "python src/plots.py                                                   # figures, tables\n"
        "python src/build_case_study.py\n"
        "python src/case_study.py --input data/case_study/packages.txt --sweep # case study\n"
        "python src/compare_runs.py                                            # second machine\n"
        "python src/web_demo.py --open                                         # browser demo", code))
    s.append(P("<b>References.</b> [1] T. H. Cormen, C. E. Leiserson, R. L. Rivest, C. Stein, <i>Introduction to "
               "Algorithms</i>, 4th ed., MIT Press, 2022 (dynamic programming). [2] J. Kleinberg, É. Tardos, <i>Algorithm "
               "Design</i>, Pearson, 2006, §6.4 (subset sums and knapsack). [3] D. Pisinger, \"Where are the hard "
               "knapsack problems?\", <i>Computers &amp; Operations Research</i> 32(9), 2005 (instance families). "
               "[4] Case-study price sources S1 to S13, listed in data/case_study/SOURCES.md.", small))

    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm,
                            bottomMargin=1.9 * cm, title="CS-251 T7: 0/1 Knapsack, final report",
                            author="Abdul Moiz, Maier Ali, Muhammad Taha")
    doc.build(s, onFirstPage=footer, onLaterPages=footer)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
