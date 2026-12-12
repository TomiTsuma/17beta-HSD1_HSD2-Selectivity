"""Load raw ChEMBL exports into one canonical frame.

This module loads, labels and coerces types. It removes no rows: every
exclusion belongs to hsd.clean, where it is counted into the filter log.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

import pandas as pd

from hsd import config as c

RAW_COLUMNS: tuple[str, ...] = (
    "activity_id", "parent_molecule_chembl_id", "molecule_chembl_id",
    "canonical_smiles", "target_chembl_id", "assay_chembl_id", "assay_type",
    "assay_description", "bao_format", "document_chembl_id", "document_year",
    "standard_type", "standard_relation", "standard_value", "standard_units",
    "pchembl_value", "data_validity_comment", "potential_duplicate",
)

FLOAT_COLUMNS = ("standard_value", "pchembl_value")
INT_COLUMNS = ("activity_id", "document_year", "potential_duplicate")

class RawAdapter(Protocol):
    """Anything that can hand back one target's unfiltered records."""
    name: str

    def load(self, target_key: str) -> pd.DataFrame: ...
    def provenance(self, target_key: str) -> dict[str, str]: ...


@dataclass(frozen=True)
class CSVExportAdapter:
    """Reads the browser-exported ChEMBL CSVs in data/raw/ (see docs/extraction.md)."""

    directory: Path = c.DATA_RAW
    release: str = "ChEMBL_37"
    name: str = field(default="chembl_csv_export", init=False)

    def path_for(self, target_key: str) -> Path:
        return self.directory / f"{target_key.lower()}_ic50_raw.csv"

    def load(self, target_key: str) -> pd.DataFrame:
        path = self.path_for(target_key)
        if not path.exists():
            raise FileNotFoundError(f"{path} missing. See docs/extraction.md to regenerate.")
        # Read everything as text; pandas' own inference silently turns
        # blank relations into NaN and ids into floats.
        return pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[""])

    def provenance(self, target_key: str) -> dict[str, str]:
        path = self.path_for(target_key)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        return {
            "adapter": self.name,
            "release": self.release,
            "path": str(path.relative_to(c.ROOT)),
            "sha256": digest,
            "bytes": str(path.stat().st_size),
        }


def _coerce(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in FLOAT_COLUMNS:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    for col in INT_COLUMNS:
        out[col] = pd.to_numeric(out[col], errors="coerce").astype("Int64")
    for col in out.columns:
        if col not in FLOAT_COLUMNS and col not in INT_COLUMNS:
            out[col] = out[col].astype("string")
    return out


def load_raw(target_key: str, adapter: RawAdapter | None = None) -> pd.DataFrame:
    """One target's records, labelled and typed. No rows removed."""
    if target_key not in c.TARGETS:
        raise KeyError(f"unknown target {target_key!r}; expected one of {tuple(c.TARGETS)}")
    adapter = adapter or CSVExportAdapter()
    df = adapter.load(target_key)

    missing = set(RAW_COLUMNS) - set(df.columns)
    if missing:
        raise KeyError(f"{target_key}: adapter returned frame missing {sorted(missing)}")

    expected_id = c.TARGETS[target_key]
    contaminants = set(df["target_chembl_id"].dropna().unique()) - {expected_id}
    if contaminants:
        raise ValueError(f"{target_key}: expected only {expected_id}, also found {sorted(contaminants)}")

    df = _coerce(df.loc[:, list(RAW_COLUMNS)])
    df.insert(0, "target", target_key)
    df["target"] = df["target"].astype("string")
    return df


def load_all(adapter: RawAdapter | None = None) -> pd.DataFrame:
    """Both targets stacked into one frame, in a stable row order."""
    adapter = adapter or CSVExportAdapter()
    frames = [load_raw(k, adapter) for k in c.TARGETS]
    out = pd.concat(frames, ignore_index=True)
    return out.sort_values(["target", "activity_id"]).reset_index(drop=True)


def provenance(adapter: RawAdapter | None = None) -> dict[str, dict[str, str]]:
    """Per-target source record for the notebook header and the report."""
    adapter = adapter or CSVExportAdapter()
    return {k: adapter.provenance(k) for k in c.TARGETS}