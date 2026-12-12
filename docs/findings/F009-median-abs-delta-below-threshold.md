# F009 — Median absolute delta is below the pre-registered threshold

**Date:** 2026-12-12 · **Impact:** one go criterion currently not met

Across the 473 exact within-document pairs:

| Statistic | Value |
| --- | --- |
| median delta | 0.30 |
| **median abs delta** | **0.74** |
| share with abs delta >= 1.0 | 35.5% |
| range | -2.55 to 2.75 |

The pre-registered go criterion requires median abs delta >= 1.0. It currently
sits at 0.74.

**Caveats that genuinely apply:**
- Censored pairs are excluded from this figure, and censoring compresses abs
  delta toward zero (F007), so 0.74 is a floor rather than an estimate.
- This is the effect-size criterion only. The ICC that carries the decision comes
  from block 2 and has not been computed.

**Action:** Dr. Zaid should be told before the block-2 result, not after. On
current evidence one of the two go conditions is not met.
