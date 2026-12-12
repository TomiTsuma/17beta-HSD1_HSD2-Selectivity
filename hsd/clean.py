"""The filter funnel: steps 1-7, with every row count logged.

Nothing is dropped silently. Each step records what it removed and why, and
the log is written to reports/filter_log.csv as the block's audit trail.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from hsd import config as c

CELL_BASED_BAO = "BAO_0000219"
CELL_PATTERN = r"cell|T47D|MCF|HEK|CHO|\bline\b"


@dataclass(frozen=True)
class FilterStep:
    step: int
    rule: str
    note: str
    n_in: int
    n_out: int
    n_hsd1: int
    n_hsd2: int

    @property
    def removed(self) -> int:
        return self.n_in - self.n_out


@dataclass
class FilterLog:
    steps: list[FilterStep] = field(default_factory=list)

    def add(self, step: int, rule: str, before: pd.DataFrame, after: pd.DataFrame, note: str = "") -> None:
        by = after["target"].value_counts()
        self.steps.append(FilterStep(
            step=step, rule=rule, note=note,
            n_in=len(before), n_out=len(after),
            n_hsd1=int(by.get("HSD1", 0)), n_hsd2=int(by.get("HSD2", 0)),
        ))

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame([{
            "step": s.step, "rule": s.rule, "n_in": s.n_in, "n_out": s.n_out,
            "removed": s.removed, "hsd1": s.n_hsd1, "hsd2": s.n_hsd2, "note": s.note,
        } for s in self.steps])

    def to_csv(self, path=None) -> None:
        path = path or c.FILTER_LOG
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_frame().to_csv(path, index=False)

    def __str__(self) -> str:
        return self.to_frame().to_string(index=False)


# def _p_activity(value_nm: pd.Series) -> pd.Series:
#     """pActivity from a nM concentration: -log10(M) = 9 - log10(nM)."""
#     with np.errstate(divide="ignore", invalid="ignore"):
#         return 9.0 - np.log10(value_nm.astype float if False else value_nm)


def apply_funnel(df: pd.DataFrame) -> tuple[pd.DataFrame, FilterLog]:
    log = FilterLog()
    out = df.copy()
    log.add(0, "raw retrieved", out, out, note=f"{c.CHEMBL_RELEASE_NOTE[:40]}...")

    # Step 1 -- binding assays only
    before = out
    out = out[out["assay_type"] == c.ASSAY_TYPE]
    log.add(1, "assay_type == B", before, out, "functional and ADME endpoints are not comparable potencies")

    # Step 2 -- human target. Guaranteed by target_chembl_id, so assert.
    before = out
    expected = set(c.TARGETS.values())
    assert set(out["target_chembl_id"].unique()) <= expected, "non-target rows present"
    log.add(2, "human target", before, out, "guaranteed by target id; orthologs have distinct ids")

    # Step 2b -- cell-based assays, which assay_type == B does NOT exclude
    before = out
    out = out[out["bao_format"] != CELL_BASED_BAO]
    log.add(3, f"bao_format != {CELL_BASED_BAO}", before, out,
            "cell-based format; potency confounded by permeability and efflux")

    # Step 3 -- admitted endpoints
    before = out
    out = out[out["standard_type"].isin(c.ENDPOINTS)]
    log.add(4, f"standard_type in {c.ENDPOINTS}", before, out, "carried as a column, never pooled silently")

    # Step 4 -- usable units and a value
    before = out
    out = out[(out["standard_units"] == c.STANDARD_UNITS) & out["standard_value"].notna()]
    out = out[out["standard_value"] > 0]
    log.add(5, "units == nM and value > 0", before, out, "precondition for pActivity")

    # Step 5 -- curator validity flags
    before = out
    out = out[out["data_validity_comment"].isna()]
    log.add(6, "data_validity_comment is null", before, out, "removes transcription and author-error rows")

    # Step 6 -- independent measurements
    before = out
    out = out[out["potential_duplicate"].fillna(0) == 0]
    log.add(7, "potential_duplicate == 0", before, out, "drops cited rather than measured values")

    # Step 7 -- relation split: flag, do not drop
    out = out.copy()
    out["is_censored"] = out["standard_relation"].isin(c.CENSORED_RELATIONS)
    out["is_cell_assay"] = out["assay_description"].str.contains(CELL_PATTERN, case=False, na=False, regex=True)
    out["p_activity"] = 9.0 - np.log10(out["standard_value"])
    out["p_activity_is_bound"] = out["is_censored"]

    before = out
    kept = out[out["standard_relation"].isin([c.EQUALITY_RELATION, *c.CENSORED_RELATIONS])]
    log.add(8, "relation is = or censored", before, kept,
            f"{int(kept['is_censored'].sum())} censored rows flagged and retained")

    before = kept
    kept = kept[kept["p_activity"].between(*c.PACTIVITY_RANGE)]
    log.add(9, f"pActivity in {c.PACTIVITY_RANGE}", before, kept, "range sanity on the log scale")

    return kept.reset_index(drop=True), log