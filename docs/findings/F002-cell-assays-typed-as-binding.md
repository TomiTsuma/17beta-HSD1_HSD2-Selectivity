# F002 — Cell-based assays are typed as binding assays

**Date:** 2026-12-12 · **Impact:** changed the funnel

`assay_type` = B does **not** mean biochemical. Cross-tabulating against
`bao_format`:

| `bao_format` | n | Cell mentions | `assay_type` = B |
| --- | --- | --- | --- |
| BAO_0000219 (cell-based) | 351 | 351 / 351 | **293** |
| BAO_0000019 (generic) | 967 | 81 / 967 | 954 |
| BAO_0000357 (single protein) | 353 | 16 / 353 | 353 |

293 cell assays would have passed an `assay_type` filter alone. Cell potency is
confounded by permeability, efflux and serum binding, and whether a paper ran
cells is a property of the paper — so it would have loaded onto
`document_chembl_id` and inflated ICC_doc for the wrong reason.

**Action taken:** `clean.py` drops `bao_format` == BAO_0000219 outright, and
flags the ambiguous remainder as `is_cell_assay` from the description rather
than dropping it. Dropping all of BAO_0000019 would cost over half the data.
