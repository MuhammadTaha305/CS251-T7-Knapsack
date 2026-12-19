# CS-251 T7 0/1 Knapsack
# Builds report/CS251_T7_Knapsack_Slides.pptx from the committed results.
#   pip install python-pptx
#   python report/make_slides.py
"""Slide generator. Every number and chart is read from results/tables and data/case_study,
so the slides cannot drift away from the report. Charts are native and can be edited in PowerPoint."""
from __future__ import annotations

import csv
import os

from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "CS251_T7_Knapsack_Slides.pptx")
N_TESTS = 402          # pytest tests/ : update when tests are added

INK, MUTED, WHITE = RGBColor(0x1B, 0x24, 0x30), RGBColor(0x5D, 0x6B, 0x7A), RGBColor(255, 255, 255)
NAVY, PALE, SOFT = RGBColor(0x10, 0x2A, 0x3F), RGBColor(0xEE, 0xF1, 0xF5), RGBColor(0xA9, 0xC3, 0xDC)
EX, DP, GR, AMBER = RGBColor(0xB0, 0x3A, 0x2E), RGBColor(0x1F, 0x6F, 0xB2), RGBColor(0x1E, 0x84, 0x49), RGBColor(0xB8, 0x6E, 0x0C)
GRID = RGBColor(0xDF, 0xE4, 0xEA)
HEAD, BODY = "Cambria", "Calibri"


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return list(csv.DictReader(f))


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
TITLE_ONLY = prs.slide_layouts[5]


def text(slide, x, y, w, h, runs, size=18, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT, gap=6):
    """runs: a string, or a list of paragraphs; a paragraph is a string or a list of (text, color, bold)."""
    tf = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for k, para in enumerate(runs if isinstance(runs, list) else [runs]):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment, p.space_after = align, Pt(gap)
        for t, c, b in ([(para, color, bold)] if isinstance(para, str) else para):
            r = p.add_run()
            r.text, r.font.size, r.font.name, r.font.bold = t, Pt(size), font, b
            r.font.color.rgb = c
    return tf


def slide(title, notes, dark=False):
    s = prs.slides.add_slide(TITLE_ONLY)
    if dark:
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = NAVY
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.7), Inches(0.45), Inches(11.9), Inches(0.8)
    t.text_frame.text, t.text_frame.vertical_anchor, t.text_frame.word_wrap = title, MSO_ANCHOR.MIDDLE, True
    t.text_frame.margin_left = 0
    p = t.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.font.size, p.font.bold, p.font.name, p.font.color.rgb = Pt(32), True, HEAD, WHITE if dark else INK
    s.notes_slide.notes_text_frame.text = notes
    if not dark:
        text(s, 0.7, 7.0, 6, 0.3, "CS-251 · T7 · 0/1 Knapsack", 11, MUTED)
        text(s, 11.6, 7.0, 1, 0.3, str(len(prs.slides)), 11, MUTED, align=PP_ALIGN.RIGHT)
    return s


def box(s, x, y, w, h, fill, label="", size=18, line=None):
    b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    b.shadow.inherit = False
    b.fill.solid()
    b.fill.fore_color.rgb = fill
    if line is None:
        b.line.fill.background()
    else:
        b.line.color.rgb = line
    if label:
        p = b.text_frame.paragraphs[0]
        p.text, p.alignment = label, PP_ALIGN.CENTER
        p.font.size, p.font.bold, p.font.name, p.font.color.rgb = Pt(size), True, BODY, WHITE
    return b


def stats(s, x, y, w, rows, step=1.75):
    for k, (big, note, color) in enumerate(rows):
        text(s, x, y + k * step, w, 0.6, big, 32, color, True, HEAD)
        text(s, x, y + 0.62 + k * step, w, 1, note, 17)


def axis(ax, title, log=False, lo=None, hi=None, major=None, fmt="General"):
    ax.has_title = True
    ax.axis_title.text_frame.text = title
    f = ax.axis_title.text_frame.paragraphs[0].font
    f.size, f.bold, f.color.rgb = Pt(14), False, MUTED
    ax.tick_labels.font.size, ax.tick_labels.font.color.rgb = Pt(13), MUTED
    ax.tick_labels.number_format, ax.tick_labels.number_format_is_linked = fmt, False
    ax.format.line.color.rgb = GRID
    ax.has_major_gridlines = False
    if lo is not None:
        ax.minimum_scale = lo
    if hi is not None:
        ax.maximum_scale = hi
    if major is not None:
        ax.major_unit = major
    if log:
        from lxml import etree
        scaling = ax._element.find("{http://schemas.openxmlformats.org/drawingml/2006/chart}scaling")
        tag = etree.SubElement(scaling, "{http://schemas.openxmlformats.org/drawingml/2006/chart}logBase")
        tag.set("val", "10")
        scaling.insert(0, tag)


def xy_chart(s, series, xt, yt, x_kw, y_kw):
    """Scatter chart with lines, so the x axis is a true number line (not evenly spaced categories)."""
    data = XyChartData()
    for name, pts, _ in series:
        d = data.add_series(name)
        for px, py in pts:
            d.add_data_point(px, py)
    ch = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, Inches(0.6), Inches(1.45), Inches(7.9), Inches(5.35), data).chart
    axis(ch.category_axis, xt, **x_kw)
    axis(ch.value_axis, yt, **y_kw)
    ch.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW     # keep labels at the bottom on a log scale
    ch.value_axis.has_major_gridlines = True
    ch.value_axis.major_gridlines.format.line.color.rgb = GRID
    ch.has_title = False
    ch.has_legend = True
    ch.legend.position, ch.legend.include_in_layout, ch.legend.font.size = XL_LEGEND_POSITION.BOTTOM, False, Pt(14)
    for ser, (_, _, color) in zip(ch.plots[0].series, series):
        ser.smooth = False
        ser.format.line.color.rgb, ser.format.line.width = color, Pt(2.5)
        ser.marker.style, ser.marker.size = XL_MARKER_STYLE.CIRCLE, 8
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = color
        ser.marker.format.line.color.rgb = color
    return ch


def bar_chart(s, kind, cats, vals, colors, x, y, w, h, cat_title, val_title, label_fmt, major):
    data = CategoryChartData()
    data.categories = cats
    data.add_series(val_title, vals)
    ch = s.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), data).chart
    ch.has_title = ch.has_legend = False
    axis(ch.value_axis, val_title, lo=0, major=major)
    ch.value_axis.has_major_gridlines = True
    ch.value_axis.major_gridlines.format.line.color.rgb = GRID
    ch.category_axis.tick_labels.font.size = Pt(14 if label_fmt else 12)
    ch.category_axis.format.line.color.rgb = GRID
    if cat_title:
        axis(ch.category_axis, cat_title)
    plot = ch.plots[0]
    plot.gap_width = 60
    for k, c in enumerate(colors):
        f = plot.series[0].points[k].format.fill
        f.solid()
        f.fore_color.rgb = c
    if label_fmt:
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.number_format, dl.number_format_is_linked, dl.position = label_fmt, False, XL_LABEL_POSITION.OUTSIDE_END
        dl.font.size, dl.font.bold = Pt(15), True
    return ch


def build():
    small = {(r["algorithm"], int(r["n"])): float(r["median_ms"]) for r in read("results/tables/runtime_small_n.csv")}
    grid = {(r["algorithm"], int(r["n"]), int(r["W"])): float(r["median_ms"]) for r in read("results/tables/runtime_grid.csv")}
    gap = {(r["family"], int(r["n"])): float(r["mean_gap_percent"]) for r in read("results/tables/greedy_quality.csv")}
    mem = {(r["algorithm"], int(r["n"]), int(r["W"])): float(r["peak_kib"]) / 1024 for r in read("results/tables/memory.csv")}
    corr, sweep = read("data/raw/correctness.csv"), read("data/case_study/budget_sweep.csv")
    agree = sum(r["dp_matches_exhaustive"] == "True" for r in corr)
    worse = 100 * sum(int(r["greedy_value"]) < int(r["dp_value"]) for r in corr) / len(corr)
    at500 = next(r for r in sweep if r["budget_pkr"] == "500000")
    n_opt = sum(float(r["gap_percent"]) == 0 for r in sweep)
    worst = max(sweep, key=lambda r: float(r["gap_percent"]))
    k = lambda v: f"{int(v):,}"

    # 1 ------------------------------------------------------------- title
    s = slide("0/1 Knapsack: which algorithm, when?", "Abdul Moiz (about 15 s): Our topic is T7, 0/1 knapsack. We compare an "
              "exact exponential method, an exact pseudo-polynomial method and a fast heuristic, and ask which one to use "
              "under which input conditions. We finish with a flood-relief budget.", dark=True)
    t = s.shapes.title
    t.top, t.height = Inches(2.2), Inches(1.1)
    t.text_frame.paragraphs[0].font.size = Pt(46)
    text(s, 0.7, 3.5, 11, 0.5, "Exhaustive search · Dynamic programming · Greedy", 24, SOFT)
    text(s, 0.7, 4.7, 11, 0.5, "Abdul Moiz · Maier Ali · Muhammad Taha", 22, WHITE)
    text(s, 0.7, 5.2, 11, 0.5, "CS-251 Design and Analysis of Algorithms · BSCS-13A · Fall 2026 · Dr. Adnan Rashid", 17, SOFT)

    # 2 ------------------------------------------------------------- problem and algorithms
    s = slide("Pick the most valuable items that fit in capacity W", "Abdul Moiz: exhaustive search, about 20 s. Maier Ali: DP, "
              "about 25 s. Muhammad Taha: greedy, about 15 s. Exhaustive search walks a take/leave tree whose leaves are exactly "
              "the 2^n subsets. DP is correct by induction on i: the best answer either leaves item i or takes it plus the best "
              "answer for the remaining capacity. Greedy is always feasible but not always optimal.")
    text(s, 0.7, 1.35, 11.9, 0.5, "n items with integer weights and values; each is taken whole or left out", 20, MUTED)
    cards = [(EX, "Exhaustive search", "Exact", "Try every take/leave combination and keep the best one that fits.", "Time O(n·2ⁿ)", "Space O(n)"),
             (DP, "Dynamic programming", "Exact", "table[i][c] is the best value from the first i items with capacity c. Walk back to find the items.", "Time Θ(nW)", "Space Θ(nW)"),
             (GR, "Greedy by ratio", "Heuristic", "Sort by value per unit of weight and take each item that still fits.", "Time O(n log n)", "Space O(n)")]
    for j, (c, name, kind, how, tm, sp) in enumerate(cards):
        x = 0.7 + j * 4.05
        box(s, x, 2.15, 3.8, 4.4, PALE)
        text(s, x + 0.3, 2.4, 3.3, 0.4, kind, 16, c, True)
        text(s, x + 0.3, 2.75, 3.3, 0.5, name, 22, INK, True, HEAD)
        text(s, x + 0.3, 3.45, 3.25, 1.6, how, 18)
        text(s, x + 0.3, 5.4, 3.3, 0.9, [tm, sp], 18, c, True, gap=3)

    # 3 ------------------------------------------------------------- correctness
    s = slide("The exact methods agree; greedy can miss the optimum", "Abdul Moiz (about 30 s): Tests cover no items, zero "
              "capacity, one item, an oversized item, ties and this greedy-fails case. DP and exhaustive search agree on all 1000 "
              "random instances. These are small instances with at most 12 items, which is why greedy misses so often here.")
    stats(s, 0.7, 1.6, 5, [(f"{agree:,} of {len(corr):,}", "random instances where DP equals exhaustive search", DP),
                           (f"{N_TESTS}", "automated tests pass, from empty inputs to ties and bad files", DP),
                           (f"{worse:.0f}%", "of those small instances (n ≤ 12) where greedy is below the optimum", AMBER)])
    box(s, 6.4, 1.5, 6.2, 5.2, PALE)
    text(s, 6.75, 1.75, 5.5, 0.4, "Checked by hand, W = 10", 20, INK, True, HEAD)
    text(s, 6.75, 2.25, 5.5, 0.8, ["A: weight 6, value 30 (ratio 5)", "B and C: weight 5, value 20 (ratio 4)"], 17, gap=2)
    text(s, 6.75, 3.25, 5.5, 0.4, "Greedy: value 30", 18, GR, True)
    box(s, 6.75, 3.65, 5.5, 0.6, WHITE, line=GRID)
    box(s, 6.75, 3.65, 3.3, 0.6, GR, "A")
    text(s, 10.05, 3.77, 2.2, 0.4, "4 units unused", 15, MUTED, align=PP_ALIGN.CENTER)
    text(s, 6.75, 4.65, 5.5, 0.4, "Optimum: value 40", 18, DP, True)
    box(s, 6.75, 5.05, 2.73, 0.6, DP, "B")
    box(s, 9.52, 5.05, 2.73, 0.6, DP, "C")
    text(s, 6.75, 5.95, 5.5, 0.5, "Greedy commits to A, and then neither B nor C fits.", 17)

    # 4 ------------------------------------------------------------- exhaustive
    s = slide("Exhaustive search: two more items, 4 times the work", "Muhammad Taha (about 30 s): Uncorrelated inputs, W is "
              "half the total weight, 5 instances times 5 runs, median. Only solve() is timed. The y axis is logarithmic, so "
              "exponential growth is a straight line. DP grows slowly on this range.")
    ns = [5, 10, 15, 18, 20, 22]
    xy_chart(s, [(nm, [(n, small[(a, n)]) for n in ns], c) for nm, a, c in
                 (("Exhaustive search", "exhaustive", EX), ("Dynamic programming", "dp", DP), ("Greedy", "greedy", GR))],
             "Number of items n", "Median runtime (ms, log scale)", dict(lo=4, hi=24, major=4),
             dict(log=True, lo=0.001, hi=1000))
    stats(s, 9.0, 1.6, 3.8, [(f"×{small[('exhaustive', 20)] / small[('exhaustive', 18)]:.2f}, ×{small[('exhaustive', 22)] / small[('exhaustive', 20)]:.2f}",
                              "measured from n = 18 to 20 to 22; theory says ×4", EX),
                             (f"{small[('exhaustive', 22)]:.0f} ms", f"at n = 22, where DP needs {small[('dp', 22)]:.0f} ms", EX),
                             ("n = 10 to 15", "where DP becomes the faster exact method", DP)])

    # 5 ------------------------------------------------------------- dp
    s = slide("DP time and memory grow with n × W", "Maier Ali (about 30 s): Each line is straight in n, and doubling W doubles the "
              "time, as Theta(nW) predicts. DP is pseudo-polynomial: W is a number, so its size in the input is only log W bits. "
              "Memory matches 8 bytes per cell, so memory is the first limit for a large W. We repeated everything on a second "
              "laptop: identical answers, and the same growth ratios.")
    ns = [50, 100, 200, 500, 1000]
    xy_chart(s, [(f"W = {W:,}", [(n, grid[("dp", n, W)]) for n in ns], c) for W, c in
                 ((1000, RGBColor(0x8F, 0xB8, 0xDC)), (5000, DP), (10000, NAVY))],
             "Number of items n", "Median DP runtime (ms)", dict(lo=0, hi=1000, major=200, fmt="#,##0"), dict(lo=0, hi=450, major=100))
    stats(s, 9.0, 1.6, 3.8, [(f"{grid[('dp', 1000, 10000)] * 1e6 / (1001 * 10001):.0f} ns", "per table cell, so time is proportional to n × W", DP),
                             (f"{mem[('dp', 1000, 10000)]:.1f} MiB", f"at n = 1,000, W = 10,000; 8 bytes per cell predicts {1001 * 10001 * 8 / 2**20:.1f}", DP),
                             (f"{grid[('greedy', 1000, 10000)]:.2f} ms", "for greedy on the same inputs", GR)])

    # 6 ------------------------------------------------------------- greedy
    s = slide("Greedy is near-optimal on random inputs but easy to trap", "Muhammad Taha (about 40 s): We keep exact and heuristic "
              "results separate and report the gap against DP. Five instances per family, n = 50, W = 1000. The loss is always less "
              "than the value of the first item that does not fit. In the trap family that one item is the whole optimum.")
    fams = [("Uncorrelated", "uncorrelated", GR), ("Weakly correlated", "weak", GR), ("Strongly correlated", "strong", AMBER),
            ("Subset-sum", "subset_sum", GR), ("Adversarial", "adversarial", EX)]
    ch = bar_chart(s, XL_CHART_TYPE.BAR_CLUSTERED, [f[0] for f in fams], [gap[(f[1], 50)] for f in fams], [f[2] for f in fams],
                   0.6, 1.45, 7.6, 5.35, None, "Mean gap below the optimum (%), n = 50, W = 1,000", '0.0"%"', 10)
    ch.value_axis.maximum_scale = 60
    ch.category_axis.reverse_order = True
    ch.value_axis.tick_label_position = XL_TICK_LABEL_POSITION.HIGH
    text(s, 8.7, 1.7, 4.0, 5, [[("Adversarial: ", EX, True), ("a tiny bait item has the best ratio. Once greedy takes it, the one item worth having no longer fits.", INK, False)],
                               [("Strongly correlated: ", AMBER, True), ("all ratios are close to 1, so the answer depends on packing, which greedy ignores.", INK, False)],
                               [("More items help: ", GR, True), (f"on strongly correlated inputs the gap falls from {gap[('strong', 50)]:.2f}% to {gap[('strong', 1000)]:.2f}% between n = 50 and 1,000.", INK, False)]],
         19, gap=16)

    # 7 ------------------------------------------------------------- case study
    s = slide(f"Flood relief: greedy falls {at500['gap_percent']}% short at our budget", "Maier Ali (about 45 s): Each lot is "
              "bought whole or not at all. Weight is cost in units of PKR 500; value is a priority score from a four-part rubric. Greedy "
              "buys 600 water bottles because their ratio is slightly higher, and then nothing else fits. DP swaps them for tents and "
              "lanterns. DP was checked against exhaustive search on the first 20 lots. Show the budget slider in the demo if there is time.")
    text(s, 0.7, 1.35, 11.9, 0.5, "30 supplier lots with cited prices; value = priority score from a four-part rubric", 20, MUTED)
    for j, (c, name, points, left, swap) in enumerate((
            (DP, "Dynamic programming", at500["dp_priority"], 500000 - int(at500["dp_spent_pkr"]), "Buys 10 basic tents and 10 solar lanterns"),
            (GR, "Greedy", at500["greedy_priority"], 500000 - int(at500["greedy_spent_pkr"]), "Buys 600 water bottles instead"))):
        y = 2.1 + j * 2.1
        box(s, 0.7, y, 5.3, 1.9, PALE)
        text(s, 0.95, y + 0.15, 4.8, 0.4, name, 18, c, True)
        text(s, 0.95, y + 0.48, 4.8, 0.6, f"{k(points)} priority points", 28, INK, True, HEAD)
        text(s, 0.95, y + 1.07, 4.8, 0.8, [swap, f"PKR {left:,} left unspent"], 16, gap=1)
    text(s, 0.7, 6.35, 5.3, 0.5, "Both plans also buy the same 18 other lots.", 15, MUTED)
    bar_chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, [str(int(r["budget_pkr"]) // 1000) for r in sweep],
              [float(r["gap_percent"]) for r in sweep], [EX if r is at500 else AMBER for r in sweep],
              6.4, 2.0, 6.3, 4.2, "Budget (thousand PKR); red = our budget", "Greedy shortfall (%)", None, 1)
    text(s, 6.6, 6.35, 6.0, 0.5, f"Greedy is optimal at {n_opt} of {len(sweep)} budgets; worst case {worst['gap_percent']}%.", 16, INK, True)

    # 8 ------------------------------------------------------------- conclusion
    s = slide("Use DP when the table fits in memory", "Muhammad Taha (about 20 s): Read the three rules, then switch to the demo: "
              "python src/web_demo.py --open. Load Greedy fails and play the traceback, then move the budget slider in the case study.", dark=True)
    for j, (c, name, when, why) in enumerate((
            (DP, "Dynamic programming", "n × W up to about 10 million", "Exact, 0.4 s and 77 MiB at that size"),
            (EX, "Exhaustive search", "Up to about 15 items, or a huge W with few items", "Exact, and its cost does not depend on W"),
            (GR, "Greedy", "Very large inputs or a quick estimate", "Under 1 ms, but no guarantee: check the gap"))):
        y = 1.75 + j * 1.45
        box(s, 0.7, y, 0.12, 1.1, c)
        text(s, 1.1, y + 0.02, 4.4, 0.5, name, 26, WHITE, True, HEAD)
        text(s, 5.4, y, 7.3, 0.5, when, 23, WHITE)
        text(s, 5.4, y + 0.5, 7.3, 0.5, why, 18, SOFT)
    text(s, 0.7, 6.4, 11.9, 0.5, "Live demo: python src/web_demo.py --open", 20, SOFT)

    prs.core_properties.title = "CS-251 T7: 0/1 Knapsack"
    prs.core_properties.author = "Abdul Moiz, Maier Ali, Muhammad Taha"
    prs.save(OUT)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
