# F010 — The pair set is entirely non-steroidal, and pairing is why

**Date:** 2026-12-12 · **Impact:** corrects the plan; bounds the study's scope

## The numbers

| Set | Unique structures | Steroidal | % |
| --- | --- | --- | --- |
| HSD1 raw | 784 | 134 | 17.1 |
| HSD2 raw | 758 | 4 | 0.5 |
| **Pair table** | **552** | **0** | **0.0** |

Steroid perception used a gonane SMARTS (`hsd/scaffolds.py`), validated against
estradiol, estrone, testosterone, cholesterol and DHEA (all match) and against
benzene, aspirin, flavone, indole, biphenyl and a morphinan core (none match).
The first raw HSD1 record, an estradiol derivative, matches. The zero is not a
perception failure.

## Why it happens

A pair requires the same parent molecule measured against **both** enzymes.
Steroidal compounds were tested against HSD1 in quantity and against HSD2
almost never (4 structures). The pairing requirement therefore acts as an
unintended chemotype filter: all 134 steroidal HSD1 compounds are excluded
because they have no HSD2 counterpart.

This is a selection effect created by the study design, not a property of the
literature on 17beta-HSD inhibitors as a whole.

## What it corrects

The plan repeatedly states the set is "99.8% steroidal" and treats degeneracy of
the scaffold variance component as a live risk. Both are wrong for this table:

- Steroidal fraction is **0.0%**, not 99.8%.
- 158 distinct Bemis-Murcko scaffolds are present, so sigma^2_scaf is
  identifiable and the planned fallback to a document-plus-residual model is not
  needed.

## What it changes

1. **Scope.** The study measures selectivity among **non-steroidal** inhibitors
   only. Chapter 6 and any NeurIPS framing must say so explicitly.
2. **Open question 5 to Dr. Zaid** inverts. The worry was an all-steroidal set
   failing to generalise. The actual bound is the opposite, and arguably more
   defensible: non-steroidal inhibitors are where the field went, because
   steroidal HSD1 inhibitors carry estrogenicity liabilities.
3. **Mechanistic caveat.** Steroidal and non-steroidal inhibitors need not
   achieve selectivity by the same mechanism, so a set confined to one class is
   internally more coherent. This is a reason to report the restriction as a
   design property rather than a limitation.

## Open

Whether the 134 orphan steroidal HSD1 compounds are worth a separate analysis
(they cannot enter a paired analysis at all) is a question for Dr. Zaid. They
are not recoverable within this design.
