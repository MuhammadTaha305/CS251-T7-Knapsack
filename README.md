# CS-251 Semester Project: T7 0/1 Knapsack

Which knapsack algorithm suits which inputs, and why? We compare exhaustive search, dynamic programming (DP)
and a greedy heuristic.

Group XX · BSCS-13A · Fall 2026 · Submitted to Dr. Adnan Rashid

| Member | Reg. no. | Contribution |
| --- | --- | --- |
| Abdul Moiz (coordinator) | 465932 | Exhaustive search, correctness tests, README |
| Maier Ali | 481889 | Dynamic programming, command-line interface, case study |
| Muhammad Taha | 467244 | Greedy, instance generator, experiments, graphs |

## Setup

Needs Python 3.9 or newer.

```
pip install -r requirements.txt
```

## How to run

Run these from the project folder.

| Task | Command |
| --- | --- |
| Run one algorithm | `python src/run_algorithm.py --algorithm dp --input tests/cases/textbook.txt` |
| Run the tests | `pytest tests/` |
| Run the experiments (a few minutes) | `python src/experiments.py --exp all` |
| Make the figures and tables | `python src/plots.py` |
| Run the case study | `python src/case_study.py --input data/case_study/packages.txt --sweep` |
| Open the browser demo | `python src/web_demo.py --open` |

`--algorithm` can be `exhaustive`, `dp` or `greedy`. Add `--memory` to measure peak memory.

An input file has `n W` on the first line, then one `weight value [label]` line per item. Lines starting with
`#` are comments.

![Browser demo: the three algorithms side by side](report/assets/demo_screenshot.png)

## Algorithms and complexity

| Algorithm | Result | Time | Space | File |
| --- | --- | --- | --- | --- |
| Exhaustive search | exact | O(n·2ⁿ) | O(n) | `src/exhaustive.py` |
| Dynamic programming | exact | Θ(nW) | Θ(nW) | `src/dp.py` |
| Greedy by value/weight | heuristic | O(n log n) | O(n) | `src/greedy.py` |

The report explains these bounds and why the algorithms are correct.

## Correctness evidence

- 402 tests pass. They cover hand-checked cases, ties, bad input and random cross-checks.
- DP equals exhaustive search on all 1,000 random instances in `data/raw/correctness.csv`.

## Experimental setup

- **Inputs:** five families (uncorrelated, weak, strong, subset-sum, adversarial).
- **Sizes:** exhaustive n = 5 to 22; DP and greedy n = 50 to 1,000 with W = 1,000, 5,000 and 10,000.
- **Timing:** 5 instances (seeds 0 to 4) × 5 runs, median reported, 60 s limit. Only the algorithm is timed.
- **Machines:** an Apple Silicon laptop, repeated on an HP OmniBook X Flip 14. Details are in
  `data/raw/environment.txt` and `data/replication_windows/environment.txt`. `python src/compare_runs.py` compares them.

## Results

- **Exhaustive search** takes about 4 times longer for every two extra items. Use it up to about 15 items.
- **DP** is exact, and its time and memory grow with n × W. Use it whenever the table fits in memory.
- **Greedy** takes under 1 ms. It is within 2% of the optimum on average on random inputs, but loses about 50% on
  adversarial ones.
- **Case study:** with PKR 500,000 for flood relief, DP picks 20 lots worth 1,205 priority points. Greedy gets
  1,170, which is 2.90% less.

## Folders

| Folder | Contents |
| --- | --- |
| `src/` | source code |
| `tests/` | tests and small sample inputs |
| `data/` | raw results and case-study data (prices and sources in `data/case_study/SOURCES.md`) |
| `results/` | figures and tables |
| `report/` | final report and slides |

## Sources

Cormen et al., *Introduction to Algorithms* (4th ed., 2022); Kleinberg and Tardos, *Algorithm Design* (2006);
Pisinger, "Where are the hard knapsack problems?" (2005). Libraries: matplotlib, pytest, reportlab, python-pptx.
