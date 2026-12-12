"""Run the verification battery over the block-1 artifacts.

Rebuilds raw/cleaned/collapsed from data/raw/ and reads the pair table from
data/processed/pairs.parquet, so the scaffold columns added later are kept.

Usage, from anywhere:
    python3 scripts/verify.py
    python3 scripts/verify.py --spot-seed 7
"""
from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

warnings.filterwarnings("ignore")

import pandas as pd

from hsd import config as c
from hsd import sources, clean, dedup, verify


def _md(frame):
    """to_markdown needs tabulate; fall back to plain text if it is missing."""
    try:
        return frame.to_markdown(index=False)
    except ImportError:
        return "```\n" + frame.to_string(index=False) + "\n```"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spot-seed", type=int, default=0, help="seed for the manual spot-check sample")
    ap.add_argument("--spot-n", type=int, default=5, help="how many pairs to draw for manual reading")
    args = ap.parse_args()

    if not c.PAIRS_TABLE.exists():
        print(f"ERROR: {c.PAIRS_TABLE} not found. Build the pair table first.")
        return 1

    print("rebuilding pipeline frames from data/raw/ ...")
    raw = sources.load_all()
    cleaned, filter_log = clean.apply_funnel(raw)
    collapsed, collisions = dedup.collapse(cleaned)
    pairs = pd.read_parquet(c.PAIRS_TABLE)
    print(f"  raw={len(raw)}  cleaned={len(cleaned)}  collapsed={len(collapsed)}  pairs={len(pairs)}\n")

    results = verify.run_checks(raw, cleaned, collapsed, pairs)
    for r in results:
        print(r)

    spot, spot_table = verify.spot_check_sample(pairs, cleaned, n=args.spot_n, seed=args.spot_seed)
    print(spot)

    n_fail = sum(1 for r in results if r.status == "fail")
    print(f"\n{len(results) - n_fail}/{len(results)} automated checks passed; "
          f"1 manual check awaiting a human.")

    # --- written report ----------------------------------------------------
    out = c.REPORTS / "verification.md"
    out.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    lines.append("# Verification report — KAN-193 block 1\n")
    lines.append(f"Generated from `data/raw/` and `{c.PAIRS_TABLE.name}`. "
                 f"ChEMBL release: {sources.CSVExportAdapter().release}.\n")
    lines.append("## Automated checks\n")
    lines.append("| Check | Status | Detail |")
    lines.append("| --- | --- | --- |")
    for r in results:
        lines.append(f"| {r.name} | {r.status.upper()} | {r.detail} |")

    lines.append("\n## Filter funnel\n")
    lines.append(_md(filter_log.to_frame()))

    lines.append("\n## Deduplication collisions\n")
    lines.append(_md(collisions.to_frame()))
    lines.append("\nCollision counts are a dedup audit, not a noise estimate: "
                 "too few groups collided for the spread to mean anything (see F008).\n")

    lines.append("\n## Manual spot-check — awaiting a human\n")
    lines.append(f"{spot.detail}\n")
    lines.append("For each pair below, read both assay descriptions and confirm they "
                 "describe the intended enzyme (HSD1 for `desc_hsd1`, HSD2 for `desc_hsd2`). "
                 "Record the verdict inline.\n")
    for _, row in spot_table.iterrows():
        lines.append(f"### {row['pair_id']} — {row['parent_molecule_chembl_id']}\n")
        lines.append(f"- Document: `{row['document_chembl_id']}`")
        lines.append(f"- delta = {row['delta']:.3f}  (p_hsd1 {row['p_hsd1']:.3f}, p_hsd2 {row['p_hsd2']:.3f})")
        lines.append(f"- HSD1 assay `{row['assay_hsd1']}`: {row['desc_hsd1']}")
        lines.append(f"- HSD2 assay `{row['assay_hsd2']}`: {row['desc_hsd2']}")
        lines.append("- **Verdict:** _(pass / fail — fill in)_\n")

    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nwrote {out.relative_to(ROOT)}")

    print("\n--- spot-check sample ---")
    with pd.option_context("display.max_colwidth", 70, "display.width", 200):
        print(spot_table[["pair_id", "document_chembl_id", "delta", "desc_hsd1"]].to_string(index=False))

    return 1 if n_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
