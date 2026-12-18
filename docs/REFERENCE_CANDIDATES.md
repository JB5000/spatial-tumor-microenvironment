# Single-cell reference candidates — breast cancer deconvolution

Status: candidate shortlist for the matching public single-cell
reference. No reference has been chosen yet and nothing has been
downloaded. The choice below is presented for the project owner's
decision, together with the Visium dataset choice.

## Candidates

| Field | GSE176078 (proposed first) | GSE161529 (reserve) |
| --- | --- | --- |
| Study | Wu et al. 2021, "A single-cell and spatially resolved atlas of human breast cancers", Nature Genetics | Pal et al. breast cancer single-cell data used by Bassez et al. 2021 |
| Material | Human breast tumors, single-cell RNA-seq, 26 samples in GEO | Human breast cancer, triple-negative focused |
| Access | Processed data through GEO (GSE176078) and the Broad Single Cell Portal (SCP1039) | Through GEO (GSE161529) |
| Role here | Reference profiles for marker-based deconvolution of the Visium spots | Reserve if the GSE176078 route disappoints or a TNBC-only reference fits better |

## Selection rule

The chosen reference must be human breast single-cell RNA-seq with
cell-type labels usable as deconvolution signatures. Exact
supplementary files, versions and sizes are recorded in
DATASET_SELECTION.md at the download step; they are not guessed here.

## How this was verified

- GSE176078 identity, sample count and access routes from the
  Nature Genetics article page and GEO-derived records; GSE161529
  identity from papers that obtained the Bassez et al. data through
  it; checked 2026-12-16.
