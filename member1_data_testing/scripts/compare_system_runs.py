"""Compare outcome CSVs from two runs on the same ordered dataset."""

import argparse
from collections import Counter
import json
from pathlib import Path

import pandas as pd


def compare(before: pd.DataFrame, after: pd.DataFrame) -> dict:
    identity = ["claim_id", "text", "label"]
    required = set(identity + ["outcome"])
    if not required.issubset(before.columns) or not required.issubset(after.columns):
        raise ValueError("Both files must contain claim_id, text, label and outcome.")
    if not before[identity].equals(after[identity]):
        raise ValueError("The datasets differ or their rows are in a different order.")
    transitions = Counter(zip(before.outcome, after.outcome))
    return {"total": len(before), "before": dict(Counter(before.outcome)),
            "after": dict(Counter(after.outcome)),
            "transitions": [{"before": a, "after": b, "count": n}
                            for (a, b), n in sorted(transitions.items())]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        report = compare(pd.read_csv(args.before, dtype=str, keep_default_na=False),
                         pd.read_csv(args.after, dtype=str, keep_default_na=False))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
