"""Model and system evaluation utilities for TruthLens AI (Member 1)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

LABEL_TO_INT = {
    "0": 0,
    "real": 0,
    "true": 0,
    "supported": 0,
    "1": 1,
    "fake": 1,
    "false": 1,
    "contradicted": 1,
}


def normalize_binary_labels(series: pd.Series) -> list[int]:
    """Map string or integer labels ('real'/0, 'fake'/1) to binary integers."""
    normalized: list[int] = []
    for raw in series:
        key = str(raw).strip().lower()
        if key not in LABEL_TO_INT:
            raise ValueError(f"Unsupported label value for binary evaluation: {raw!r}")
        normalized.append(LABEL_TO_INT[key])
    return normalized


def evaluate_predictions(
    y_true: pd.Series | list[Any],
    y_pred: pd.Series | list[Any],
) -> dict[str, Any]:
    """Compute accuracy, precision, recall, F1, and confusion matrix."""
    true_vals = normalize_binary_labels(pd.Series(y_true))
    pred_vals = normalize_binary_labels(pd.Series(y_pred))

    if len(true_vals) == 0:
        raise ValueError("Cannot evaluate an empty prediction set.")
    if len(true_vals) != len(pred_vals):
        raise ValueError("y_true and y_pred must have the same length.")

    tp = sum(1 for t, p in zip(true_vals, pred_vals) if t == 1 and p == 1)
    tn = sum(1 for t, p in zip(true_vals, pred_vals) if t == 0 and p == 0)
    fp = sum(1 for t, p in zip(true_vals, pred_vals) if t == 0 and p == 1)
    fn = sum(1 for t, p in zip(true_vals, pred_vals) if t == 1 and p == 0)

    total = len(true_vals)
    accuracy = (tp + tn) / total
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (
        (2 * precision * recall) / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )

    return {
        "total_samples": total,
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "confusion_matrix": {
            "labels": ["real (0)", "fake (1)"],
            "matrix": [[tn, fp], [fn, tp]],
            "tn": tn,
            "fp": fp,
            "fn": fn,
            "tp": tp,
        },
    }


def evaluate_csv(
    csv_path: str | Path,
    true_col: str = "label",
    pred_col: str = "predicted_label",
    output_json: str | Path | None = None,
) -> dict[str, Any]:
    """Load a CSV with ground-truth and predicted labels and compute evaluation metrics."""
    df = pd.read_csv(csv_path)
    for col in (true_col, pred_col):
        if col not in df.columns:
            raise ValueError(f"Missing required column {col!r} in {csv_path}.")

    report = evaluate_predictions(df[true_col], df[pred_col])
    if output_json is not None:
        out_path = Path(output_json)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
