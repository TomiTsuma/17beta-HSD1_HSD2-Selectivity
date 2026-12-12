# F013 — Steroidal and non-steroidal inhibitors bind different sites

**Date:** 2026-12-12 · **Source:** He et al. 2016, *Gene* 588(1):54–61
**Impact:** validates the non-steroidal restriction (F010); suggests a mechanism

## The finding, verbatim in substance

> "steroidal inhibitors preferably bind in the SUB [substrate binding site],
> exhibiting interactions stabilized by hydrophobic contacts and hydrogen bonds
> with Tyr155/Ser142 and His221/Glu282 residues lining the pocket, whereas
> non-steroidal inhibitors bind partially to the SUB, but primarily to COF
> [the cofactor binding site]."

The two chemotypes are not variations on a theme. They occupy different pockets.

## Why this matters for the variance study

**It converts F010 from a limitation into a design property.** The pair set is
100% non-steroidal. Had it mixed the two chemotypes, `delta` would have been one
number describing two mechanisms, and the scaffold random effect would have been
absorbing a binding-site distinction rather than chemistry within one mode. A
single-chemotype set is internally coherent.

**It suggests where non-steroidal selectivity comes from.** The review states
17β-HSD1 binds NADPH with much higher specificity than NAD(H), and identifies
Arg37 forming a salt bridge with the 2'-phosphate of NADP(H) as a determinant.
If non-steroidal inhibitors bind primarily at COF, and HSD1 and HSD2 differ in
cofactor preference, then selectivity in this chemotype may be cofactor-site
recognition rather than substrate-site discrimination.

This is a hypothesis, not a result. It is testable against the pair table and
would be a genuine contribution if it holds.

## A caution for any structural interpretation

> "Since no protein structure complex with non-steroidal inhibitors exists,
> computational studies have been performed to investigate their binding. These
> studies showed that the choice of the crystal structure was the determinant
> for the identification of a binding mode and that the latter was strongly
> dependent on the loop conformation."

The flexible βFαG′ loop adopts open, semi-open and closed conformations. So for
exactly the chemotype this study is built on, binding modes are computationally
inferred and sensitive to which of the 20 crystal structures is chosen.

**Consequence for KAN-176:** any structural reading of a learned selectivity
direction in representation space rests on weaker ground than it would for
steroidal inhibitors. Claim the statistical result; do not claim a binding mode.
