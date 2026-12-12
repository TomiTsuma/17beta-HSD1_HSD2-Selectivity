# 17β-HSD1 / 17β-HSD2 selectivity variance screen

**Jira:** KAN-193 (epic KAN-176, activation steering) · **ChEMBL release:** 37 · **Status:** block 1 complete

A go/no-go screen on whether the 17β-HSD1 over 17β-HSD2 selectivity signal in
public ChEMBL data survives assay-source variance — and therefore whether it can
serve as a supervised target for activation steering in generative molecular
design.

The question is not "are these compounds selective?" It is **"is the selectivity
we measure a property of the molecules, or of the laboratories that measured
them?"**

---

## Why selectivity, and not just potency

![How HSD1 and HSD2 control estradiol, and why selectivity decides the therapeutic effect](docs/images/estradiol-balance.png)

17β-HSD1 reduces estrone (E1, weak) to estradiol (E2, potent). 17β-HSD2 runs
predominantly the other way, oxidising E2 back to E1. Endometriosis and other
estrogen-dependent diseases are driven by E2, so the therapeutic aim is to
*lower* it.

That makes selectivity the whole mechanism rather than a safety nicety. A
compound inhibiting HSD1 lowers E2. The same compound inhibiting HSD2 raises it.
A dual inhibitor does both at once and achieves nothing.

For generation, the consequence is direct: the objective is **δ = pHSD1 − pHSD2**,
not pHSD1. A model trained to maximise potency alone will produce molecules that
hit both enzymes, because the two are homologous short-chain dehydrogenases and
potency transfers between them.

---

## The methodological core

A delta built from two measurements made in *different papers* is a
between-laboratory contrast, not a selectivity measurement. The document offset
cancels within a paper and does not cancel across papers.

So the pipeline builds **two labelled pair sets** — within-document and
cross-document — and never pools them. See `docs/within-document-pairing.md`
for the algebra and the falsifiable prediction it makes.

Measured on this dataset:

| Quantity | Value | n |
| --- | --- | --- |
| Var(δ) within-document | 1.0903 | 533 |
| Var(δ) cross-document | 2.3496 | 19 |
| Implied σ²_doc | 0.6296 | |

Direction as predicted; the cross-document n is small, so this is indicative
rather than conclusive. Block 2's REML fit tests it properly.

---

## Pipeline

```
data/raw/*.csv                    ChEMBL activity exports (write-once)
  └─ hsd/sources.py               adapter → canonical typed frame
     └─ hsd/clean.py              funnel steps 1-7, every count logged
        └─ hsd/dedup.py           assay- then document-level collapse
           └─ hsd/pairs.py        within/cross pairs, δ, censoring bounds
              └─ hsd/scaffolds.py Bemis-Murcko + steroidal SMARTS flag
                 └─ hsd/variance.py   REML decomposition  [block 2 runs this]
```

`hsd/verify.py` runs the verification battery across all stages;
`hsd/config.py` holds every threshold exactly once, pre-registered 2026-12-12.

### Current shape of the data

```
raw 1820  →  cleaned 1295  →  collapsed 1288  →  pairs 552
                                      within 533 (33 documents) · cross 19
```

9/9 automated checks pass. One manual spot-check awaits a human
(`reports/verification.md`).

---

## Run it

```bash
pip install -e .
python3 scripts/add_scaffolds.py      # scaffolds + steroidal flag
python3 scripts/verify.py             # verification battery → reports/
python3 -m pytest tests/ -v           # includes the toy variance gate
```

`tests/test_variance_toy.py` is the gate that protects block 2: a six-pair
fixture with variance components worked out by hand (ICC_doc = 0.8192). Any
implementation that cannot reproduce it is not trusted with the real pairs.

---

## Findings

`docs/findings/` holds a numbered register of everything the build turned up —
including five entries that correct an assumption in the original plan. The ones
that change decisions:

| | Finding |
| --- | --- |
| F002 | 293 cell-based assays are typed `assay_type` = B; `bao_format` carries the filter instead |
| F005 | 533 of 552 pairs are within-document — the stop gate clears comfortably |
| F009 | Median \|δ\| is **0.74** against a pre-registered 1.0 criterion — one go condition is currently unmet |
| F010 | The pair set is **0% steroidal**; pairing silently excludes the chemotype |
| F011 | One document supplies 18% of pairs with one ninth the variance |
| F014 | That document assays the **oxidative** direction — HSD1 run backwards |

---

## Scientific basis

Full annotated bibliography with verified DOIs in `sources/README.md`;
BibTeX in `sources/references.bib`. The thinking rests on two groups of papers.

### Target biology

- **He W, Gauri M, Li T, Wang R, Lin S-X.** Current knowledge of the
  multifunctional 17β-hydroxysteroid dehydrogenase type 1 (HSD17B1).
  *Gene* 2016;588(1):54–61. [doi:10.1016/j.gene.2016.04.031](https://doi.org/10.1016/j.gene.2016.04.031)
  — HSD17B1 biology; why no inhibitor has reached the clinic (residual
  estrogenicity of estrogen-analogue inhibitors); and critically, that
  **steroidal inhibitors bind the substrate site while non-steroidal inhibitors
  bind primarily the cofactor site**. PDF in `sources/`.

- **Puranen TJ, et al.** Characterization of ... human 17β-hydroxysteroid
  dehydrogenase type 2. *Endocrinology* 1999;140(7):3334–41.
  [doi:10.1210/endo.140.7.6861](https://doi.org/10.1210/endo.140.7.6861)
  — the citation establishing HSD17B2 as **predominantly oxidative and
  inactivating**. This is what makes selectivity load-bearing.

- **Wu L, et al.** Expression cloning and characterization of human
  17β-HSD type 2. *J Biol Chem* 1993;268(17):12964–9. PMID 8099587
  — original cloning. Note it describes *interconversion*: write "predominantly
  oxidative", not "catalyses the reverse reaction".

- **Casey ML, MacDonald PC, Andersson S.** 17β-HSD type 2: chromosomal
  assignment and progestin regulation in human endometrium.
  *J Clin Invest* 1994;94(5):2135–41. [doi:10.1172/JCI117569](https://doi.org/10.1172/JCI117569)

- **Salama SA, et al.** Effect of TNF-α on estrogen metabolism and endometrial
  cells. *J Clin Endocrinol Metab* 2009;94(1):285–93.
  [doi:10.1210/jc.2008-1389](https://doi.org/10.1210/jc.2008-1389)
  — treats HSD17B1 and HSD17B2 as an opposed activation/inactivation pair in
  endometrial tissue.

### Why the variance question is worth asking

- **Kramer C, Kalliokoski T, Gedeck P, Vulpetti A.** The experimental
  uncertainty of heterogeneous public Kᵢ data. *J Med Chem* 2012;55(11):5165–73.
  [doi:10.1021/jm300131x](https://doi.org/10.1021/jm300131x)
  — ChEMBL Ki reproducibility: SD 0.54 pKi units. Also: 90% of ChEMBL pairs are
  repeated citations of one measurement.

- **Kalliokoski T, Kramer C, Vulpetti A, Gedeck P.** Comparability of mixed
  IC₅₀ data. *PLoS ONE* 2013;8(4):e61007.
  [doi:10.1371/journal.pone.0061007](https://doi.org/10.1371/journal.pone.0061007)
  — IC50 SD about 25% larger than Ki's.

- **Landrum GA, Riniker S.** Combining IC₅₀ or Kᵢ values from different sources
  is a source of significant noise. *J Chem Inf Model* 2024;64(5):1560–7.
  [doi:10.1021/acs.jcim.4c00049](https://doi.org/10.1021/acs.jcim.4c00049)
  — under minimal curation, **27% of repeat measurements differ by more than one
  log unit**. The direct justification for treating 1.0 log unit as near the
  noise floor, and for preferring within-document pairs.

### Still to cite

ChEMBL itself (2024 *Nucleic Acids Research* database issue) — not yet verified.
A source for the endometriosis mechanism (progesterone resistance → loss of
HSD17B2) if Chapter 6 argues it; none of the above establishes it.

---

## Reproducibility

`data/raw/` is write-once; `docs/extraction.md` records exactly how it was
produced, including three routes that failed first. `sources.py` exposes
`provenance()`, which SHA-256 hashes each input file so any figure can be traced
to the bytes that produced it. Pin `pandas` in `pyproject.toml` before any
figure is published — the development machines here already disagree on version.
