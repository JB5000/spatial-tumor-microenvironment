# Spot QC rules — metrics first, thresholds recorded before filtering

Status: rules fixed before any dataset is chosen or downloaded.
No numeric threshold is invented here; thresholds are chosen from
the chosen dataset's own distributions and recorded before they
are applied, so filtering cannot be tuned to flatter the result.

## Per-spot metrics computed at the QC step

- Total counts per spot.
- Number of genes detected per spot.
- Fraction outside the tissue area, where the capture-area
  metadata provides it.
- Any additional metric the chosen dataset's own documentation
  defines, named with its source.

## How thresholds are set

1. Distributions of the metrics above are plotted and inspected
   before filtering (FIGURES_PLAN.md figure 2).
2. The threshold for each metric is written down with its reason
   ("spots below X total counts are empty capture areas" style,
   with the observed distribution attached).
3. Filtering applies exactly those recorded rules; every removed
   spot is named in the QC table with the rule that removed it.
4. Sensitivity is reported: how many spots each rule removed,
   and whether conclusions change if a rule is relaxed — stated
   in the report, not buried.

## Refusals

- No threshold copied from another dataset without checking it
  against this dataset's distributions.
- No spot removed by a rule that is not in the QC table.
- No QC step applied after seeing the deconvolution results to
  make domains look cleaner.
