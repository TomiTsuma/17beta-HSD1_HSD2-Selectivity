# Findings register — KAN-193

Empirical findings from the block-1 build. One file each. A finding is recorded
here when it changes a decision, corrects a stated assumption, or needs to reach
Dr. Zaid.

| ID | Date | Finding | Impact |
| --- | --- | --- | --- |
| [F001](F001-release-gap-immaterial.md) | 2026-12-12 | ChEMBL v34 and live release give identical IC50 counts | Defuses open question 1 |
| [F002](F002-cell-assays-typed-as-binding.md) | 2026-12-12 | 293 cell-based assays are typed `assay_type` = B | Changed the funnel |
| [F003](F003-ki-negligible.md) | 2026-12-12 | Ki totals 14 rows across both targets | Answers open question 2 |
| [F004](F004-pipeline-reproduces-earlier-counts.md) | 2026-12-12 | Rebuild lands within 2 rows of the remembered counts | Corroborates earlier work |
| [F005](F005-within-document-pairs-dominate.md) | 2026-12-12 | 533 of 552 pairs are within-document | Stop gate cleared |
| [F006](F006-variance-ratio-holds.md) | 2026-12-12 | Cross/within variance ratio 2.15x, as predicted | Model not falsified |
| [F007](F007-censoring-direction-reversed.md) | 2026-12-12 | Censoring concentrates on HSD1, not HSD2 | Corrects a plan claim |
| [F008](F008-replicates-too-rare-for-noise-floor.md) | 2026-12-12 | Only 4 and 3 replicate collisions | Kills a planned estimator |
| [F009](F009-median-abs-delta-below-threshold.md) | 2026-12-12 | Median abs delta 0.74 vs 1.0 criterion | **Go criterion at risk** |
| [F010](F010-pair-set-is-entirely-non-steroidal.md) | 2026-12-12 | Pair set is 0% steroidal; pairing filters the chemotype | **Corrects plan; bounds scope** |
| [F011](F011-one-document-dominates-and-is-atypical.md) | 2026-12-12 | One document = 18% of pairs, 1/9th the variance | **Risk to block-2 ICC** |
| [F012](F012-therapeutic-rationale.md) | 2026-12-12 | Therapeutic rationale; no clinical inhibitor due to residual estrogenicity | Grounds the study |
| [F013](F013-chemotype-determines-binding-site.md) | 2026-12-12 | Steroidal bind substrate site, non-steroidal bind cofactor site | **Validates F010; mechanism hypothesis** |
| [F014](F014-dominant-document-runs-the-reverse-reaction.md) | 2026-12-12 | CHEMBL5052845 assays the oxidative direction | **Resolves F011's open question** |
| [F015](F015-hsd2-is-the-inactivating-enzyme.md) | 2026-12-12 | HSD17B2 predominantly oxidative/inactivating — sourced | **Closes F012's gap** |
