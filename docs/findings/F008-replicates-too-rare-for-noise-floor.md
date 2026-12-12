# F008 — Replicate collisions cannot give a noise floor

**Date:** 2026-12-12 · **Revised:** 2026-12-12 after a dedup fix · **Impact:** kills a planned estimator

`dedup.py` was built to harvest the spread among collapsed replicates as a free
within-document noise estimate. The data does not support it, for two separate
reasons.

## Reason 1 — there are almost no collisions

| Level | Groups | Collided | Median spread (log) |
| --- | --- | --- | --- |
| Assay | 1291 | **4** | 0.495 |
| Document | 1288 | **3** | 0.000 |

Three and four collisions. Any statistic computed over that is a coincidence,
not an estimate.

## Reason 2 — the first version of the number was wrong in kind

An earlier run reported a document-level median spread of **2.284** log units.
That figure compared a *measured* value against a *censored* detection limit
within the same group — not two measurements of the same thing, so not a spread
at all.

The fix (vectorised `_aggregate`, 2026-12-12) computes the spread only over the
rows actually used for the collapsed value, which are the measured rows whenever
a group holds any. The three document-level collisions then reduce to single
measured rows, giving a spread of 0.000.

The corrected value is less interesting and more honest. Anyone comparing runs
across that commit will see 2.284 become 0.000; this is the reason.

## Action

The noise floor must come from the literature (Kramer 0.54 pKi; Landrum and
Riniker: 27% of repeat measurements differ by over a log unit), not from this
dataset. Collision counts stay in the verification report as a dedup audit,
explicitly labelled as not an estimator.
