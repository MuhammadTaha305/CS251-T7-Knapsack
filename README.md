# CS-251 Semester Project: T7 0/1 Knapsack

**Which knapsack algorithm suits which inputs, and why?** We compare exhaustive search, dynamic programming and a
value-to-weight greedy heuristic, using correctness tests, controlled experiments and a flood-relief budget case study.

Group XX · BSCS-13A · Fall 2026 · Submitted to Dr. Adnan Rashid · Coordinator: Abdul Moiz

| Member | Reg. no. | Contribution |
| --- | --- | --- |
| Abdul Moiz | 465932 | Exhaustive search (`src/exhaustive.py`), correctness tests (`tests/`), README |
| Maier Ali | 481889 | Dynamic programming (`src/dp.py`), command-line interface (`src/run_algorithm.py`, `src/knapsack_io.py`), case study (`src/case_study.py`, `src/build_case_study.py`) |
| Muhammad Taha | 467244 | Greedy (`src/greedy.py`), instance generator (`src/generator.py`), experiments (`src/experiments.py`), graphs (`src/plots.py`) |

## Deliverables

| What | Where |
| --- | --- |
| Final report (7 pages) | `report/CS251_T7_Knapsack_Report.pdf` (rebuild: `python report/make_report.py`) |
| Presentation (8 slides, speaker notes) | `report/CS251_T7_Knapsack_Slides.pptx` (rebuild: `python report/make_slides.py`) |
| Source code | `src/` |
| Correctness tests and hand-checkable inputs | `tests/`, `tests/cases/` |
| Raw experiment results and environment | `data/raw/`; repeat run on a second laptop in `data/replication_windows/` |
| Case-study input, sources and validated output | `data/case_study/` |
| Figures and summary tables | `results/figures/`, `results/tables/` |

## Key results

| Question | Answer | Evidence |
| --- | --- | --- |
| Are the exact methods correct? | DP equals exhaustive search on 1000/1000 random instances; all 402 tests pass | `data/raw/correctness.csv`, `pytest tests/` |
| How fast does exhaustive search grow? | ×4 per two extra items; 400 ms at n = 22 | Fig. 1 |
| How does DP scale? | Linear in n and in W (≈ 40 ns per cell); 77 MiB at n = 1000, W = 10,000 | Fig. 2, 3, 4 |
| How good is greedy? | On average < 2% below optimal on random families; ≈ 50% below on adversarial inputs | Fig. 5 |
| Do results hold on another machine? | Same 2,325 answers; growth ratios match theory on both laptops | `results/tables/replication.csv` |
| Case study | DP buys 20 relief lots for PKR 498,500; greedy falls 2.90% short at that budget and up to 3.98% at others | Fig. 6, `data/case_study/output.txt` |

## Folder layout

```
src/        algorithms, shared input reader, generator, experiment runner, plots, CLI, case study, web demo
tests/      pytest correctness tests; tests/cases/ holds hand-checkable inputs
data/       raw/ = raw result CSVs + environment.txt; case_study/ = case-study input, sources and output
results/    figures/ and tables/ generated from the raw CSVs
report/     final PDF report, slides, report generator, demo screenshot
```

## Setup (Python 3.9 or newer)

```
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`requirements.txt` lists matplotlib and pytest (needed) and reportlab and python-pptx (only to rebuild the report and slides).

## Input file format

```
# comment lines start with '#'
n W                      number of items, capacity
weight value [label]     one line per item; label is optional
```

Weights are positive integers, values non-negative integers, W a non-negative integer.

## Running one algorithm (standard command-line form)

```
python src/run_algorithm.py --algorithm <exhaustive|dp|greedy> --input <file> [--memory]
```

Example: `python src/run_algorithm.py --algorithm greedy --input tests/cases/greedy_fails.txt`

Prints the algorithm, input size, chosen items, total value and weight, a feasibility check, runtime,
and (with `--memory`) peak memory measured in a separate run.

Make a random input file: `python src/generator.py --family strong --n 50 --seed 1 --out my_input.txt`

## Browser demo (optional)

```
python src/web_demo.py --open    # opens http://localhost:8000
```

![Solver tab: the three algorithms side by side with the DP table](report/assets/demo_screenshot.png)

![Case-study tab: DP and greedy plans at any budget](report/assets/demo_case_study.png)

A local page for the live demonstration, with three tabs.

- **Solver.** Load a preset (textbook, greedy-fails, case study) or generate any
family, edit items and W, and run all three algorithms side by side. It shows each algorithm's value,
capacity use and runtime, says why greedy fell short, draws the DP table for small inputs and plays the
traceback step by step.
- **Flood-relief case study.** Move the budget slider to re-solve the 30 lots and see where the two plans differ.
- **Experiment results.** The figures and the final recommendation.

Standard library only; the page calls the same `exhaustive.py`, `dp.py` and `greedy.py`
used everywhere else, and listens on 127.0.0.1 only. The brief awards no marks for a GUI, so the command
line remains the main interface.

## Running the tests

```
pytest tests/
```

402 tests: no items, zero capacity, one item, an exact fit, an oversized item, ties, the greedy tie rule, a
greedy-fails case, a textbook case, 300 random DP-vs-exhaustive cross-checks, the generator, the file reader,
malformed files, the greedy loss bound, the command line, the case-study rebuild and the demo server.

## Reproducing the experiments

```
python src/experiments.py --exp all --quick    # smoke test, about 10 seconds, writes data/raw_quick/
python src/experiments.py --exp all            # full run, a few minutes, writes data/raw/
python src/plots.py                            # figures -> results/figures, tables -> results/tables
```

`python src/plots.py --raw data/raw_quick` plots the smoke-test results instead, but it overwrites
`results/`; run `python src/plots.py` again before rebuilding the report.

Settings (from the proposal): exhaustive at n = 5, 10, 15, 18, 20, 22; DP and greedy at
n = 50, 100, 200, 500, 1000 and W = 1000, 5000, 10000; five families (uncorrelated, weak, strong,
subset_sum, adversarial); 5 instances per setting (seeds 0-4) x 5 timed runs; median reported;
60 s limit per run. Only `solve()` is timed (perf_counter_ns, garbage collector paused);
generation, file I/O and plotting are not. Peak memory uses tracemalloc in separate runs.

To repeat the run on another computer and compare it with ours:

```
python src/experiments.py --exp all --out data/my_run
python src/compare_runs.py --second data/my_run
```

| Raw file | Contents |
| --- | --- |
| `correctness.csv` | 1,000 random small instances: DP vs exhaustive, feasibility, greedy <= DP |
| `exhaustive_n.csv` | all three algorithms on small n |
| `grid.csv` | DP and greedy over n x W |
| `quality.csv` | greedy vs DP optimality gap per family |
| `memory.csv` | peak memory per algorithm and setting |
| `environment.txt` | machine, OS, Python and library versions, settings |

## Case study: flood-relief supplies under a budget

```
python src/build_case_study.py                                         # packages.csv -> packages.txt
python src/case_study.py --input data/case_study/packages.txt --sweep  # solve, validate, budget sweep
```

30 supplier lots (for example 50 mosquito nets or 1000 ORS sachets), each bought whole or not at all.
Weight = lot cost in units of PKR 500 (rounded up); value = priority 1-100 from a four-part rubric (urgency,
reach, gap, logistics); budget PKR 500,000 = W of 1000. Prices come from 13 cited public sources; see
`data/case_study/SOURCES.md` for the scenario, rubric, assumptions and every source. The run validates DP
against exhaustive search on the first 20 lots and writes `data/case_study/output.txt`; `--sweep` re-solves
at budgets PKR 50,000-600,000 (`budget_sweep.csv`, `results/figures/fig6_case_study_budget.png`).

## Submission package

```
python make_package.py --group 07        # writes CS251_Project_Group07_T7.zip next to this folder
```

Collects README, `src/`, `tests/`, `data/`, `report/`, `results/` and `requirements.txt` into the archive
name the brief asks for (`CS251_Project_GroupXX_TopicID.zip`).

## Environment

Experiments were run on an Apple Silicon laptop (arm64), macOS 26.6.1, CPython 3.14.6, matplotlib 3.11.2;
full details in `data/raw/environment.txt`. The repeat run used an HP OmniBook X Flip 14 (Intel Core Ultra 7
256V, 16 GiB RAM), Windows 11, CPython 3.14.2; see `data/replication_windows/environment.txt`.

## Use of AI assistance

With Dr. Adnan Rashid's verbal permission, the group used an AI assistant (Claude, by Anthropic) for part of
this project: the case-study price research, data files and draft rubric scores (`data/case_study/`, `src/build_case_study.py`,
the `--sweep` option of `src/case_study.py`), the optional browser demo (`src/web_demo.py`, `src/web/`), the
extra tests, the second-machine comparison (`src/compare_runs.py`), the command-line error messages, the final report (including its written correctness and complexity sections,
`report/make_report.py`) and the presentation slides (`report/make_slides.py`). The algorithms, CLI, generator, experiment runner,
plots and the original tests were written by the group. Each member has reviewed the work for their own
part and is prepared to explain it in the viva.

## Sources

- Case-study prices: S1-S13 in `data/case_study/SOURCES.md`.
- T. H. Cormen, C. E. Leiserson, R. L. Rivest, C. Stein, *Introduction to Algorithms*, 4th ed., MIT Press, 2022.
- J. Kleinberg, É. Tardos, *Algorithm Design*, Pearson, 2006, §6.4.
- D. Pisinger, "Where are the hard knapsack problems?", *Computers & Operations Research* 32(9), 2005.
- Libraries: matplotlib (figures), pytest (tests), reportlab (report PDF), python-pptx (slides).
