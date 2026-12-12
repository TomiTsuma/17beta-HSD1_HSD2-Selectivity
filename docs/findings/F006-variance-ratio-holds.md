# F006 — The variance-ratio prediction is not falsified

**Date:** 2026-12-12 · **Impact:** model survives its one falsifiable test, weakly

If document offsets are additive and shared within a paper, they cancel in a
within-document delta and not in a cross-document one, so
Var(cross) - Var(within) should be about 2 sigma^2_doc.

| Quantity | Value | n |
| --- | --- | --- |
| Var(delta) within | 1.0903 | 533 |
| Var(delta) cross | 2.3496 | 19 |
| Difference | 1.2593 | |
| Implied sigma^2_doc | 0.6296 | |

Implied between-document SD is sqrt(0.6296) = 0.79 log units, the right order
against the 0.5-0.7 reproducibility floor in the literature.

**Weight honestly:** 19 cross pairs is a thin basis for a variance estimate and
2.15x carries a wide interval. This is consistent with the model, not strong
evidence for it. The real test is whether block 2's REML sigma^2_doc agrees
with 0.6296.
