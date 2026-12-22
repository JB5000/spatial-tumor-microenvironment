#!/usr/bin/env python3
"""Per-metric distributions of a spot table (QC_RULES.md step 1).

Refuses invalid input: check_spatial_inputs.py runs first and
any problem raises ValueError before summarising. For
total_counts and n_genes prints n, min, median and max — the
distributions inspected before any threshold is chosen. No
thresholds are applied here.
"""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_spatial_inputs import check as _check_spatial_inputs

METRICS = ["total_counts", "n_genes"]


def summarize(path: Path) -> dict[str, dict[str, float]]:
    problems = _check_spatial_inputs(path)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    summary: dict[str, dict[str, float]] = {}
    for metric in METRICS:
        values = [int(row[metric]) for row in rows]
        if values:
            summary[metric] = {
                "n": len(values),
                "min": min(values),
                "median": statistics.median(values),
                "max": max(values),
            }
        else:
            summary[metric] = {"n": 0, "min": 0, "median": 0, "max": 0}
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Print per-metric spot QC distributions from a spot table (TSV).")
    parser.add_argument("table", help="Spot table TSV (validated first)")
    args = parser.parse_args()

    try:
        summary = summarize(Path(args.table))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    for metric, stats in summary.items():
        print(f"{metric}: n={stats['n']} min={stats['min']} median={stats['median']} max={stats['max']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
