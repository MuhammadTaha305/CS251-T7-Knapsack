# CS-251 T7 0/1 Knapsack
# Owner: Muhammad Taha
# Purpose: instance generator for the five input families, with fixed seeds.
"""Random instance generator.

Families (R = largest weight):
  uncorrelated  weight ~ U[1, R], value ~ U[1, R], drawn independently
  weak          weight ~ U[1, R], value ~ weight + U[-R/10, R/10] (at least 1)
  strong        weight ~ U[1, R], value = weight + R/10
  subset_sum    weight ~ U[1, R], value = weight
  adversarial   built so ratio-greedy picks badly (see make_adversarial)

Capacity: a fixed W if given, otherwise half of the total weight.
The same (family, n, R, W, seed) always produces the same instance.

Run directly to write an instance file:
  python src/generator.py --family strong --n 50 --seed 1 --out tests/cases/strong50.txt
"""
from __future__ import annotations

import argparse
import random
from typing import Optional

from knapsack_io import Instance, write_instance

FAMILIES = ["uncorrelated", "weak", "strong", "subset_sum", "adversarial"]


def make_adversarial(n: int, rng: random.Random, capacity: int) -> Instance:
    """One 'bait' item, one 'big' item, and n - 2 poor 'filler' items.

    bait:    weight 1, value 2              (ratio 2, the best)
    big:     weight W, value W              (ratio 1; alone it is optimal)
    fillers: weight in (W/2, W-1], value = weight // 2   (ratio about 0.5)

    Greedy takes the bait first, after which the big item no longer fits,
    so greedy ends with the bait plus at most one filler: roughly W/2.
    The optimum is the big item alone, with value W.
    """
    W = max(capacity, 4)
    weights, values = [1, W], [2, W]
    for _ in range(n - 2):
        wt = rng.randint(W // 2 + 1, W - 1)
        weights.append(wt)
        values.append(wt // 2)
    # Shuffle so the bait and big item are not always at the same positions.
    order = list(range(len(weights)))
    rng.shuffle(order)
    return Instance([weights[i] for i in order], [values[i] for i in order], W)


def generate(family: str, n: int, seed: int, R: int = 1000,
             capacity: Optional[int] = None) -> Instance:
    if family not in FAMILIES:
        raise ValueError(f"unknown family {family!r}; choose from {FAMILIES}")
    if n < 0 or R < 1:
        raise ValueError("n must be >= 0 and R >= 1")
    rng = random.Random(f"{family}-{n}-{R}-{capacity}-{seed}")

    if family == "adversarial":
        if n < 2:
            raise ValueError("adversarial family needs n >= 2")
        inst = make_adversarial(n, rng, capacity if capacity is not None else R)
        inst.name = f"adversarial_n{n}_W{inst.capacity}_s{seed}"
        return inst

    spread = max(1, R // 10)
    weights, values = [], []
    for _ in range(n):
        wt = rng.randint(1, R)
        if family == "uncorrelated":
            val = rng.randint(1, R)
        elif family == "weak":
            val = max(1, wt + rng.randint(-spread, spread))
        elif family == "strong":
            val = wt + spread
        else:  # subset_sum
            val = wt
        weights.append(wt)
        values.append(val)

    cap = capacity if capacity is not None else sum(weights) // 2
    inst = Instance(weights, values, cap, name=f"{family}_n{n}_W{cap}_s{seed}")
    inst.validate()
    return inst


def main() -> None:
    p = argparse.ArgumentParser(description="Write one random knapsack instance to a file.")
    p.add_argument("--family", choices=FAMILIES, required=True)
    p.add_argument("--n", type=int, required=True)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--R", type=int, default=1000, help="largest weight (default 1000)")
    p.add_argument("--W", type=int, default=None, help="capacity (default: half the total weight)")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    inst = generate(a.family, a.n, a.seed, a.R, a.W)
    write_instance(a.out, inst, comment=f"generated: family={a.family} n={a.n} R={a.R} seed={a.seed}")
    print(f"wrote {a.out}: n={inst.n}, W={inst.capacity}")


if __name__ == "__main__":
    main()
