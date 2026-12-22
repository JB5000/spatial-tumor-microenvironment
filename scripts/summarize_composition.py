#!/usr/bin/env python3
"""Mean proportion per cell type across spots in a validated table.

Refuses invalid input: check_composition.py runs first and any
problem raises ValueError before summarising. Prints, per cell
type, the mean proportion across the barcodes where it appears
and the barcode count — descriptive only, no ranking claim.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_composition import check as _check_composition


def summarize(path: Path) -> dict[str, dict]:
    problems = _check_composition(path)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    totals: dict[str, list[float]] = defaultdict(list)
    barcodes: set[str] = set()
    for row in rows:
        totals[(row.get("cell_type") or "").strip()].append(float(row["proportion"]))
        barcodes.add((row.get("barcode") or "").strip())
    result = {}
    for cell_type in sorted(totals):
        values = totals[cell_type]
        result[cell_type] = {
            "barcodes": len(values),
            "mean_proportion": sum(values) / len(values),
        }
    return {"spots": len(barcodes), "cell_types": result}


def main() -> int:
    parser = argparse.ArgumentParser(description="Mean proportion per cell type (validated first).")
    parser.add_argument("table", help="Composition TSV")
    args = parser.parse_args()

    try:
        summary = summarize(Path(args.table))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    print(f"spots: {summary['spots']}")
    for cell_type, stats in summary["cell_types"].items():
        print(f"{cell_type}: barcodes={stats['barcodes']} mean_proportion={stats['mean_proportion']:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
