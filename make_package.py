# CS-251 T7 0/1 Knapsack
# Builds the submission archive named as the brief asks: CS251_Project_GroupXX_TopicID.zip
#   python make_package.py --group 07
from __future__ import annotations

import argparse
import os
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
INCLUDE = ["README.md", "requirements.txt", "make_package.py", "src", "tests", "data", "report", "results"]
SKIP_DIRS = {"__pycache__", ".pytest_cache", "raw_quick", ".venv"}


def main() -> None:
    p = argparse.ArgumentParser(description="Zip the project for LMS submission.")
    p.add_argument("--group", required=True, help="group number, e.g. 07")
    p.add_argument("--out", default=None, help="output folder (default: the folder above the project)")
    a = p.parse_args()

    name = f"CS251_Project_Group{a.group}_T7"
    out = os.path.join(a.out or os.path.dirname(ROOT), name + ".zip")
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for item in INCLUDE:
            path = os.path.join(ROOT, item)
            if os.path.isfile(path):
                z.write(path, os.path.join(name, item))
                count += 1
                continue
            for folder, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                for f in files:
                    if f.endswith(".pyc") or f == ".DS_Store":
                        continue
                    full = os.path.join(folder, f)
                    z.write(full, os.path.join(name, os.path.relpath(full, ROOT)))
                    count += 1
    print(f"wrote {out} ({count} files)")


if __name__ == "__main__":
    main()
