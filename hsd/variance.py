"""Variance decomposition of the selectivity delta.

Two estimators. `moments` is the ANOVA/Henderson computation, exact for a
balanced crossed design -- it exists to be validated against the hand-worked
toy. `reml` is the real estimator for the unbalanced data.

Nothing here should be run on data/processed/pairs.parquet until the block-2
decision is formally opened. Seeing a real ICC before the thresholds are
locked would void the pre-registration in the plan.
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from hsd import config as c

DELTA = "delta"
DOC = "document_chembl_id"
SCAF = "scaffold_id"


@dataclass(frozen=True)
class VarianceResult:
    components: dict[str, float]
    icc_doc: float
    n_pairs: int
    n_documents: int
    n_scaffolds: int
    method: str
    balanced: bool
    icc_ci: tuple[float, float] | None = None
    permutation_null: np.ndarray | None = None
    loo_icc: dict[str, float] = field(default_factory=dict)
    within_cross: dict[str, float] = field(default_factory=dict)

    @property
    def total_variance(self) -> float:
        return sum(self.components.values())

    @property
    def verdict(self) -> str:
        """The pre-registered rule, applied. Counts are checked by the caller."""
        if self.icc_doc <= c.ICC_GO_MAX:
            return "go (on ICC alone)"
        if self.icc_doc >= c.ICC_NOGO_MIN:
            return "no-go"
        return "conditional -- supervisor decision"

    def __str__(self) -> str:
        parts = " ".join(f"{k}={v:.4f}" for k, v in self.components.items())
        return (f"[{self.method}] {parts} total={self.total_variance:.4f} "
                f"ICC_doc={self.icc_doc:.4f} -> {self.verdict} "
                f"(n={self.n_pairs}, docs={self.n_documents}, scaffolds={self.n_scaffolds})")


def _require(df: pd.DataFrame, cols: tuple[str, ...]) -> None:
    missing = [col for col in cols if col not in df.columns]
    if missing:
        raise KeyError(f"decompose() needs {missing}; present: {sorted(df.columns)[:8]}...")


def _moments(y: np.ndarray, doc: pd.Series, scaf: pd.Series) -> tuple[dict[str, float], bool]:
    """ANOVA variance components. Exact for a balanced crossed design."""
    n = len(y)
    grand = y.mean()
    doc_sizes = doc.value_counts()
    scaf_sizes = scaf.value_counts()
    n_d, n_s = len(doc_sizes), len(scaf_sizes)

    balanced = doc_sizes.nunique() == 1 and scaf_sizes.nunique() == 1

    frame = pd.DataFrame({"y": y, "doc": doc.to_numpy(), "scaf": scaf.to_numpy()})
    doc_means = frame.groupby("doc")["y"].mean()
    scaf_means = frame.groupby("scaf")["y"].mean()

    ss_total = float(((y - grand) ** 2).sum())
    ss_doc = float((doc_sizes.reindex(doc_means.index) * (doc_means - grand) ** 2).sum())
    ss_scaf = float((scaf_sizes.reindex(scaf_means.index) * (scaf_means - grand) ** 2).sum())
    ss_res = ss_total - ss_doc - ss_scaf

    df_doc, df_scaf = n_d - 1, n_s - 1
    df_res = n - 1 - df_doc - df_scaf
    if df_res <= 0:
        raise ValueError(f"no residual degrees of freedom (n={n}, docs={n_d}, scaffolds={n_s})")

    ms_doc, ms_scaf, ms_res = ss_doc / df_doc, ss_scaf / df_scaf, ss_res / df_res

    # Divisor is observations per level: N/n_levels. Exact when balanced.
    v_res = ms_res
    v_doc = max(0.0, (ms_doc - ms_res) / (n / n_d))
    v_scaf = max(0.0, (ms_scaf - ms_res) / (n / n_s))

    return {"doc": v_doc, "scaffold": v_scaf, "residual": v_res}, balanced


def _reml(frame: pd.DataFrame) -> dict[str, float]:
    """Crossed random effects for document and scaffold, fitted by REML."""
    import statsmodels.formula.api as smf

    work = frame.rename(columns={DELTA: "y", DOC: "doc", SCAF: "scaf"}).copy()
    work["_all"] = 1
    model = smf.mixedlm(
        "y ~ 1", work, groups=work["_all"],
        vc_formula={"doc": "0 + C(doc)", "scaffold": "0 + C(scaf)"},
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = model.fit(reml=True)
    vc = dict(zip(fit.model.exog_vc.names, np.asarray(fit.vcomp, dtype=float)))
    return {
        "doc": float(max(0.0, vc.get("doc", 0.0))),
        "scaffold": float(max(0.0, vc.get("scaffold", 0.0))),
        "residual": float(fit.scale),
    }


def decompose(df: pd.DataFrame, *, method: str = "reml") -> VarianceResult:
    """Variance components of delta, with document as the effect under test."""
    _require(df, (DELTA, DOC, SCAF))
    frame = df[[DELTA, DOC, SCAF]].dropna()
    y = frame[DELTA].to_numpy(dtype=float)

    components, balanced = _moments(y, frame[DOC], frame[SCAF])
    if method == "reml":
        components = _reml(frame)
    elif method != "moments":
        raise ValueError(f"unknown method {method!r}; use 'moments' or 'reml'")

    total = sum(components.values())
    return VarianceResult(
        components=components,
        icc_doc=components["doc"] / total if total > 0 else 0.0,
        n_pairs=len(frame),
        n_documents=int(frame[DOC].nunique()),
        n_scaffolds=int(frame[SCAF].nunique()),
        method=method,
        balanced=balanced,
    )


def permutation_null(df: pd.DataFrame, n_perm: int = 1000, seed: int = 0) -> np.ndarray:
    """ICC_doc under shuffled document labels -- the reference for 0.30."""
    _require(df, (DELTA, DOC, SCAF))
    frame = df[[DELTA, DOC, SCAF]].dropna().reset_index(drop=True)
    rng = np.random.default_rng(seed)
    out = np.empty(n_perm)
    for i in range(n_perm):
        shuffled = frame.assign(**{DOC: rng.permutation(frame[DOC].to_numpy())})
        out[i] = decompose(shuffled, method="moments").icc_doc
    return out


def leave_one_document_out(df: pd.DataFrame, method: str = "moments") -> dict[str, float]:
    """ICC_doc with each document dropped in turn."""
    _require(df, (DELTA, DOC, SCAF))
    return {
        str(doc): decompose(df[df[DOC] != doc], method=method).icc_doc
        for doc in df[DOC].dropna().unique()
    }


def within_cross_ratio(pairs: pd.DataFrame) -> dict[str, float]:
    """Var(cross) - Var(within) should be about 2 * sigma^2_doc. Falsifiable."""
    w = pairs.loc[pairs["pair_kind"] == "within", DELTA]
    x = pairs.loc[pairs["pair_kind"] == "cross", DELTA]
    v_w, v_x = float(w.var()), float(x.var())
    return {
        "var_within": v_w, "var_cross": v_x,
        "n_within": len(w), "n_cross": len(x),
        "implied_sigma2_doc": (v_x - v_w) / 2,
    }


def tobit_sensitivity(pairs: pd.DataFrame) -> VarianceResult:
    """Censored-likelihood refit treating '>' rows as bounds, not values.

    Deliberately unimplemented in block 1. The censored fraction is 11.1%
    (verification report), below the 25% provisional threshold, so the
    headline can stand on the relation-'=' subset while this is built.
    """
    raise NotImplementedError(
        "Tobit sensitivity analysis is scheduled for block 2. "
        "Use delta_bound in {'exact'} for the headline figure."
    )