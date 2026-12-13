# CS-251 T7 0/1 Knapsack
# Owner: Maier Ali
# Purpose: shared problem model. Every algorithm reads the same Instance
# and returns the same Result, so all comparisons use identical inputs.
"""Shared input format, instance model and result model.

Input file format (plain text):
    # lines starting with '#' are comments; blank lines are ignored
    n W                      first data line: number of items, capacity
    weight value [label]     one line per item; label is optional free text

Weights must be positive integers, values non-negative integers,
and W a non-negative integer.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Instance:
    weights: List[int]
    values: List[int]
    capacity: int
    labels: List[str] = field(default_factory=list)
    name: str = ""

    @property
    def n(self) -> int:
        return len(self.weights)

    def validate(self) -> None:
        if len(self.weights) != len(self.values):
            raise ValueError("weights and values must have the same length")
        if self.labels and len(self.labels) != len(self.weights):
            raise ValueError("labels must be empty or one per item")
        if not isinstance(self.capacity, int) or self.capacity < 0:
            raise ValueError("capacity must be a non-negative integer")
        for i, (w, v) in enumerate(zip(self.weights, self.values)):
            if not isinstance(w, int) or w <= 0:
                raise ValueError(f"item {i}: weight must be a positive integer")
            if not isinstance(v, int) or v < 0:
                raise ValueError(f"item {i}: value must be a non-negative integer")


@dataclass
class Result:
    algorithm: str
    items: List[int]          # chosen item indices, sorted ascending
    total_value: int
    total_weight: int


def make_result(algorithm: str, inst: Instance, chosen: List[int]) -> Result:
    """Build a Result from chosen indices, recomputing the totals."""
    chosen = sorted(chosen)
    return Result(
        algorithm=algorithm,
        items=chosen,
        total_value=sum(inst.values[i] for i in chosen),
        total_weight=sum(inst.weights[i] for i in chosen),
    )


def is_feasible(inst: Instance, res: Result) -> bool:
    """True if the result uses each item at most once, fits, and its totals are right."""
    if len(set(res.items)) != len(res.items):
        return False
    if any(i < 0 or i >= inst.n for i in res.items):
        return False
    weight = sum(inst.weights[i] for i in res.items)
    value = sum(inst.values[i] for i in res.items)
    return weight <= inst.capacity and weight == res.total_weight and value == res.total_value


def read_instance(path: str) -> Instance:
    with open(path, encoding="utf-8") as f:
        lines = [ln.strip() for ln in f]
    data = [ln for ln in lines if ln and not ln.startswith("#")]
    if not data:
        raise ValueError(f"{path}: file has no data")
    header = data[0].split()
    if len(header) != 2:
        raise ValueError(f"{path}: first line must be 'n W'")
    n, capacity = int(header[0]), int(header[1])
    if len(data) - 1 != n:
        raise ValueError(f"{path}: header says {n} items but found {len(data) - 1}")
    weights, values, labels = [], [], []
    for ln in data[1:]:
        parts = ln.split(maxsplit=2)
        if len(parts) < 2:
            raise ValueError(f"{path}: bad item line: {ln!r}")
        weights.append(int(parts[0]))
        values.append(int(parts[1]))
        labels.append(parts[2] if len(parts) == 3 else "")
    if not any(labels):
        labels = []
    inst = Instance(weights, values, capacity, labels, name=path)
    inst.validate()
    return inst


def write_instance(path: str, inst: Instance, comment: Optional[str] = None) -> None:
    with open(path, "w", encoding="utf-8") as f:
        if comment:
            for line in comment.splitlines():
                f.write(f"# {line}\n")
        f.write(f"{inst.n} {inst.capacity}\n")
        for i in range(inst.n):
            label = f" {inst.labels[i]}" if inst.labels else ""
            f.write(f"{inst.weights[i]} {inst.values[i]}{label}\n")
