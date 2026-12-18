"""Tests for the TruthLens AI evaluation module."""

from pathlib import Path

import pandas as pd
import pytest

from member1_data_testing.src.data.evaluate import evaluate_csv, evaluate_predictions


def test_evaluate_predictions_metrics_and_confusion_matrix():
    y_true = ["real", "fake", "fake", "real"]
    y_pred = ["real", "fake", "real", "fake"]

    report = evaluate_predictions(y_true, y_pred)

    assert report["total_samples"] == 4
    assert report["accuracy"] == 0.5
    assert report["precision"] == 0.5
    assert report["recall"] == 0.5
    assert report["f1_score"] == 0.5
    assert report["confusion_matrix"]["tn"] == 1
    assert report["confusion_matrix"]["fp"] == 1
    assert report["confusion_matrix"]["fn"] == 1
    assert report["confusion_matrix"]["tp"] == 1


def test_evaluate_csv_writes_json(tmp_path: Path):
    csv_file = tmp_path / "preds.csv"
    out_json = tmp_path / "metrics.json"
    pd.DataFrame(
        {"label": [0, 1, 1, 0], "predicted_label": [0, 1, 1, 0]}
    ).to_csv(csv_file, index=False)

    report = evaluate_csv(csv_file, output_json=out_json)

    assert report["accuracy"] == 1.0
    assert out_json.exists()


def test_evaluate_predictions_rejects_unknown_label():
    with pytest.raises(ValueError):
        evaluate_predictions(["real", "maybe"], ["real", "fake"])
