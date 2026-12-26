# Spatial domains table format

Status: format fixed before the first run (FIRST_RUN.md step 4).
One row per barcode: the domain label assigned by the run, for
every spot in the composition table — no spot left unlabelled
and none labelled twice.

## Columns

| Column | Content |
| --- | --- |
| `barcode` | Spot barcode, as in the composition table |
| `domain` | Domain label assigned to the spot |

## Rules

- The barcode set must match the composition table exactly
  when checked with `--composition`; a domain table covering
  only some spots is incomplete, not a subset result.
- Domain labels are the run's own labels (D1, D2, ... or named
  regions); the checker validates coverage and uniqueness, not
  the biological naming, which the report must justify.
- A spot whose domain is uncertain still gets a label plus the
  uncertainty stated in the report; uncertainty is never
  encoded by leaving the row out.
