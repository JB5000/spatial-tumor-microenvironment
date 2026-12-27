#!/usr/bin/env python3
"""Validate a spot composition table (DECONVOLUTION.md output rules).

Expects a TSV with barcode, cell_type, proportion, unassigned
and low_confidence. Per barcode: cell types are unique, the
unassigned remainder is consistent across its rows, and
proportions plus unassigned sum to 1 — unassigned content is
shown, never hidden by renormalisation.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

REQUIRED = ["barcode", "cell_type", "proportion", "unassigned", "low_confidence"]
TRUTHY = {"true", "yes", "1", "y"}
FALSY = {"false", "no", "0", "n"}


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
        return ["composition table has no data rows"]

    per_barcode: dict[str, dict] = defaultdict(lambda: {"types": set(), "total": 0.0, "unassigned": set()})
    for number, row in enumerate(rows, start=2):
        barcode = (row.get("barcode") or "").strip()
        cell_type = (row.get("cell_type") or "").strip()
        if not barcode:
            problems.append(f"row {number}: empty barcode")
        if not cell_type:
            problems.append(f"row {number}: empty cell_type")
        if (barcode, cell_type) in [(b, t) for b in per_barcode for t in per_barcode[b]["types"]]:
            problems.append(f"row {number}: duplicate cell_type {cell_type!r} for barcode {barcode}")
        per_barcode[barcode]["types"].add(cell_type)
        try:
            proportion = float(row.get("proportion") or "")
        except ValueError:
            problems.append(f"row {number}: proportion is not numeric: {row.get('proportion')!r}")
            continue
        if not (0 <= proportion <= 1):
            problems.append(f"row {number}: proportion outside 0-1: {proportion}")
            continue
        per_barcode[barcode]["total"] += proportion
        unassigned = (row.get("unassigned") or "").strip()
        per_barcode[barcode]["unassigned"].add(unassigned)
        flag = (row.get("low_confidence") or "").strip().lower()
        if flag not in TRUTHY | FALSY:
            problems.append(f"row {number}: low_confidence {flag!r} not a yes/no flag")

    for barcode, data in sorted(per_barcode.items()):
        if len(data["unassigned"]) > 1:
            problems.append(f"barcode {barcode}: inconsistent unassigned values {sorted(data['unassigned'])}")
            continue
        raw_unassigned = next(iter(data["unassigned"]), "")
        try:
            unassigned = float(raw_unassigned)
        except ValueError:
            problems.append(f"barcode {barcode}: unassigned is not numeric: {raw_unassigned!r}")
            continue
        if not (0 <= unassigned <= 1):
            problems.append(f"barcode {barcode}: unassigned outside 0-1: {unassigned}")
            continue
        total = data["total"] + unassigned
        if abs(total - 1.0) > 1e-6:
            problems.append(f"barcode {barcode}: proportions + unassigned = {total:.6f}, expected 1")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a spot composition table (TSV).")
    parser.add_argument("table", help="Composition TSV")
    args = parser.parse_args()

    problems = check(Path(args.table))
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: composition sums to 1 per barcode, unassigned shown.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
