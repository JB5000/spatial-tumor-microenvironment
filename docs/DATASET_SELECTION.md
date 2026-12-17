# Dataset selection protocol

Status: no dataset has been chosen yet. This document fixes how the
first public inputs will be chosen, so the choice is auditable before
any pipeline code is written around it.

## Selection criteria

The first inputs only enter when all of these hold:

- Public Visium breast cancer data with spot coordinates, counts and
  usable metadata, with a stable public reference (accession or DOI)
  that can be cited.
- A public single-cell reference from a comparable breast tissue
  context for marker-based deconvolution, with its own reference.
- Small enough to run end to end first: one dataset and one reference,
  documented download sizes.

## Record for each input chosen

For every input, record here before using it:

| Field | What to write |
| --- | --- |
| Spatial reference | Accession or DOI, with link |
| Tissue and technology | Breast cancer context and Visium capture details |
| Metadata quality | Spot fields present or missing (coordinates, QC, labels) |
| Single-cell reference | Accession or DOI, with link |
| Size | Spots, genes and approximate download sizes |
| Decision | First subset, reserve, or out, with the reason |

## Next step after this protocol

Fill one record per candidate input from the actual public records,
choose the first subset, and only then build the minimal end-to-end
analysis (spot QC first) around it.
