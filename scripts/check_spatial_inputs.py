#!/usr/bin/env python3
"""Validate the per-spot QC input table before filtering (QC_RULES.md).

Expects a TSV with barcode, x, y, total_counts and n_genes: the
metrics the QC step computes. Checks run before any threshold is
chosen: required columns, no duplicate barcodes or coordinates,
non-negative integer counts. Exit 1 prints every problem found.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = ["barcode", "x", "y", "total_counts", "n_genes"]


def check(path: Path) -> list[str]:
    if not path.is_file():
        return [f"input file not found: {path}"]
    problems: list[str] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        header = reader.fieldnames or []
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            return [f"missing required columns: {missing}"]
        rows = list(reader)
    if not rows:
        return ["spot table has no data rows"]
    barcodes: set[str] = set()
    coords: set[tuple[str, str]] = set()
    for number, row in enumerate(rows, start=2):
        barcode = (row.get("barcode") or "").strip()
        if not barcode:
            problems.append(f"row {number}: empty barcode")
        if barcode in barcodes:
            problems.append(f"row {number}: duplicate barcode {barcode}")
        barcodes.add(barcode)
        coord = ((row.get("x") or "").strip(), (row.get("y") or "").strip())
        if coord in coords:
            problems.append(f"row {number}: duplicate coordinates {coord}")
        coords.add(coord)
        for column in ("x", "y"):
            try:
                float(row.get(column) or "")
            except ValueError:
                problems.append(f"row {number}: {column} is not numeric: {row.get(column)!r}")
        for column in ("total_counts", "n_genes"):
            raw = (row.get(column) or "").strip()
            try:
                value = int(raw)
            except ValueError:
                problems.append(f"row {number}: {column} is not an integer: {raw!r}")
                continue
            if value < 0:
                problems.append(f"row {number}: {column} is negative: {value}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a per-spot QC input table (TSV).")
    parser.add_argument("table", help="TSV with barcode, x, y, total_counts, n_genes columns")
    args = parser.parse_args()

    problems = check(Path(args.table))
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: spot table satisfies the QC input columns.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
