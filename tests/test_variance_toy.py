"""The 05:30 gate: variance.decompose must reproduce the hand-worked toy.

Fixture: two documents x three scaffolds, one pair per cell. Worked by hand in
the plan -- SS_total 1.94, SS_doc 1.50, SS_scaffold 0.43, SS_residual 0.01,
giving variance components 0.498333 / 0.105 / 0.005 and ICC_doc 0.8192.

Written before hsd/variance.py exists. Until it does these fail at import,
which is the intended starting state.
"""
from __future__ import annotations

import pandas as pd
import pytest

from hsd import config as c
from hsd.variance import decompose


@pytest.fixture
def toy() -> pd.DataFrame:
    return pd.read_csv(c.FIXTURES / "toy_pairs.csv")


def test_fixture_is_the_balanced_design_the_plan_describes(toy):
    assert len(toy) == 6
    assert toy["document_chembl_id"].nunique() == 2
    assert toy["scaffold_id"].nunique() == 3
    assert not toy.duplicated(["document_chembl_id", "scaffold_id"]).any()
    assert toy["delta"].mean() == pytest.approx(2.6)


def test_moments_reproduces_the_hand_arithmetic(toy):
    r = decompose(toy, method="moments")
    for name, expected in c.TOY_EXPECTED_COMPONENTS.items():
        assert r.components[name] == pytest.approx(expected, abs=c.TOY_TOLERANCE), name
    assert r.icc_doc == pytest.approx(c.TOY_EXPECTED_ICC, abs=c.TOY_TOLERANCE)


def test_counts_are_reported(toy):
    r = decompose(toy, method="moments")
    assert (r.n_pairs, r.n_documents, r.n_scaffolds) == (6, 2, 3)


def test_reml_agrees_with_moments_on_a_balanced_design(toy):
    m = decompose(toy, method="moments")
    r = decompose(toy, method="reml")
    assert r.icc_doc == pytest.approx(m.icc_doc, abs=0.01)


def test_result_is_invariant_to_row_order(toy):
    a = decompose(toy, method="moments")
    shuffled = toy.sample(frac=1, random_state=0).reset_index(drop=True)
    assert decompose(shuffled, method="moments").icc_doc == pytest.approx(a.icc_doc, abs=1e-12)


@pytest.mark.parametrize("shift", [0.0, 10.0, -3.5])
def test_icc_unchanged_by_a_location_shift(toy, shift):
    moved = toy.assign(delta=toy["delta"] + shift)
    assert decompose(moved, method="moments").icc_doc == pytest.approx(
        c.TOY_EXPECTED_ICC, abs=c.TOY_TOLERANCE
    )


@pytest.mark.parametrize("k", [2.0, 0.5])
def test_components_scale_quadratically_but_icc_does_not(toy, k):
    base = decompose(toy, method="moments")
    scaled = decompose(toy.assign(delta=toy["delta"] * k), method="moments")
    for name in c.TOY_EXPECTED_COMPONENTS:
        assert scaled.components[name] == pytest.approx(base.components[name] * k**2, rel=1e-6)
    assert scaled.icc_doc == pytest.approx(base.icc_doc, abs=1e-9)


def test_missing_column_is_rejected(toy):
    with pytest.raises(KeyError):
        decompose(toy.drop(columns=["scaffold_id"]), method="moments")