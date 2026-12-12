from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from hsd import config as c

@dataclass(frozen=True)
class CollisionStats:
    level: str
    n_rows_in: int
    n_groups: int
    n_collided: int
    max_group_size: int
    median_spread: float
    p90_spread: float

    @property
    def collision_rate(self) -> float:
        return self.n_collided / self.n_groups if self.n_groups else 0.0


@dataclass
class CollisionReport:
    stages: list[CollisionStats]

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame([{
            "level": s.level, 
            "rows_in": s.n_rows_in, 
            "groups": s.n_groups,
            "collided": s.n_collided, 
            "collision_rate": round(s.collision_rate, 4),
            "max_group": s.max_group_size,
            "median_spread_log": round(s.median_spread, 4),
            "p90_spread_log": round(s.p90_spread, 4),
        } for s in self.stages])

    def __str__(self) -> str:
        return self.to_frame().to_string(index=False)


def _aggregate(df: pd.DataFrame, keys: list[str], level: str) -> tuple[pd.DataFrame, CollisionStats]:
    """Collapse to one row per key group.

    Vectorised rather than groupby.apply: no reliance on `include_groups`,
    which only exists in pandas >= 2.2.
    """
    grouped = df.groupby(keys, dropna=False, sort=False)
    sizes = grouped.size()

    # A group mixing measured and censored rows uses only the measured ones.
    has_measured = grouped["is_censored"].transform(lambda s: (~s).any())
    use = df[(~df["is_censored"]) | (~has_measured)]
    used = use.groupby(keys, dropna=False, sort=False)

    agg = used.agg(
        _p=("p_activity", "median"),
        _v=("standard_value", "median"),
        _spread=("p_activity", lambda s: float(s.max() - s.min())),
    )

    out = used.first()
    out["p_activity"] = agg["_p"]
    out["standard_value"] = agg["_v"]
    out["replicate_spread"] = agg["_spread"].fillna(0.0)
    out["n_replicates"] = sizes
    out["is_censored"] = ~grouped["is_censored"].agg(lambda s: bool((~s).any()))
    out["is_cell_assay"] = grouped["is_cell_assay"].agg(lambda s: bool(s.any()))
    out = out.reset_index()

    multi = agg.loc[sizes[sizes > 1].index, "_spread"].dropna() if (sizes > 1).any() else pd.Series(dtype=float)
    stats = CollisionStats(
        level=level,
        n_rows_in=len(df),
        n_groups=int(len(sizes)),
        n_collided=int((sizes > 1).sum()),
        max_group_size=int(sizes.max()) if len(sizes) else 0,
        median_spread=float(multi.median()) if len(multi) else 0.0,
        p90_spread=float(multi.quantile(0.90)) if len(multi) else 0.0,
    )
    return out, stats


def collapse(df: pd.DataFrame) -> tuple[pd.DataFrame, CollisionReport]:
    """Assay-level then document-level collapse. Idempotent."""
    for col in ("p_activity", "is_censored", "is_cell_assay"):
        if col not in df.columns:
            raise KeyError(f"collapse() needs {col!r}; run clean.apply_funnel first")

    assay_keys = ["target", c.PARENT_KEY, "target_chembl_id", "assay_chembl_id"]
    doc_keys = ["target", c.PARENT_KEY, "target_chembl_id", "document_chembl_id"]

    step1, s1 = _aggregate(df, assay_keys, "assay")
    step2, s2 = _aggregate(step1, doc_keys, "document")

    return step2.reset_index(drop=True), CollisionReport([s1, s2])