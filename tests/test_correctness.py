# CS-251 T7 0/1 Knapsack
# Owner: Abdul Moiz
# Purpose: correctness tests. Run with:  pytest tests/
"""Hand-checked cases first, then random cross-checks.

Hand-checked cases (from the proposal): no items, zero capacity, one item,
an oversized item, ties, and a case where greedy fails. Each expected
answer can be worked out on paper.
"""
import os
import random

import pytest

import dp
import exhaustive
import greedy
from generator import FAMILIES, generate
from knapsack_io import Instance, is_feasible, read_instance, write_instance

EXACT = [exhaustive.solve, dp.solve]
ALL = [exhaustive.solve, dp.solve, greedy.solve]
CASES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cases")


def inst(weights, values, W):
    return Instance(list(weights), list(values), W)


# ------------------------------------------------------- hand-checked cases

@pytest.mark.parametrize("solve", ALL)
def test_no_items(solve):
    r = solve(inst([], [], 10))
    assert r.items == [] and r.total_value == 0 and r.total_weight == 0


@pytest.mark.parametrize("solve", ALL)
def test_zero_capacity(solve):
    r = solve(inst([1, 2], [5, 6], 0))
    assert r.items == [] and r.total_value == 0


@pytest.mark.parametrize("solve", ALL)
def test_one_item_fits(solve):
    r = solve(inst([3], [7], 5))
    assert r.items == [0] and r.total_value == 7 and r.total_weight == 3


@pytest.mark.parametrize("solve", ALL)
def test_one_item_exact_fit(solve):
    r = solve(inst([5], [7], 5))
    assert r.items == [0] and r.total_weight == 5


@pytest.mark.parametrize("solve", ALL)
def test_oversized_item_ignored(solve):
    # Item 0 (weight 11) can never fit in W = 10.
    r = solve(inst([11, 4], [100, 3], 10))
    assert r.items == [1] and r.total_value == 3


@pytest.mark.parametrize("solve", EXACT)
def test_ties_give_the_optimal_value(solve):
    # Three equal items, room for two: any two give the optimum of 10.
    r = solve(inst([4, 4, 4], [5, 5, 5], 8))
    assert r.total_value == 10 and len(r.items) == 2


def test_greedy_tie_rule():
    # Equal ratio 2: higher value first, so item 1 (w 4, v 8) is taken before item 0.
    r = greedy.solve(inst([2, 4], [4, 8], 4))
    assert r.items == [1]


def test_greedy_fails_case():
    # A: 6 kg, 30   B: 5 kg, 20   C: 5 kg, 20   W = 10
    # Optimum is B + C = 40. Greedy takes A (best ratio) and then nothing fits: 30.
    case = inst([6, 5, 5], [30, 20, 20], 10)
    assert exhaustive.solve(case).total_value == 40
    assert dp.solve(case).items == [1, 2]
    g = greedy.solve(case)
    assert g.items == [0] and g.total_value == 30


def test_classic_textbook_case():
    # Weights 10, 20, 30; values 60, 100, 120; W = 50  ->  items 1 + 2 = 220.
    case = inst([10, 20, 30], [60, 100, 120], 50)
    for solve in EXACT:
        r = solve(case)
        assert r.total_value == 220 and r.items == [1, 2]


def test_case_files_from_disk():
    case = read_instance(os.path.join(CASES, "greedy_fails.txt"))
    assert dp.solve(case).total_value == 40
    assert greedy.solve(case).total_value == 30


# ------------------------------------------------------- random cross-checks

@pytest.mark.parametrize("seed", range(300))
def test_dp_matches_exhaustive(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 12)
    family = rng.choice(FAMILIES if n >= 2 else FAMILIES[:-1])
    case = generate(family, n, seed, R=rng.choice([5, 20, 100]))
    ex, d, g = exhaustive.solve(case), dp.solve(case), greedy.solve(case)
    assert d.total_value == ex.total_value
    assert all(is_feasible(case, r) for r in (ex, d, g))
    assert g.total_value <= d.total_value


def test_adversarial_family_hurts_greedy():
    case = generate("adversarial", 20, seed=1, capacity=1000)
    best, g = dp.solve(case).total_value, greedy.solve(case).total_value
    assert best == 1000 and g < 0.6 * best


# ------------------------------------------------------- generator and I/O

def test_generator_is_repeatable():
    a = generate("strong", 30, seed=7, R=100)
    b = generate("strong", 30, seed=7, R=100)
    assert (a.weights, a.values, a.capacity) == (b.weights, b.values, b.capacity)


def test_file_round_trip(tmp_path):
    original = Instance([3, 4], [5, 6], 7, labels=["food pack", "water"])
    path = tmp_path / "x.txt"
    write_instance(str(path), original, comment="test")
    back = read_instance(str(path))
    assert (back.weights, back.values, back.capacity, back.labels) == ([3, 4], [5, 6], 7, ["food pack", "water"])


@pytest.mark.parametrize("bad", [
    Instance([0], [1], 5),       # zero weight
    Instance([2], [-1], 5),      # negative value
    Instance([2], [1], -1),      # negative capacity
    Instance([2, 3], [1], 5),    # length mismatch
])
def test_invalid_instances_rejected(bad):
    with pytest.raises(ValueError):
        bad.validate()


# ------------------------------------------------------- case study and demo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_case_study_file_matches_csv(tmp_path):
    # Rebuilding packages.txt from packages.csv must give the committed file's numbers.
    import subprocess
    import sys
    out = tmp_path / "packages.txt"
    subprocess.run([sys.executable, os.path.join(ROOT, "src", "build_case_study.py"), "--out", str(out)],
                   check=True, capture_output=True)
    built = read_instance(str(out))
    committed = read_instance(os.path.join(ROOT, "data", "case_study", "packages.txt"))
    assert (built.weights, built.values, built.capacity) == (committed.weights, committed.values, committed.capacity)
    assert built.capacity == 1000 and built.n == 30


def test_case_study_exact_methods_agree():
    full = read_instance(os.path.join(ROOT, "data", "case_study", "packages.txt"))
    first20 = Instance(full.weights[:20], full.values[:20], full.capacity)
    assert dp.solve(first20).total_value == exhaustive.solve(first20).total_value
    best = dp.solve(full)
    assert is_feasible(full, best) and best.total_weight <= 1000


def test_demo_api_uses_the_same_solvers():
    import web_demo
    out = web_demo.solve_all(inst([6, 5, 5], [30, 20, 20], 10))
    r = out["results"]
    assert r["dp"]["value"] == r["exhaustive"]["value"] == 40 and r["greedy"]["value"] == 30
    assert out["table"][3][10] == 40                       # table view is sent for small inputs
    big = web_demo.solve_all(generate("uncorrelated", 25, seed=0, R=10))
    assert "skipped" in big["results"]["exhaustive"]       # exhaustive refused above n = 22
