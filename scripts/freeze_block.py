#!/usr/bin/env python3
"""Emit the draft freeze-record block for a spot table.

Runs the input checker and the QC distribution summary, then
prints the lines the selection record will carry: spot count
and per-metric n/min/median/max. No thresholds are chosen here
(those belong to QC_RULES.md step 2, recorded at run time).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_spatial_inputs import check as _check_spatial_inputs
from qc_summary import summarize as _summarize_spots


def freeze_block(path: Path) -> str:
    problems = _check_spatial_inputs(path)
    if problems:
        raise ValueError("; ".join(problems))
    summary = _summarize_spots(path)
    lines = ["## Freeze record (from validated spot table)", ""]
    lines.append(f"- spots: {summary['total_counts']['n']}")
    for metric in ("total_counts", "n_genes"):
        stats = summary[metric]
        lines.append(
            f"- {metric}: min={stats['min']} median={stats['median']} max={stats['max']}"
        )
    lines.append("- checker: PASS")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Print the spatial freeze-record block from a spot table.")
    parser.add_argument("table", help="Spot table TSV (validated first)")
    args = parser.parse_args()

    try:
        print(freeze_block(Path(args.table)))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
