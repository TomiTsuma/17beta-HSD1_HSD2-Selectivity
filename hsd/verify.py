"""The verification battery.

Each check returns a CheckResult rather than raising, so a full report is
produced in one pass and failures are visible together. Checks that need a
human are reported as 'manual' with the material to inspect.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
import pandas as pd

from hsd import config as c

Status = Literal["pass", "fail", "manual", "skip"]


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: Status
    detail: str

    def __str__(self) -> str:
        mark = {"pass": "PASS", "fail": "FAIL", "manual": "MANUAL", "skip": "SKIP"}[self.status]
        return f"[{mark:6s}] {self.name}: {self.detail}"


def check_raw_counts(raw: pd.DataFrame) -> CheckResult:
    """Retrieval completeness against the API totals recorded in docs/extraction.md."""
    expected = {"HSD1": 955, "HSD2": 865}
    got = raw["target"].value_counts().to_dict()
    bad = {k: (expected[k], got.get(k)) for k in expected if got.get(k) != expected[k]}
    if bad:
        return CheckResult("raw row counts", "fail", f"expected vs got {bad}")
    return CheckResult("raw row counts", "pass", f"{got} matches api_total")


def check_pchembl_recomputation(cleaned: pd.DataFrame, tol: float = 0.01) -> CheckResult:
    """ChEMBL's pchembl_value must equal 9 - log10(nM) on the measured rows."""
    sub = cleaned[cleaned["pchembl_value"].notna() & ~cleaned["is_censored"]]
    if sub.empty:
        return CheckResult("pChEMBL recomputation", "skip", "no comparable rows")
    recomputed = 9.0 - np.log10(sub["standard_value"])
    diff = (recomputed - sub["pchembl_value"]).abs()
    worst = float(diff.max())
    n_bad = int((diff > tol).sum())
    status: Status = "pass" if n_bad == 0 else "fail"
    return CheckResult(
        "pChEMBL recomputation", status,
        f"{len(sub)} rows compared, {n_bad} exceed {tol}, max |diff| = {worst:.4f}",
    )


def check_pactivity_range(cleaned: pd.DataFrame) -> CheckResult:
    lo, hi = c.PACTIVITY_RANGE
    out = cleaned[~cleaned["p_activity"].between(lo, hi)]
    status: Status = "pass" if out.empty else "fail"
    return CheckResult("pActivity range", status, f"{len(out)} rows outside [{lo}, {hi}]")


def check_dedup_idempotent(collapsed: pd.DataFrame) -> CheckResult:
    from hsd.dedup import collapse
    again, _ = collapse(collapsed)
    same_rows = len(again) == len(collapsed)
    key = ["target", c.PARENT_KEY, "document_chembl_id"]
    a = collapsed.sort_values(key)["p_activity"].to_numpy()
    b = again.sort_values(key)["p_activity"].to_numpy()
    same_vals = same_rows and np.allclose(a, b, equal_nan=True)
    status: Status = "pass" if same_vals else "fail"
    return CheckResult(
        "dedup idempotence", status,
        f"{len(collapsed)} -> {len(again)} rows, values identical = {same_vals}",
    )


def check_pair_labelling(pairs: pd.DataFrame) -> CheckResult:
    within = pairs[pairs["pair_kind"] == "within"]
    cross = pairs[pairs["pair_kind"] == "cross"]
    bad_within = int((within["document_hsd1"] != within["document_hsd2"]).sum())
    bad_cross = int((cross["document_hsd1"] == cross["document_hsd2"]).sum())
    status: Status = "pass" if bad_within == 0 and bad_cross == 0 else "fail"
    return CheckResult(
        "pair labelling", status,
        f"{bad_within} within-pairs span documents, {bad_cross} cross-pairs share one",
    )


def check_delta_arithmetic(pairs: pd.DataFrame) -> CheckResult:
    diff = (pairs["delta"] - (pairs["p_hsd1"] - pairs["p_hsd2"])).abs()
    n_bad = int((diff > 1e-9).sum())
    status: Status = "pass" if n_bad == 0 else "fail"
    return CheckResult("delta arithmetic", status, f"{n_bad} rows where delta != p1 - p2")


def check_bound_direction(pairs: pd.DataFrame) -> CheckResult:
    """A '>' on HSD2 must give a lower bound; on HSD1, an upper bound."""
    expected = np.select(
        [
            ~pairs["censored_hsd1"] & ~pairs["censored_hsd2"],
            pairs["censored_hsd1"] & ~pairs["censored_hsd2"],
            ~pairs["censored_hsd1"] & pairs["censored_hsd2"],
        ],
        ["exact", "upper", "lower"],
        default="unknown",
    )
    n_bad = int((expected != pairs["delta_bound"]).sum())
    status: Status = "pass" if n_bad == 0 else "fail"
    counts = pairs["delta_bound"].value_counts().to_dict()
    return CheckResult("censoring bound direction", status, f"{n_bad} mislabelled; {counts}")


def check_censored_fraction(pairs: pd.DataFrame) -> CheckResult:
    frac = float((pairs["delta_bound"] != "exact").mean())
    status: Status = "pass" if frac < c.CENSORED_FRACTION_PROVISIONAL else "fail"
    note = "table is provisional" if status == "fail" else "within tolerance"
    return CheckResult(
        "censored fraction", status,
        f"{frac:.1%} of pairs censored (threshold {c.CENSORED_FRACTION_PROVISIONAL:.0%}) -- {note}",
    )


def check_variance_ratio(pairs: pd.DataFrame) -> CheckResult:
    """Var(cross) should exceed Var(within) by about 2 * sigma^2_doc."""
    w = pairs.loc[pairs["pair_kind"] == "within", "delta"]
    x = pairs.loc[pairs["pair_kind"] == "cross", "delta"]
    if len(x) < 2:
        return CheckResult("variance ratio", "skip", "too few cross-document pairs")
    vw, vx = float(w.var()), float(x.var())
    implied = (vx - vw) / 2
    status: Status = "pass" if vx > vw else "fail"
    return CheckResult(
        "variance ratio", status,
        f"within {vw:.4f} (n={len(w)}), cross {vx:.4f} (n={len(x)}), "
        f"implied sigma^2_doc {implied:.4f} -- n is small, treat as indicative",
    )


def spot_check_sample(pairs: pd.DataFrame, cleaned: pd.DataFrame, n: int = 5, seed: int = 0) -> tuple[CheckResult, pd.DataFrame]:
    """Draw pairs for a human to read back against their assay descriptions."""
    sample = pairs[pairs["pair_kind"] == "within"].sample(n=n, random_state=seed)
    desc = cleaned.drop_duplicates("assay_chembl_id").set_index("assay_chembl_id")["assay_description"]
    table = sample[["pair_id", "parent_molecule_chembl_id", "document_chembl_id",
                    "assay_hsd1", "assay_hsd2", "p_hsd1", "p_hsd2", "delta"]].copy()
    table["desc_hsd1"] = table["assay_hsd1"].map(desc)
    table["desc_hsd2"] = table["assay_hsd2"].map(desc)
    return CheckResult(
        "source spot-check", "manual",
        f"{n} pairs drawn (seed {seed}); read each description and confirm the intended enzyme",
    ), table


def run_checks(raw: pd.DataFrame, cleaned: pd.DataFrame, collapsed: pd.DataFrame, pairs: pd.DataFrame) -> list[CheckResult]:
    return [
        check_raw_counts(raw),
        check_pchembl_recomputation(cleaned),
        check_pactivity_range(cleaned),
        check_dedup_idempotent(collapsed),
        check_pair_labelling(pairs),
        check_delta_arithmetic(pairs),
        check_bound_direction(pairs),
        check_censored_fraction(pairs),
        check_variance_ratio(pairs),
    ]


def to_frame(results: list[CheckResult]) -> pd.DataFrame:
    return pd.DataFrame([{"check": r.name, "status": r.status, "detail": r.detail} for r in results])