"""Validate a reviewed fresh-claims CSV against the training splits."""

import argparse
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from member1_data_testing.src.data.fresh_claims import validate_fresh_claims


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--min-count", type=int, default=100)
    args = parser.parse_args()
    splits = ROOT / "member1_data_testing/data/processed/splits"
    files = tuple(splits / f"{name}.csv" for name in ("train", "validation", "test"))
    issues = validate_fresh_claims(pd.read_csv(args.csv, dtype=str, keep_default_na=False),
                                   args.min_count, files)
    if issues:
        print("\n".join(issues))
        raise SystemExit(1)
    print("Fresh claims passed structural and exact-overlap checks.")


if __name__ == "__main__":
    main()
