# Spot QC output table format

Status: format fixed before the first run (QC_RULES.md). One row
per spot after filtering decisions: a spot removed by QC stays
in this table as a failed row naming the rule that removed it,
so the filtered count is always auditable.

## Columns

| Column | Content |
| --- | --- |
| `barcode` | Spot barcode, as in the spot input table |
| `total_counts` | Total counts for the spot |
| `n_genes` | Genes detected for the spot |
| `passed` | `true` if the spot survives QC, else `false` |
| `rule_applied` | Threshold rule that removed the spot; empty or `none` for spots that passed |

## Rules

- Every barcode from the input table appears exactly once.
- A failed row must name its rule; a passed row must not carry
  a removal rule.
- Threshold values themselves live in the QC record
  (QC_RULES.md), not in this table; this table states outcomes.
