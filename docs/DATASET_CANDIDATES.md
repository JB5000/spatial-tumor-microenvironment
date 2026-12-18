# Dataset candidates — public Visium breast cancer data

Status: candidate shortlist for the first dataset. No dataset has
been chosen yet and nothing has been downloaded. The choice below is
presented for the project owner's decision.

## Candidates

| Field | GSE189042 (proposed first) | Janesick breast cancer Visium sample (GEO GSM7782699) |
| --- | --- | --- |
| Study reference | GEO series GSE189042, "Spatial transcriptome analysis reveals the lymph node atlas of breast cancer metastases", public since 2024-11-17 | One human breast cancer Visium sample (GSM7782699) as packaged by the STdata example data |
| Material and place | Breast cancer lymph node tissue, 10x Genomics Visium | Human breast cancer tissue section, Visium |
| Data available | Source-reported raw archive of 28.4 MB (CSV, H5 and related files) | Per-sample filtered feature-barcode matrix (H5) plus spatial folder |
| Metadata quality | GEO series record with platform and sample fields; exact spot fields to confirm at download step | Sample-level GEO record; spot metadata inside the spatial folder |
| Size | Source-reported 28.4 MB raw archive | One sample; size to confirm at download step |
| Decision | **Proposed first dataset** — small archive, public series record | Reserve — single sample if the series route disappoints |

## Reference for deconvolution

A matching public single-cell breast reference is recorded here at
the selection step with its accession, before any deconvolution run.

## How this was verified

- GSE189042 series record and archive size from the GEO accession
  page; Janesick sample packaging from the STdata example script,
  checked 2026-12-16. Exact spot fields and file lists are confirmed
  at the download step; they are not guessed here.
