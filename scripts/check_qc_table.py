#!/usr/bin/env python3
"""Validate a spot QC output table (QC_TABLE.md).

Checks: unique barcodes, integer non-negative metrics, passed
as a boolean flag, failed rows naming their removal rule, and
passed rows carrying no removal rule.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = ["barcode", "total_counts", "n_genes", "passed", "rule_applied"]
BOOLS = {"true", "t", "yes", "1"}
FALSES = {"false", "f", "no", "0"}


def check(path: Path) -> list[str]:
    problems: list[str] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        header = reader.fieldnames or []
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            return [f"missing required columns: {missing}"]
        rows = list(reader)
    if not rows:
        return ["QC table has no data rows"]
    seen: set[str] = set()
    for number, row in enumerate(rows, start=2):
        barcode = (row.get("barcode") or "").strip()
        if not barcode:
            problems.append(f"row {number}: empty barcode")
        if barcode in seen:
            problems.append(f"row {number}: duplicate barcode {barcode}")
        seen.add(barcode)
        for column in ("total_counts", "n_genes"):
            raw = (row.get(column) or "").strip()
            try:
                value = int(raw)
            except ValueError:
                problems.append(f"row {number}: {column} is not an integer: {raw!r}")
                continue
            if value < 0:
                problems.append(f"row {number}: {column} is negative: {value}")
        passed_raw = (row.get("passed") or "").strip().lower()
        rule = (row.get("rule_applied") or "").strip()
        if passed_raw in BOOLS:
            if rule and rule.lower() != "none":
                problems.append(f"row {number}: passed spot {barcode} carries removal rule {rule!r}")
        elif passed_raw in FALSES:
            if not rule:
                problems.append(f"row {number}: failed spot {barcode} does not name its rule")
        else:
            problems.append(f"row {number}: passed {passed_raw!r} is not a boolean flag")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a spot QC output table (TSV).")
    parser.add_argument("table", help="QC output TSV")
    args = parser.parse_args()

    path = Path(args.table)
    if not path.is_file():
        print(f"FAIL: input file not found: {path}")
        return 1
    problems = check(path)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: QC table satisfies the QC_TABLE.md format.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
