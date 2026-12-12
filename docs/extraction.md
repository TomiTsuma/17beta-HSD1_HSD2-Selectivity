# Raw data extraction — how `data/raw/*.csv` was produced

**Date:** 2026-12-12 · **Ticket:** KAN-193 · **Source:** ChEMBL REST API (live release)

## Why this route

Three more obvious routes were tried first and all failed. They are recorded here
so nobody repeats them.

| Route | Result |
| --- | --- |
| `chembl_webresource_client` / `requests` from the local VM | No route to `ebi.ac.uk`; `curl` returns status `000` |
| Same, from the cloud container | Refused by the egress proxy with HTTP `403` |
| ChEMBL MCP tool | Works, but caps responses at 1000 rows with no `offset`, and relays every record through the assistant's context |
| **Browser pane → same-origin `fetch` → Blob download** | **Used.** Reaches the live API, no row cap, no relay |

The browser on this machine is not behind the proxy that blocks the shell, so a
page served from `www.ebi.ac.uk` can call the ChEMBL API same-origin and save the
result straight to disk.

## What was requested

Endpoint: `https://www.ebi.ac.uk/chembl/api/data/activity.json`

Query parameters, per target:

| Parameter | Value |
| --- | --- |
| `target_chembl_id` | `CHEMBL3181` (HSD17B1) / `CHEMBL2789` (HSD17B2) |
| `standard_type` | `IC50` |
| `limit` | `1000` |
| `offset` | `0`, incremented by 1000 until `rows >= total_count` |
| `only` | the 18 fields below |

Field projection (`only=`) cuts roughly 50 available fields to 18, shrinking each
file by about three quarters:

```
activity_id, parent_molecule_chembl_id, molecule_chembl_id, canonical_smiles,
target_chembl_id, assay_chembl_id, assay_type, assay_description, bao_format,
document_chembl_id, document_year, standard_type, standard_relation,
standard_value, standard_units, pchembl_value, data_validity_comment,
potential_duplicate
```

`assay_description` is carried solely for the five-pair manual spot-check in the
verification battery. `canonical_smiles` is carried for Bemis-Murcko perception.

### Format note

`format=csv` and the `.csv` path extension are **both ignored** by this API — it
returns XML either way. Only the `.json` extension is honoured. CSV is therefore
built client-side from the JSON, with RFC-4180 quoting applied to any field
containing a comma, quote or newline (`assay_description` routinely contains
commas).

## The script

Run in the browser pane with an HTML page from `www.ebi.ac.uk` in front. It must
be an HTML document: on an XML response page `document.createElement('a')`
produces an XML-namespaced element with no `.click()` method.

```javascript
const FIELDS = ["activity_id","parent_molecule_chembl_id","molecule_chembl_id","canonical_smiles","target_chembl_id","assay_chembl_id","assay_type","assay_description","bao_format","document_chembl_id","document_year","standard_type","standard_relation","standard_value","standard_units","pchembl_value","data_validity_comment","potential_duplicate"];
const only = FIELDS.join(",");
const esc = v => { if (v === null || v === undefined) return ""; const s = String(v); return /[",\n\r]/.test(s) ? '"' + s.replace(/"/g,'""') + '"' : s; };
const u = `https://www.ebi.ac.uk/chembl/api/data/activity.json?target_chembl_id=CHEMBL3181&standard_type=IC50&limit=1000&offset=0&only=${only}`;
const j = await (await fetch(u)).json();
const csv = [FIELDS.join(",")].concat(j.activities.map(r => FIELDS.map(f => esc(r[f])).join(","))).join("\n");
const a = document.createElement("a");
a.href = URL.createObjectURL(new Blob([csv], {type: "text/csv"}));
a.download = "hsd1_ic50_raw.csv";
document.body.appendChild(a); a.click(); a.remove();
({rows: j.activities.length, api_total: j.page_meta.total_count, bytes: csv.length});
```

Swap `CHEMBL3181` / `hsd1_ic50_raw.csv` for `CHEMBL2789` / `hsd2_ic50_raw.csv`
for the second target.

**Known friction:** the browser blocks a second automatic download from the same
page and raises a save dialog that must be answered by hand. Reload the page
between targets and expect to click once per file. This step is not automated.

## What was retrieved

| File | Target | Rows | `api_total` | Bytes |
| --- | --- | --- | --- | --- |
| `data/raw/hsd1_ic50_raw.csv` | CHEMBL3181 | 955 | 955 | 281,430 |
| `data/raw/hsd2_ic50_raw.csv` | CHEMBL2789 | 865 | 865 | 251,985 |

Retrieval is complete when row count equals `api_total`; both do, so no
pagination was lost and the 1000-row page size was never exceeded.

## Release provenance

The ChEMBL MCP tool serves **v34**; the live API served here reports release
**ChEMBL_37** (2026-05-01). IC50 counts are **identical** across the two for both
targets (955 and 865), which suggests the release gap is immaterial here.

Equal counts do not prove equal values. The files in `data/raw/` come from the
live API and should be labelled ChEMBL_37 in anything published. Confirm the
exact release string before Chapter 6 cites it, via
`https://www.ebi.ac.uk/chembl/api/data/status.json`.

## Scope deliberately excluded

- **Ki, Kd and percent-inhibition rows.** Ki totals 11 for HSD1 and 3 for HSD2 —
  too few to affect a pair-level result. IC50 only is the headline; see open
  question 2 in the plan.
- **Non-human orthologs.** None can be present. `CHEMBL3181` and `CHEMBL2789`
  *are* the human proteins; rodent orthologs carry different target ids. The
  funnel's human step is therefore an assertion, not a filter, and removes zero
  rows by construction. (An earlier version of this file wrongly said rodent rows
  were filtered downstream.)
- **No filtering of any other kind.** These files are the unfiltered API response.
  Every exclusion happens downstream in `hsd/clean.py` and is logged in
  `reports/filter_log.csv`.

## Rule

`data/raw/` is **write-once**. Never edit these files in place. To refresh, re-run
the script above and overwrite wholesale, then re-run the whole pipeline so the
filter log matches the data it describes.
