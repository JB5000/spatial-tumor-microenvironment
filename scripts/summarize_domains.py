#!/usr/bin/env python3
"""Count barcodes per domain in a validated domains table.

Refuses invalid input: check_domains.py runs first and any
problem raises ValueError before counting. Prints barcodes per
domain (sorted) plus the total.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_domains import check as _check_domains


def summarize(path: Path) -> dict:
    problems = _check_domains(path)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    counts = Counter((row.get("domain") or "").strip() for row in rows)
    return {"by_domain": dict(sorted(counts.items())), "total": len(rows)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Count barcodes per domain (validated first).")
    parser.add_argument("table", help="Domains TSV")
    args = parser.parse_args()

    try:
        summary = summarize(Path(args.table))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    for domain, count in summary["by_domain"].items():
        print(f"{domain}: {count}")
    print(f"total: {summary['total']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
