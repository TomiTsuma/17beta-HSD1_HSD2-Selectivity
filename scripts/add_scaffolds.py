"""Add Bemis-Murcko scaffolds and the steroidal flag to the pair table.

Usage, from anywhere:
    python3 scripts/add_scaffolds.py
    python3 scripts/add_scaffolds.py --dry-run
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd

from hsd import config as c
from hsd.scaffolds import add_scaffolds


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="report only, write nothing")
    args = ap.parse_args()

    if not c.PAIRS_TABLE.exists():
        print(f"ERROR: {c.PAIRS_TABLE} not found. Build the pair table first.")
        return 1

    pairs = pd.read_parquet(c.PAIRS_TABLE)
    print(f"loaded {len(pairs)} pairs from {c.PAIRS_TABLE.relative_to(ROOT)}")

    out, report = add_scaffolds(pairs)
    print(f"\n{report}\n")

    # --- acceptance checks -------------------------------------------------
    problems = []
    if len(out) != len(pairs):
        problems.append(f"row count changed: {len(pairs)} -> {len(out)}")
    if report.parse_failure_rate > 0.02:
        problems.append(f"parse failure rate {report.parse_failure_rate:.2%} exceeds 2%")
    if not report.scaffold_identifiable:
        problems.append(
            f"scaffold component NOT identifiable "
            f"(steroidal {report.steroidal_fraction:.1%}, {report.n_scaffolds} scaffolds)"
        )

    print("top 10 scaffolds by pair count:")
    print(out["scaffold_id"].value_counts().head(10).to_string())

    print("\nsteroidal split by pair kind:")
    print(pd.crosstab(out["pair_kind"], out["is_steroidal"]).to_string())

    for p in problems:
        print(f"\nWARN: {p}")

    if args.dry_run:
        print("\ndry run: nothing written")
        return 0

    out.to_parquet(c.PAIRS_TABLE, index=False)
    summary = c.REPORTS / "scaffold_report.txt"
    summary.parent.mkdir(parents=True, exist_ok=True)
    summary.write_text(str(report) + "\n", encoding="utf-8")
    print(f"\nwrote {c.PAIRS_TABLE.relative_to(ROOT)} (+3 columns)")
    print(f"wrote {summary.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())