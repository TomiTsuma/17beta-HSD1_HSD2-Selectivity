# Why pairs must be formed within a document

**Ticket:** KAN-193 · **Status:** settled by the block-1 data, 2026-12-12

## The claim

A selectivity delta built from two measurements made in *different* papers highlights differences between laboratories more than chemistry
. It might show a selectivity signal even if no compound in the set were selective at all.

This is not a caveat to note in a limitations section. It decides whether the
study measures anything, so it governs how the pair table is built.

## The algebra

Write one measurement as

```latex
y_{m,t,d} = \mu_t + \beta_{m,t} + a_d + \varepsilon
```

- **y** — pActivity of molecule *m* against target *t*, as reported in document *d*
- **mu_t** — the target's overall potency level
- **beta_{m,t}** — the real chemistry: how this molecule engages this target
- **a_d** — the document offset: that lab's enzyme prep, substrate concentration,
  incubation time, readout, reference standard
- **epsilon** — measurement noise

The quantity of interest is `delta = y_HSD1 - y_HSD2`.

**Within one document**, both measurements carry the *same* `a_d`, so it
subtracts out:

```latex
\delta_{\text{within}} = (\mu_1 - \mu_2) + (\beta_{m,1} - \beta_{m,2}) + (\varepsilon_1 - \varepsilon_2)
```

What remains is chemistry plus noise. That is a selectivity measurement.

**Across two documents**, the offsets do not cancel:

```latex
\delta_{\text{cross}} = (\mu_1 - \mu_2) + (\beta_{m,1} - \beta_{m,2}) + (a_{d_1} - a_{d_2}) + (\varepsilon_1 - \varepsilon_2)
```

The extra term `a_{d1} - a_{d2}` has nothing to do with the molecule. Two labs
differing by one log unit in how they run the assay manufacture a ten-fold
"selectivity" for every compound they happen to share.

## The prediction this makes, and the test

If document offsets are additive and shared within a paper, then

```latex
\operatorname{Var}(\delta_{\text{cross}}) - \operatorname{Var}(\delta_{\text{within}}) \approx 2\sigma^2_{\text{doc}}
```

because two independent offsets enter the cross delta and none enters the within
delta. This is falsifiable: if the two sides disagree, the additive-shared-offset
model is wrong and the whole decomposition is mis-specified.

### Measured on this dataset

| Quantity | Value | n |
| --- | --- | --- |
| Var(delta) within-document | 1.0903 | 533 |
| Var(delta) cross-document | 2.3496 | 19 |
| Difference | 1.2593 | |
| Implied sigma^2_doc | **0.6296** | |

Cross-document deltas are **2.15x more variable** than within-document deltas,
in the predicted direction. An implied between-document standard deviation of
sqrt(0.6296) = 0.79 log units is also the right order: comparable to the ~0.5-0.7
log unit reproducibility floor reported for heterogeneous public affinity data.

**Weight this honestly.** The cross-document set holds only 19 pairs, so its
variance is estimated imprecisely and 2.15x carries a wide interval. The result
is consistent with the model and is not on its own strong evidence. Block 2's
REML fit estimates sigma^2_doc independently; agreement between that estimate and
the 0.6296 above is the real test.

## Why pooling would destroy the experiment

Pooling the two sets does not average the confound away — it makes it invisible.
The document random effect would then be estimating a quantity that pooling had
already smeared across every row, and ICC_doc would come back misleadingly small
precisely because the contamination had been mixed in evenly.

The confound has to be kept in its own labelled arm to remain measurable. Hence
`pair_kind` on every row of `data/processed/pairs.parquet`, and hence the within
set being primary.

## What the data turned out to look like

Of 552 pairs, **533 are within-document across 33 documents** and only 19 are
cross-document. The fear motivating this design -- that the 486 pairs carried
from earlier work were mostly cross-document -- proved unfounded. Nearly all
pairing happens inside single papers, because a molecule tested against both
enzymes is almost always tested against both in the same campaign.

This is a good outcome, and it does not make the distinction unnecessary. It is
only known to be a good outcome *because* the two sets were built and labelled
separately.

## Consequence for activation steering (epic KAN-176)

If the selectivity direction recovered in representation space is partly a
document direction, then steering along it steers toward an assay protocol
rather than a molecular property. Generated molecules would score well on a
model trained to predict a laboratory's habits. A within-document delta is the
only version of the target variable for which that failure mode is excluded by
construction.

## Residual limitation

One document is a proxy for one laboratory, and an imperfect one in both
directions: a single paper can contain several genuinely different assays (48
documents hold 86 assays here), and one group publishing repeatedly yields
several documents that share an offset the model treats as independent. The
second is the more serious of the two. The leave-one-document-out check guards
against a single paper dominating, but not against a correlated cluster of
papers from one group. Worth a line in the block-2 limitations.
