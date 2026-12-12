# Sources — KAN-193

Every entry was verified against its PubMed record on 2026-12-12: titles,
journals, volumes, pages and DOIs are as PubMed returned them, and the claims
attributed below are from the abstracts actually retrieved, not from memory.

`references.bib` holds the same list as BibTeX for Chapter 6.

## PDFs

Only `HSD17B1.pdf` (He et al. 2016) is held here — you supplied it, and it is an
NIH author manuscript (HHS Public Access). The others are **not** stored: they
are under publisher copyright and redistributing them into a repository is not
something to do casually. Fetch them yourself from the links below; four have
free full text in PubMed Central.

| Reference | Free full text |
| --- | --- |
| Puranen 1999 | No — publisher site |
| Wu 1993 | No — JBC archive, often free after 12 months |
| Casey 1994 | Yes — PMC294662 |
| Salama 2009 | Yes — PMC2630861 |
| Mustonen 1997 | Yes — PMC1218546 |
| Landrum 2024 | Yes — PMC10934815 |
| Kalliokoski 2013 | Yes — PMC3628986, open access |

## What each source establishes

### Target biology

**He et al. 2016**, *Gene* 588(1):54–61, doi:10.1016/j.gene.2016.04.031
HSD17B1 reduces E1 to E2 using NADPH; overexpressed in breast tumours, and named
for endometriosis and endometrial cancer. No inhibitor is in clinical use, which
the authors attribute to residual estrogenicity of estrogen-analogue inhibitors.
Crucially for this study: **steroidal inhibitors bind the substrate site (SUB);
non-steroidal inhibitors bind partially SUB but primarily the cofactor site
(COF)**. No crystal structure exists with a non-steroidal inhibitor.
Covers HSD17B1 only — it does not characterise HSD17B2.

**Puranen et al. 1999**, *Endocrinology* 140(7):3334–41, doi:10.1210/endo.140.7.6861
**The citation for the directional claim.** HSD17B2 "primarily converts the
highly active 17β-hydroxysteroids to their inactive keto forms", "efficiently
catalyzed the oxidation of estradiol", physiological role "primarily an
inactivator". Localised to the endoplasmic reticulum.

**Wu et al. 1993**, *J Biol Chem* 268(17):12964–9, PMID 8099587
Original cloning; 387 aa, ER retention motif, high placental mRNA. Describes
**interconversion** of E2 and E1 — so write "predominantly oxidative", not
"catalyses the reverse reaction".

**Casey et al. 1994**, *J Clin Invest* 94(5):2135–41, doi:10.1172/JCI117569
HSD17B2 on chromosome 16q24 (HSD17B1 is 17q12.1). Progestin-regulated, peaking
in mid-to-late secretory endometrium, concentrated in glandular epithelium.
Reports HSD17B1 mRNA **not detected** in normal endometrium — in tension with He
2016; see F015.

**Salama et al. 2009**, *J Clin Endocrinol Metab* 94(1):285–93, doi:10.1210/jc.2008-1389
Endometrial glandular epithelial cells: HSD17B1 among E2 "activation" genes,
HSD17B2 among "inactivation" genes, oppositely regulated by TNF-α.

**Mustonen et al. 1997**, *Biochem J* 325(Pt 1):199–205, doi:10.1042/bj3250199
Mouse. Type 2 "oxidizes both testosterone and oestradiol". Supporting only.

### Data quality — the basis for the decision thresholds

**Kramer et al. 2012**, *J Med Chem* 55(11):5165–73, doi:10.1021/jm300131x
ChEMBL Ki reproducibility: mean error **0.44**, SD **0.54**, median **0.34** pKi
units; maximum achievable R² about 0.81. Also warns that 90% of ChEMBL pairs are
repeated citations of a single measurement — which is what `potential_duplicate`
in the funnel removes.

**Kalliokoski et al. 2013**, *PLoS ONE* 8(4):e61007, doi:10.1371/journal.pone.0061007
IC50 standard deviation is about **25% larger** than Ki's, giving roughly 0.68
log units for IC50. A Ki→IC50 conversion factor of 2 is recommended.

**Landrum & Riniker 2024**, *J Chem Inf Model* 64(5):1560–7, doi:10.1021/acs.jcim.4c00049
Under minimal curation, **27% of repeat measurements of the same compound
against the same target differ by more than one log unit**; maximal metadata
matching reduces this to 13%. The direct justification for treating a 1.0 log
unit threshold as near the noise floor, and for preferring within-document pairs.

## Still to add

**ChEMBL itself must be cited** for the database. The current citation is the
2024 *Nucleic Acids Research* database issue paper (Zdrazil et al.). It has
**not** been verified here — look it up and add it before submission, along with
the exact release string from
`https://www.ebi.ac.uk/chembl/api/data/status.json`.

A source is also needed for the endometriosis mechanism (progesterone resistance
→ loss of HSD17B2 → E2 accumulation) if Chapter 6 argues it. None of the above
establishes it.
