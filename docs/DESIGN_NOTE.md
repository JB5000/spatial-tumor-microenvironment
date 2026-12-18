# Design note (one page)

## Input

One public Visium breast cancer dataset (chosen and recorded in
DATASET_CANDIDATES.md) with spot coordinates and metadata, plus one
public single-cell reference from a comparable breast tissue context.

## Processing

- Spot quality control first, reported before any biological reading.
- Marker-based deconvolution of each spot against the single-cell
  reference, with proportions per spot.
- Spatial domains from the deconvolved composition and expression,
  as figures a non-specialist can read.

## Output

- QC report, deconvolution tables and domain figures, all generated
  by a single command with containers and green tests.

## Non-goals for the first version

- No new assay generation and no clinical claim: this is a
  reproducible analysis of one public dataset.
