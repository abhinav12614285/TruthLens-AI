"""CLI script to evaluate model or full-system predictions (Member 1, Week 5)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from member1_data_testing.src.data.evaluate import evaluate_csv


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compute accuracy, precision, recall, F1, and confusion matrix."
    )
    parser.add_argument("predictions_csv", help="Path to CSV containing true and predicted labels.")
    parser.add_argument("--true-col", default="label", help="Column name for ground-truth labels.")
    parser.add_argument("--pred-col", default="predicted_label", help="Column name for predicted labels.")
    parser.add_argument("--output-json", default=None, help="Optional path to save JSON metrics.")
    args = parser.parse_args()

    report = evaluate_csv(
        args.predictions_csv,
        true_col=args.true_col,
        pred_col=args.pred_col,
        output_json=args.output_json,
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
