"""Bemis-Murcko scaffold perception and the steroidal flag.

Scaffold is the second variance component. The steroidal flag exists because a
near-uniform chemotype makes that component unidentifiable, which must be
detected and reported rather than silently estimated.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import pandas as pd

from rdkit import Chem, RDLogger
from rdkit.Chem.Scaffolds import MurckoScaffold

RDLogger.DisableLog("rdApp.*")

# Gonane: the perhydrocyclopenta[a]phenanthrene 6-6-6-5 skeleton, 17 carbons.
# Ring A atoms 1-6, ring B 4,5,7-10, ring C 9-14, ring D 13-17.
# '~' matches any bond order, so aromatic A-rings (estrogens) still match;
# '[#6]' is carbon-only, so aza-steroids are deliberately excluded.
STEROID_CORE_SMARTS = (
    "[#6]~1~[#6]~[#6]~[#6]~2~[#6](~[#6]~1)"
    "~[#6]~[#6]~[#6]~3~[#6]~2"
    "~[#6]~[#6]~[#6]~4~[#6]~3"
    "~[#6]~[#6]~[#6]~4"
)

# Permits N anywhere in the core. Not used by default; swap in if aza-steroids
# should count as steroidal for this study.
AZASTEROID_CORE_SMARTS = STEROID_CORE_SMARTS.replace("[#6]", "[#6,#7]")


@lru_cache(maxsize=2)
def steroid_pattern(smarts: str = STEROID_CORE_SMARTS) -> Chem.Mol:
    patt = Chem.MolFromSmarts(smarts)
    if patt is None:
        raise ValueError(f"steroid SMARTS failed to parse: {smarts}")
    return patt


@dataclass(frozen=True)
class ScaffoldReport:
    n_rows: int
    n_parsed: int
    n_scaffolds: int
    n_steroidal: int

    @property
    def parse_failure_rate(self) -> float:
        return 1 - self.n_parsed / self.n_rows if self.n_rows else 0.0

    @property
    def steroidal_fraction(self) -> float:
        return self.n_steroidal / self.n_parsed if self.n_parsed else 0.0

    @property
    def scaffold_identifiable(self) -> bool:
        """False when the chemotype is too uniform for sigma^2_scaf to be fit."""
        return self.steroidal_fraction < 0.99 and self.n_scaffolds >= 5

    def __str__(self) -> str:
        return (
            f"rows={self.n_rows} parsed={self.n_parsed} "
            f"(fail {self.parse_failure_rate:.2%}) scaffolds={self.n_scaffolds} "
            f"steroidal={self.n_steroidal} ({self.steroidal_fraction:.1%}) "
            f"identifiable={self.scaffold_identifiable}"
        )


@lru_cache(maxsize=4096)
def scaffold_of(smiles: str | None) -> tuple[str | None, bool]:
    """(Bemis-Murcko scaffold SMILES, is_steroidal) for one structure."""
    if not smiles:
        return None, False
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None, False
    try:
        steroidal = mol.HasSubstructMatch(steroid_pattern())
        core = MurckoScaffold.GetScaffoldForMol(mol)
        if core.GetNumAtoms() == 0:          # acyclic: no framework
            return "", steroidal
        return Chem.MolToSmiles(core), steroidal
    except Exception:
        return None, False


def add_scaffolds(
    df: pd.DataFrame, smiles_col: str = "canonical_smiles"
) -> tuple[pd.DataFrame, ScaffoldReport]:
    """Add scaffold_smiles, scaffold_id and is_steroidal. Drops nothing."""
    if smiles_col not in df.columns:
        raise KeyError(f"add_scaffolds() needs {smiles_col!r}")

    out = df.copy()
    results = [scaffold_of(s) for s in out[smiles_col].astype("object")]
    out["scaffold_smiles"] = [r[0] for r in results]
    out["is_steroidal"] = [r[1] for r in results]

    # Ids ordered by frequency, so S0001 is the commonest framework.
    counts = out["scaffold_smiles"].value_counts(dropna=True)
    mapping = {s: f"S{i:04d}" for i, s in enumerate(counts.index, start=1)}
    out["scaffold_id"] = out["scaffold_smiles"].map(mapping).astype("string")

    report = ScaffoldReport(
        n_rows=len(out),
        n_parsed=int(out["scaffold_smiles"].notna().sum()),
        n_scaffolds=int(out["scaffold_id"].nunique(dropna=True)),
        n_steroidal=int(out["is_steroidal"].sum()),
    )
    return out, report