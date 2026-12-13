# CS-251 Semester Project: T7 0/1 Knapsack

Group XX · BSCS-13A · Fall 2026 · Coordinator: Abdul Moiz

| Member | Reg. no. | Contribution |
| --- | --- | --- |
| Abdul Moiz | 465932 | Exhaustive search (`src/exhaustive.py`), correctness tests (`tests/`), README |
| Maier Ali | 481889 | Dynamic programming (`src/dp.py`), command-line interface (`src/run_algorithm.py`, `src/knapsack_io.py`), case study (`src/case_study.py`) |
| Muhammad Taha | 467244 | Greedy (`src/greedy.py`), instance generator (`src/generator.py`), experiments (`src/experiments.py`), graphs (`src/plots.py`) |

## Folder layout

```
src/        algorithms, shared input reader, generator, experiment runner, plots, CLI
tests/      pytest correctness tests; tests/cases/ holds hand-checkable inputs
data/       raw/ = raw result CSVs + environment.txt; case_study/ = case-study input and output
results/    figures/ and tables/ generated from the raw CSVs
report/     final PDF report and slides
```

## Setup (Python 3.9 or newer)

```
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Input file format

```
# comment lines start with '#'
n W                      number of items, capacity
weight value [label]     one line per item; label is optional
```

Weights are positive integers, values non-negative integers, W a non-negative integer.

## Running one algorithm

```
python src/run_algorithm.py --algorithm <exhaustive|dp|greedy> --input <file> [--memory]
```

Example: `python src/run_algorithm.py --algorithm greedy --input tests/cases/greedy_fails.txt`

Prints the algorithm, input size, chosen items, total value and weight, a feasibility check, runtime,
and (with `--memory`) peak memory measured in a separate run.

Make a random input file: `python src/generator.py --family strong --n 50 --seed 1 --out my_input.txt`

## Running the tests

```
pytest tests/
```

Covers no items, zero capacity, one item, an oversized item, ties, a greedy-fails case, a textbook case,
300 random DP-vs-exhaustive cross-checks, the generator and the file reader.

## Reproducing the experiments

```
python src/experiments.py --exp all --quick    # smoke test, about 10 seconds, writes data/raw_quick/
python src/experiments.py --exp all            # full run, a few minutes, writes data/raw/
python src/plots.py                            # figures -> results/figures, tables -> results/tables
```

Settings (from the proposal): exhaustive at n = 5, 10, 15, 18, 20, 22; DP and greedy at
n = 50, 100, 200, 500, 1000 and W = 1000, 5000, 10000; five families (uncorrelated, weak, strong,
subset_sum, adversarial); 5 instances per setting (seeds 0-4) x 5 timed runs; median reported;
60 s limit per run. Only `solve()` is timed (perf_counter_ns, garbage collector paused);
generation, file I/O and plotting are not. Peak memory uses tracemalloc in separate runs.

| Raw file | Contents |
| --- | --- |
| `correctness.csv` | 1,000 random small instances: DP vs exhaustive, feasibility, greedy <= DP |
| `exhaustive_n.csv` | all three algorithms on small n |
| `grid.csv` | DP and greedy over n x W |
| `quality.csv` | greedy vs DP optimality gap per family |
| `memory.csv` | peak memory per algorithm and setting |
| `environment.txt` | machine, OS, Python and library versions, settings |

## Case study

```
python src/case_study.py --input data/case_study/packages.txt
```

Budget PKR 500,000 = W of 1000 (costs in units of PKR 500); values are priority scores 1-100.
Validates DP against exhaustive search on the first 20 packages and writes `data/case_study/output.txt`.

`data/case_study/packages_PLACEHOLDER.txt` shows the format only. Its prices are NOT real:
replace them with cited prices before submitting.

## Environment

See `data/raw/environment.txt` after a full run; add the laptop model, CPU and RAM by hand.

## Sources

TODO: price sources for the case study; any references used in the report.
