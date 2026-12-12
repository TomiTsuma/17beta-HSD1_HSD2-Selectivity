"""Form matched pairs and compute the selectivity delta.

Two sets are produced and labelled, never pooled: within-document pairs,
where both measurements share a document, and cross-document pairs. The
within set is primary; the cross set exists to measure the confound.
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd

from hsd import config as c

PAIR_COLUMNS = [
    "pair_id", "parent_molecule_chembl_id", "canonical_smiles", "pair_kind",
    "document_hsd1", "document_hsd2", "assay_hsd1", "assay_hsd2",
    "p_hsd1", "p_hsd2", "delta", "delta_bound",
    "censored_hsd1", "censored_hsd2", "cell_either",
    "year_hsd1", "year_hsd2",
]

def _bound_kind(cens_1: bool, cens_2: bool) -> str:
    """Which way a censored measurement pushes the delta.

    A '>' row means IC50 exceeds the reported value, so the stored
    p_activity is an UPPER bound on the true value.
      delta = p_hsd1 - p_hsd2
      p_hsd1 an upper bound  -> delta is an upper bound
      p_hsd2 an upper bound  -> -p_hsd2 is a lower bound -> delta is a LOWER bound
    The common case is a selective compound inactive on HSD2, which makes the
    computed delta a lower bound: true selectivity is at least this large.
    """
    if not cens_1 and not cens_2:
        return "exact"
    if cens_1 and not cens_2:
        return "upper"
    if cens_2 and not cens_1:
        return "lower"
    return "unknown"

def _assemble(rows_1: pd.DataFrame, rows_2: pd.DataFrame, kind: str) -> list[dict]:
    out = []
    for (_, a), (_, b) in itertools.product(rows_1.iterrows(), rows_2.iterrows()):
        if kind == "within" and a["document_chembl_id"] != b["document_chembl_id"]:
            continue
        if kind == "cross" and a["document_chembl_id"] == b["document_chembl_id"]:
            continue
        out.append({
            "parent_molecule_chembl_id": a[c.PARENT_KEY],
            "canonical_smiles": a.get("canonical_smiles"),
            "pair_kind": kind,
            "document_hsd1": a["document_chembl_id"],
            "document_hsd2": b["document_chembl_id"],
            "assay_hsd1": a.get("assay_chembl_id"),
            "assay_hsd2": b.get("assay_chembl_id"),
            "p_hsd1": a["p_activity"],
            "p_hsd2": b["p_activity"],
            "delta": a["p_activity"] - b["p_activity"],
            "delta_bound": _bound_kind(bool(a["is_censored"]), bool(b["is_censored"])),
            "censored_hsd1": bool(a["is_censored"]),
            "censored_hsd2": bool(b["is_censored"]),
            "cell_either": bool(a.get("is_cell_assay", False) or b.get("is_cell_assay", False)),
            "year_hsd1": a.get("document_year"),
            "year_hsd2": b.get("document_year"),
        })
    return out



def build_pairs(df: pd.DataFrame) -> pd.DataFrame:
    """Every within- and cross-document pair, labelled by kind."""
    for col in ("target", "p_activity", "is_censored", "document_chembl_id"):
        if col not in df.columns:
            raise KeyError(f"build_pairs() needs {col!r}; run dedup.collapse first")

    records: list[dict] = []
    for mol, g in df.groupby(c.PARENT_KEY, sort=True):
        rows_1 = g[g["target"] == "HSD1"]
        rows_2 = g[g["target"] == "HSD2"]
        if rows_1.empty or rows_2.empty:
            continue
        records += _assemble(rows_1, rows_2, "within")
        records += _assemble(rows_1, rows_2, "cross")

    if not records:
        return pd.DataFrame(columns=PAIR_COLUMNS)

    out = pd.DataFrame.from_records(records)
    out.insert(0, "pair_id", [f"P{i:05d}" for i in range(1, len(out) + 1)])
    out["document_chembl_id"] = np.where(
        out["pair_kind"] == "within", out["document_hsd1"], pd.NA
    )
    return out.loc[:, PAIR_COLUMNS + ["document_chembl_id"]].reset_index(drop=True)


def summarise(pairs: pd.DataFrame) -> pd.DataFrame:
    """Counts and delta location by pair kind -- the table block 2 opens with."""
    g = pairs.groupby("pair_kind")
    return pd.DataFrame({
        "n_pairs": g.size(),
        "n_molecules": g["parent_molecule_chembl_id"].nunique(),
        "n_documents": g["document_hsd1"].nunique(),
        "median_delta": g["delta"].median().round(3),
        "median_abs_delta": g["delta"].apply(lambda s: s.abs().median()).round(3),
        "var_delta": g["delta"].var().round(4),
        "pct_exact": (g["delta_bound"].apply(lambda s: (s == "exact").mean()) * 100).round(1),
    })