# Deconvolution approach — marker-based signatures from the single-cell reference

Status: approach fixed before any dataset is chosen or downloaded.
The exact algorithm is chosen and recorded at build time; what is
fixed here is what the signatures must contain and what may be
claimed from them.

## Signature requirements

- Signatures come from the chosen single-cell breast reference
  (REFERENCE_CANDIDATES.md), one profile per cell type, built
  from cells of that type only.
- Every cell type in the output table names its source cell
  population in the reference; a type with too few reference
  cells to profile is excluded from the signatures and reported
  as excluded, not merged silently into another type.
- Marker genes behind each signature are listed per type, so
  FIGURES_PLAN.md figure 5 (marker check) can be drawn from the
  same objects the deconvolution used.

## Output honesty rules

- Per spot, composition rows sum with an explicit `unassigned`
  remainder; forced proportions that hide unassigned content
  are not printed.
- Low-information spots (few genes after QC) keep their
  composition but are flagged low-confidence in the table.
- Cell-type claims are about RNA content patterns, written as
  composition estimates — never as histology diagnoses.
