#!/usr/bin/env python3
"""Validate a spatial domains table (DOMAINS.md).

Expects barcode and domain columns: unique barcodes, non-empty
labels. With --composition, the barcode set must match the
composition table's set exactly.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = ["barcode", "domain"]


def _barcodes(path: Path) -> set[str]:
    with path.open(newline="", encoding="utf-8") as handle:
        return {(row.get("barcode") or "").strip() for row in csv.DictReader(handle, delimiter="\t")}


def check(path: Path, composition_path: Path | None = None) -> list[str]:
    if not path.is_file():
        return [f"input file not found: {path}"]
    if composition_path is not None and not composition_path.is_file():
        return [f"input file not found: {composition_path}"]
    problems: list[str] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        header = reader.fieldnames or []
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            return [f"missing required columns: {missing}"]
        rows = list(reader)
    if not rows:
        return ["domain table has no data rows"]
    seen: set[str] = set()
    for number, row in enumerate(rows, start=2):
        barcode = (row.get("barcode") or "").strip()
        if not barcode:
            problems.append(f"row {number}: empty barcode")
        if barcode in seen:
            problems.append(f"row {number}: duplicate barcode {barcode}")
        seen.add(barcode)
        if not (row.get("domain") or "").strip():
            problems.append(f"row {number}: empty domain for barcode {barcode}")
    if composition_path is not None and not problems:
        expected = _barcodes(composition_path)
        if seen != expected:
            missing_barcodes = sorted(expected - seen)
            extra_barcodes = sorted(seen - expected)
            if missing_barcodes:
                problems.append(f"barcodes missing from domains table: {missing_barcodes[:5]}")
            if extra_barcodes:
                problems.append(f"barcodes in domains but not in composition: {extra_barcodes[:5]}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a spatial domains TSV.")
    parser.add_argument("table", help="Domains TSV (barcode, domain)")
    parser.add_argument("--composition", help="Composition TSV whose barcodes must match exactly")
    args = parser.parse_args()

    composition = Path(args.composition) if args.composition else None
    problems = check(Path(args.table), composition)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: domains table covers each barcode exactly once.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
