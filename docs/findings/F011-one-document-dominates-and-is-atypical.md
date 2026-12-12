# F011 — One document supplies 18% of pairs and behaves unlike the rest

**Date:** 2026-12-12 · **Impact:** material risk to the block-2 ICC

## The concentration

| Measure | Value |
| --- | --- |
| Largest document (CHEMBL5052845) | **96 of 533 within-pairs (18.0%)** |
| Top 3 documents combined | 31.3% |
| Documents contributing exactly 1 pair | 0 of 33 |

## It is not just large, it is different

| Set | n | median delta | Var(delta) | median abs delta |
| --- | --- | --- | --- | --- |
| CHEMBL5052845 | 96 | 0.278 | **0.1503** | **0.317** |
| All other documents | 437 | 0.270 | **1.2953** | **0.845** |

Central location is nearly identical (0.278 vs 0.270), but the spread differs by
about a factor of nine, and the typical absolute selectivity is less than half.

Its assay is also the one described as **"HSD17B1 (unknown origin) using
estradiol as substrate ... NADH Glo luminescence"** — an enzyme of unstated
provenance, and a substrate choice that runs the oxidative direction rather than
the reductive one most other assays in this set use.

## Why it matters

1. **It drags the effect size down.** The pooled median abs delta is 0.74 (F009),
   against a 1.0 go criterion. Excluding this one document the figure for the
   remainder is 0.845. One paper is a large part of why the effect criterion is
   currently missed.
2. **It will dominate the variance decomposition.** A document contributing 18%
   of rows with one ninth the variance is exactly what a document random effect
   is built to detect. ICC_doc will be sensitive to it.
3. **Leave-one-document-out is no longer a formality.** The plan's threshold is
   that no single document shifts ICC_doc by more than 0.10. This one is the
   candidate to breach it, and the check must be run and reported whatever the
   headline says.

## Open questions

- Is the oxidative-direction assay comparable to the reductive-direction assays
  that dominate the rest of the set? This is a biochemistry judgement, not a
  statistical one, and belongs to Dr. Zaid.
- If it is not comparable, is the right response to exclude it, to add assay
  direction as a covariate, or to report both with and without?

**Nothing has been excluded.** This is recorded before the block-2 fit so that
any later decision about this document is visibly a pre-specified response to a
known property, not a reaction to an unwelcome ICC.
