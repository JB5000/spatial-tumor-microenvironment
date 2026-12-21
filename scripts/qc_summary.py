#!/usr/bin/env python3
"""Per-metric distributions of a validated spot table (QC_RULES.md step 1).

For total_counts and n_genes prints n, min, median and max — the
distributions inspected before any threshold is chosen. No
thresholds are applied here. Assumes check_spatial_inputs passed.
"""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from pathlib import Path

METRICS = ["total_counts", "n_genes"]


def summarize(path: Path) -> dict[str, dict[str, float]]:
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
    parser.add_argument("table", help="Validated spot table TSV")
    args = parser.parse_args()

    for metric, stats in summarize(Path(args.table)).items():
        print(f"{metric}: n={stats['n']} min={stats['min']} median={stats['median']} max={stats['max']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
