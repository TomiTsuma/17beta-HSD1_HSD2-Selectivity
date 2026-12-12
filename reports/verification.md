# Verification report — KAN-193 block 1

Generated from `data/raw/` and `pairs.parquet`. ChEMBL release: ChEMBL_37.

## Automated checks

| Check | Status | Detail |
| --- | --- | --- |
| raw row counts | PASS | {'HSD1': 955, 'HSD2': 865} matches api_total |
| pChEMBL recomputation | PASS | 1187 rows compared, 0 exceed 0.01, max |diff| = 0.0055 |
| pActivity range | PASS | 0 rows outside [3.0, 12.0] |
| dedup idempotence | PASS | 1288 -> 1288 rows, values identical = True |
| pair labelling | PASS | 0 within-pairs span documents, 0 cross-pairs share one |
| delta arithmetic | PASS | 0 rows where delta != p1 - p2 |
| censoring bound direction | PASS | 0 mislabelled; {'exact': 491, 'upper': 43, 'lower': 12, 'unknown': 6} |
| censored fraction | PASS | 11.1% of pairs censored (threshold 25%) -- within tolerance |
| variance ratio | PASS | within 1.0903 (n=533), cross 2.3496 (n=19), implied sigma^2_doc 0.6296 -- n is small, treat as indicative |

## Filter funnel

|   step | rule                            |   n_in |   n_out |   removed |   hsd1 |   hsd2 | note                                                             |
|-------:|:--------------------------------|-------:|--------:|----------:|-------:|-------:|:-----------------------------------------------------------------|
|      0 | raw retrieved                   |   1820 |    1820 |         0 |    955 |    865 | Served by the ChEMBL MCP tool. Live rele...                      |
|      1 | assay_type == B                 |   1820 |    1749 |        71 |    902 |    847 | functional and ADME endpoints are not comparable potencies       |
|      2 | human target                    |   1749 |    1749 |         0 |    902 |    847 | guaranteed by target id; orthologs have distinct ids             |
|      3 | bao_format != BAO_0000219       |   1749 |    1456 |       293 |    688 |    768 | cell-based format; potency confounded by permeability and efflux |
|      4 | standard_type in ('IC50', 'Ki') |   1456 |    1456 |         0 |    688 |    768 | carried as a column, never pooled silently                       |
|      5 | units == nM and value > 0       |   1456 |    1411 |        45 |    678 |    733 | precondition for pActivity                                       |
|      6 | data_validity_comment is null   |   1411 |    1410 |         1 |    677 |    733 | removes transcription and author-error rows                      |
|      7 | potential_duplicate == 0        |   1410 |    1295 |       115 |    622 |    673 | drops cited rather than measured values                          |
|      8 | relation is = or censored       |   1295 |    1295 |         0 |    622 |    673 | 108 censored rows flagged and retained                           |
|      9 | pActivity in (3.0, 12.0)        |   1295 |    1295 |         0 |    622 |    673 | range sanity on the log scale                                    |

## Deduplication collisions

| level    |   rows_in |   groups |   collided |   collision_rate |   max_group |   median_spread_log |   p90_spread_log |
|:---------|----------:|---------:|-----------:|-----------------:|------------:|--------------------:|-----------------:|
| assay    |      1295 |     1291 |          4 |           0.0031 |           2 |              0.4951 |            0.714 |
| document |      1291 |     1288 |          3 |           0.0023 |           2 |              0      |            0     |

Collision counts are a dedup audit, not a noise estimate: too few groups collided for the spread to mean anything (see F008).


## Manual spot-check — awaiting a human

5 pairs drawn (seed 0); read each description and confirm the intended enzyme

For each pair below, read both assay descriptions and confirm they describe the intended enzyme (HSD1 for `desc_hsd1`, HSD2 for `desc_hsd2`). Record the verdict inline.

### P00053 — CHEMBL1915938

- Document: `CHEMBL1914317`
- delta = -2.391  (p_hsd1 4.190, p_hsd2 6.582)
- HSD1 assay `CHEMBL1921533`: Inhibition of human placental 17beta-HSD1 using [2,4,6,7-3H]-estrone as substrate after 10 mins by radio flow detector-based HPLC analysis in presence of NADH as cofactor
- HSD2 assay `CHEMBL1921531`: Inhibition of human placental 17beta-HSD2 assessed as formation of [2,4,6,7-3H]-estrone using [2,4,6,7-3H]-estradiol as substrate after 20 mins by radio flow detector-based HPLC analysis in presence of NAD+ as cofactor
- **Verdict:** _(pass / fail — fill in)_

### P00331 — CHEMBL4441152

- Document: `CHEMBL4359859`
- delta = 0.000  (p_hsd1 8.921, p_hsd2 8.921)
- HSD1 assay `CHEMBL4361954`: Inhibition of human placental cytosolic fraction 17beta-HSD1 using [3H]-E1 as substrate in presence of NAD+ by radio-HPLC analysis
- HSD2 assay `CHEMBL4361953`: Inhibition of human placental microsomal fraction 17beta-HSD2 using [3H]-E2 as substrate in presence of NAD+ by radio-HPLC analysis
- **Verdict:** _(pass / fail — fill in)_

### P00510 — CHEMBL5193462

- Document: `CHEMBL5126623`
- delta = 0.721  (p_hsd1 5.721, p_hsd2 5.000)
- HSD1 assay `CHEMBL5130470`: Inhibition of human placental cytosolic fraction 17beta-HSD1 using [3H]-E1 as substrate in presence of NADH measured after 10 mins by HPLC method
- HSD2 assay `CHEMBL5130471`: Inhibition of human placental microsomal fraction 17beta-HS2 using [3H]-E2 as substrate in presence of NAD+ measured after 10 mins by HPLC method
- **Verdict:** _(pass / fail — fill in)_

### P00499 — CHEMBL5094384

- Document: `CHEMBL5052845`
- delta = 0.670  (p_hsd1 4.670, p_hsd2 4.000)
- HSD1 assay `CHEMBL5053353`: Inhibition of HSD17B1 (unknown origin) using estradiol as substrate incubated for 3 hrs and measured after 1 hr by NADH Glo luminescence assay
- HSD2 assay `CHEMBL5053354`: Inhibition of HSD17B2 (unknown origin) using estradiol as substrate incubated for 45 mins and measured after 1 hr by NADH Glo luminescence assay
- **Verdict:** _(pass / fail — fill in)_

### P00484 — CHEMBL5090943

- Document: `CHEMBL5052845`
- delta = -0.038  (p_hsd1 4.523, p_hsd2 4.561)
- HSD1 assay `CHEMBL5053353`: Inhibition of HSD17B1 (unknown origin) using estradiol as substrate incubated for 3 hrs and measured after 1 hr by NADH Glo luminescence assay
- HSD2 assay `CHEMBL5053354`: Inhibition of HSD17B2 (unknown origin) using estradiol as substrate incubated for 45 mins and measured after 1 hr by NADH Glo luminescence assay
- **Verdict:** _(pass / fail — fill in)_

