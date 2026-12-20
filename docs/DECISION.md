# Decision proposal — first Visium dataset and reference

Status: proposal for the project owner's decision. Nothing has been
chosen or downloaded yet; this page exists so the decision is one
short read, not a search through the candidate documents.

## Proposal

1. **Visium dataset:** GSE189042, the breast cancer lymph node
   Visium series (source-reported raw archive of 28.4 MB), as
   recorded in DATASET_CANDIDATES.md.
2. **Single-cell reference:** GSE176078, Wu et al. 2021 human breast
   single-cell data, as recorded in REFERENCE_CANDIDATES.md.

## Why this pair first

- Both are public with series-level records and processed files, so
  the first run can start from documented inputs, not web scraping.
- The reference covers breast tumors broadly, which fits
  marker-based deconvolution better than a subtype-only reference
  for the first end-to-end run.
- The archive sizes stated by the sources are small enough for one
  sample to run end to end before anything scales.

## If the owner prefers otherwise

- Swap the dataset only: keep GSE176078 as reference and take the
  reserve Visium sample from DATASET_CANDIDATES.md.
- Swap the reference only: keep GSE189042 and take the reserve
  reference (GSE161529, triple-negative focused).
- Either change is recorded in DATASET_SELECTION.md with its reason
  before any download.
