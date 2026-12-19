# CS-251 T7 0/1 Knapsack
# Owner: Maier Ali (interface)
# Purpose: optional browser front end for demonstrations. No extra packages needed.
"""Local web demo: edit an instance in the browser and compare the three algorithms.

  python src/web_demo.py            then open http://localhost:8000
  python src/web_demo.py --port 9000

The page only draws things. Every answer comes from the same Python solvers
used by the command line, the tests and the experiments (exhaustive.py, dp.py,
greedy.py), called through a small JSON API:

  GET  /api/presets             list of ready-made instances
  GET  /api/preset?name=...     one preset (or a generated instance:
                                name=random&family=strong&n=12&seed=0&R=30)
  GET  /figures/<name>.png      a figure from results/figures
  POST /api/solve               {"weights": [...], "values": [...], "capacity": W,
                                 "labels": [...]}  ->  results of all three algorithms

The server listens on 127.0.0.1 only, so it is not reachable from other machines.
The course brief gives no marks for a GUI; this exists only to make the live
demonstration easier to follow. The command line remains the main interface.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import dp
import exhaustive
import greedy
from generator import FAMILIES, generate
from knapsack_io import Instance, is_feasible, read_instance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGURES = os.path.join(ROOT, "results", "figures")
PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web", "index.html")

EXHAUSTIVE_LIMIT = 22          # 2^22 subsets is about half a second in Python
DP_CELL_LIMIT = 20_000_000     # refuse DP tables larger than this many cells
TABLE_VIEW_LIMIT = (16, 60)    # send the full DP table to the page only when n <= 16 and W <= 60
MAX_ITEMS = 2000

PRESETS = {
    "textbook": ("Textbook example (n = 3, W = 50)", os.path.join(ROOT, "tests", "cases", "textbook.txt")),
    "greedy_fails": ("Greedy fails (n = 3, W = 10)", os.path.join(ROOT, "tests", "cases", "greedy_fails.txt")),
    "case_study": ("Flood-relief case study (n = 30, PKR 500,000)",
                   os.path.join(ROOT, "data", "case_study", "packages.txt")),
}


def instance_json(inst: Instance, title: str) -> dict:
    return dict(title=title, weights=inst.weights, values=inst.values, capacity=inst.capacity,
                labels=inst.labels or [f"item {i}" for i in range(inst.n)])


def solve_all(inst: Instance) -> dict:
    results = {}
    runs = [("greedy", greedy.solve), ("dp", dp.solve), ("exhaustive", exhaustive.solve)]
    for name, solve in runs:
        if name == "exhaustive" and inst.n > EXHAUSTIVE_LIMIT:
            results[name] = dict(skipped=f"n = {inst.n} is above {EXHAUSTIVE_LIMIT}: "
                                         f"2^{inst.n} subsets would take too long")
            continue
        if name == "dp" and (inst.n + 1) * (inst.capacity + 1) > DP_CELL_LIMIT:
            results[name] = dict(skipped="table too large for the demo (n x W above 20 million cells)")
            continue
        times = []
        while len(times) < 5:                     # median of 5 runs; slow solves are timed once
            start = time.perf_counter_ns()
            res = solve(inst)
            times.append(time.perf_counter_ns() - start)
            if times[0] > 20_000_000:
                break
        ns = statistics.median(times)
        results[name] = dict(items=res.items, value=res.total_value, weight=res.total_weight,
                             runtime_ms=ns / 1e6, feasible=is_feasible(inst, res))

    payload = dict(n=inst.n, capacity=inst.capacity, results=results)
    n_max, w_max = TABLE_VIEW_LIMIT
    if inst.n <= n_max and inst.capacity <= w_max:
        table = dp.build_table(inst)
        path, c = [], inst.capacity
        for i in range(inst.n, 0, -1):            # same walk as dp.traceback, but keep every cell
            taken = table[i][c] != table[i - 1][c]
            path.append([i, c, taken])
            if taken:
                c -= inst.weights[i - 1]
        payload["table"] = [list(row) for row in table]
        payload["path"] = path
    return payload


class Handler(BaseHTTPRequestHandler):
    server_version = "KnapsackDemo/1.0"

    def log_message(self, fmt, *args):            # keep the terminal quiet during a demo
        pass

    def send_json(self, obj, status=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ("/", "/index.html"):
            with open(PAGE, "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif url.path.startswith("/figures/"):
            name = url.path[len("/figures/"):]
            # only names that are really in the folder, so a path like ../x can never be opened
            if not name.endswith(".png") or name not in os.listdir(FIGURES):
                self.send_json(dict(error="not found"), 404)
                return
            with open(os.path.join(FIGURES, name), "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif url.path == "/api/presets":
            self.send_json(dict(presets=[dict(name=k, title=v[0]) for k, v in PRESETS.items()],
                                families=FAMILIES))
        elif url.path == "/api/preset":
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                name = q.get("name", "")
                if name == "random":
                    family = q.get("family", "uncorrelated")
                    n = max(2, min(int(q.get("n", 10)), 40))
                    seed, R = int(q.get("seed", 0)), max(1, min(int(q.get("R", 30)), 10_000))
                    inst = generate(family, n, seed, R=R)
                    title = f"Generated: {family}, n = {n}, R = {R}, seed = {seed}"
                elif name in PRESETS:
                    title, path = PRESETS[name]
                    inst = read_instance(path)
                else:
                    raise ValueError(f"unknown preset {name!r}")
                self.send_json(instance_json(inst, title))
            except (ValueError, OSError) as e:
                self.send_json(dict(error=str(e)), 400)
        else:
            self.send_json(dict(error="not found"), 404)

    def do_POST(self):
        if urlparse(self.path).path != "/api/solve":
            self.send_json(dict(error="not found"), 404)
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length > 2_000_000:
                raise ValueError("request too large")
            data = json.loads(self.rfile.read(length) or b"{}")
            weights = [int(x) for x in data.get("weights", [])]
            values = [int(x) for x in data.get("values", [])]
            labels = [str(x)[:80] for x in data.get("labels", [])]
            if len(weights) > MAX_ITEMS:
                raise ValueError(f"at most {MAX_ITEMS} items in the demo")
            inst = Instance(weights, values, int(data.get("capacity", 0)),
                            labels if len(labels) == len(weights) else [])
            inst.validate()
            self.send_json(solve_all(inst))
        except (ValueError, TypeError, json.JSONDecodeError) as e:
            self.send_json(dict(error=str(e)), 400)


def main() -> None:
    p = argparse.ArgumentParser(description="Browser demo for the 0/1 knapsack algorithms.")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--open", action="store_true", help="open the page in the default browser")
    a = p.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    print(f"Knapsack demo running at http://localhost:{a.port}  (Ctrl+C to stop)", flush=True)
    if a.open:
        webbrowser.open(f"http://localhost:{a.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    main()
