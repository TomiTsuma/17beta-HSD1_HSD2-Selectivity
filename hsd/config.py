"""Frozen configuration for KAN-193: 17beta-HSD1/HSD2 selectivity variance screen.

Every constant the analysis depends on lives here exactly once. The decision
thresholds were fixed on 2026-12-12, before any variance estimate existed, and
must not be edited once a model has been fitted to real data.
"""
from __future__ import annotations

from pathlib import Path
from typing import Final

# --- provenance -----------------------------------------------------------
CHEMBL_RELEASE: Final[str] = "v34"
CHEMBL_RELEASE_NOTE: Final[str] = (
    "Served by the ChEMBL MCP tool. Live release at time of writing is "
    "ChEMBL_37 (2026-05-01). Any published figure must be regenerated on 37."
)
PREREGISTERED_ON: Final[str] = "2026-12-12"

TARGETS: Final[dict[str, str]] = {"HSD1": "CHEMBL3181", "HSD2": "CHEMBL2789"}
UNIPROT: Final[dict[str, str]] = {"HSD1": "P14061", "HSD2": "P37059"}
HUMAN_TAX_ID: Final[int] = 9606

# --- record admission (funnel steps 1-7) ----------------------------------
ASSAY_TYPE: Final[str] = "B"
ENDPOINTS: Final[tuple[str, ...]] = ("IC50", "Ki")
STANDARD_UNITS: Final[str] = "nM"
EQUALITY_RELATION: Final[str] = "="
CENSORED_RELATIONS: Final[tuple[str, ...]] = (">", "<", ">=", "<=")
PACTIVITY_RANGE: Final[tuple[float, float]] = (3.0, 12.0)

# --- retrieval ------------------------------------------------------------
# The MCP tool caps a response at 1000 rows and offers no offset, so the query
# space is partitioned by potency band. None = open upper edge.
SLICE_ROW_CAP: Final[int] = 1000
VALUE_BANDS_NM: Final[tuple[tuple[float, float | None], ...]] = (
    (0.0, 1.0),
    (1.0, 10.0),
    (10.0, 100.0),
    (100.0, 1_000.0),
    (1_000.0, 10_000.0),
    (10_000.0, None),
)

# --- deduplication keys ---------------------------------------------------
PARENT_KEY: Final[str] = "parent_molecule_chembl_id"
ASSAY_DEDUP_KEYS: Final[tuple[str, ...]] = (PARENT_KEY, "target_chembl_id", "assay_chembl_id")
DOCUMENT_DEDUP_KEYS: Final[tuple[str, ...]] = (PARENT_KEY, "target_chembl_id", "document_chembl_id")

# --- decision rule --- DO NOT EDIT AFTER THE FIRST REAL FIT ---------------
ICC_GO_MAX: Final[float] = 0.30
ICC_NOGO_MIN: Final[float] = 0.50
DELTA_MEDIAN_MIN: Final[float] = 1.0
MIN_WITHIN_PAIRS_GO: Final[int] = 150
MIN_WITHIN_DOCUMENTS_GO: Final[int] = 25
MIN_WITHIN_PAIRS_ABSOLUTE: Final[int] = 100
CENSORED_FRACTION_PROVISIONAL: Final[float] = 0.25
LOO_MAX_ICC_SHIFT: Final[float] = 0.10

# --- toy gate (tests/fixtures/toy_pairs.csv, worked by hand) --------------
TOY_EXPECTED_ICC: Final[float] = 0.8192
TOY_EXPECTED_COMPONENTS: Final[dict[str, float]] = {
    "doc": 0.498333,
    "scaffold": 0.105,
    "residual": 0.005,
}
TOY_TOLERANCE: Final[float] = 1e-3

# --- paths ----------------------------------------------------------------
ROOT: Final[Path] = Path(__file__).resolve().parents[1]
DATA_RAW: Final[Path] = ROOT / "data" / "raw"
DATA_INTERIM: Final[Path] = ROOT / "data" / "interim"
DATA_PROCESSED: Final[Path] = ROOT / "data" / "processed"
REPORTS: Final[Path] = ROOT / "reports"
FIXTURES: Final[Path] = ROOT / "tests" / "fixtures"

FILTER_LOG: Final[Path] = REPORTS / "filter_log.csv"
PAIRS_TABLE: Final[Path] = DATA_PROCESSED / "pairs.parquet"