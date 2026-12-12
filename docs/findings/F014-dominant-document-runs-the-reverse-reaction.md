# F014 — The dominant document measures the non-physiological direction

**Date:** 2026-12-12 · **Resolves:** the open question in F011
**Source:** He et al. 2016, *Gene* 588(1):54–61

## The question F011 could not answer

CHEMBL5052845 supplies 96 of 533 within-document pairs (18%) with one ninth the
variance of everything else. Its assay reads:

> "Inhibition of HSD17B1 (unknown origin) using **estradiol as substrate**
> incubated for 3 hrs and measured after 1 hr by **NADH Glo** luminescence assay"

Most other assays in the set use estrone (E1) as substrate. F011 flagged the
discrepancy as a biochemistry judgement outside the pipeline's reach.

## What the review establishes

17β-HSD1's physiological reaction is the **reduction** of E1 to E2, with NADPH
consumed. The review is explicit that cofactor availability "largely governs the
enzyme's catalytic direction towards estrone reduction".

An assay supplying **estradiol** as substrate and detecting **NADH** is reading
the **oxidative** direction, E2 → E1. That is the enzyme run backwards relative
to the reaction every therapeutic argument depends on.

Combined with "unknown origin" for the enzyme preparation, this document is the
weakest-provenance block in the dataset and simultaneously the largest.

## Why this is not a licence to drop it

Excluding 18% of the pairs after seeing that they shrink the apparent effect
would be exactly the kind of post-hoc choice the pre-registration exists to
prevent. The decision must be made on the biochemistry, by Dr. Zaid, and stated
before the block-2 fit.

## Recommended framing for that conversation

Three defensible options, in order of preference:

1. **Report both.** Headline on all 533 pairs; a pre-stated sensitivity analysis
   excluding CHEMBL5052845. Leave-one-document-out already covers this.
2. **Add assay direction as a covariate**, if enough documents can be classified
   reductive versus oxidative from their descriptions to make the term estimable.
3. **Exclude on protocol grounds**, justified by reaction direction and unknown
   enzyme origin — defensible only if stated before the fit and applied by rule
   rather than by name.

Dropping it silently is not among the options.
