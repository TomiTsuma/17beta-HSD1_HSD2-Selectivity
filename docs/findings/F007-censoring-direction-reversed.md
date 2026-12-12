# F007 — Censoring concentrates on HSD1, not HSD2

**Date:** 2026-12-12 · **Impact:** corrects a claim in the plan

The plan argued censoring would fall on the off-target HSD2, because papers
chasing HSD1 inhibitors report HSD2 as inactive. In the within-document pairs it
runs the other way:

| `delta_bound` | n | Meaning |
| --- | --- | --- |
| exact | 473 | both measured |
| **upper** | **42** | HSD1 censored — true delta is *lower* |
| lower | 12 | HSD2 censored — true delta is *higher* |
| unknown | 6 | both censored |

**What survives:** |delta| is still understated, so the conclusion in the plan's
censoring section holds — a median abs delta that clears 1.0 anyway is
trustworthy, one that falls short is ambiguous.

**What changes:** the compression is asymmetric toward the HSD2-selective end,
not the HSD1-selective end. Any statement about which chemotype is
under-represented by censoring must be rewritten.
