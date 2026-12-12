# F001 — The ChEMBL release gap is immaterial for these targets

**Date:** 2026-12-12 · **Impact:** defuses open question 1

The MCP tool serves ChEMBL v34; the live API reports ChEMBL_37 (2026-05-01).
IC50 counts are identical across both:

| Target | v34 | Live |
| --- | --- | --- |
| CHEMBL3181 | 955 | 955 |
| CHEMBL2789 | 865 | 865 |

**Caveat that stands:** equal counts are not equal values. The files in
`data/raw/` were pulled from the live API and should be labelled ChEMBL_37.

**Action:** Dr. Zaid does not need to decide between releases before the
go/no-go. Confirm the exact release string before Chapter 6 cites it.
