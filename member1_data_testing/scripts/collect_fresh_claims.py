"""Fetch candidates to a new CSV for human review."""

import argparse
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from member1_data_testing.src.data.fresh_claims import collect_candidates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publisher", required=True, help="Publisher domain, such as politifact.com")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--max-age-days", type=int, default=365)
    args = parser.parse_args()
    key = os.environ.get("GOOGLE_FACT_CHECK_API_KEY", "")
    if not key:
        parser.error("Set GOOGLE_FACT_CHECK_API_KEY before collecting claims.")
    if args.output.exists():
        parser.error("Output already exists. Choose a new candidate file.")
    try:
        data = collect_candidates(key, args.publisher, args.limit, args.max_age_days)
    except (ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(args.output, index=False, encoding="utf-8")
    print(f"Saved {len(data)} candidates to {args.output}. Review ratings and sources before use.")


if __name__ == "__main__":
    main()
