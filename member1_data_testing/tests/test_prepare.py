"""Tests for the dataset preparation pipeline."""

import pandas as pd
import pytest

from member1_data_testing.src.data.prepare import prepare_dataset


def test_prepare_dataset_creates_three_splits(tmp_path):
    rows = []

    for i in range(100):
        rows.append({
            "text": f"Unique news article number {i}",
            "label": "fake" if i % 2 == 0 else "real",
        })

    input_file = tmp_path / "raw.csv"
    output_dir = tmp_path / "processed"

    pd.DataFrame(rows).to_csv(input_file, index=False)

    report = prepare_dataset(input_file, output_dir)

    assert (output_dir / "train.csv").exists()
    assert (output_dir / "validation.csv").exists()
    assert (output_dir / "test.csv").exists()

    assert report["total_records"] == 100
    assert (
        report["train_records"]
        + report["validation_records"]
        + report["test_records"]
        == 100
    )


def test_prepare_dataset_rejects_invalid_ratios(tmp_path):
    input_file = tmp_path / "raw.csv"
    pd.DataFrame({
        "text": ["Article one", "Article two"],
        "label": ["fake", "real"],
    }).to_csv(input_file, index=False)

    with pytest.raises(ValueError):
        prepare_dataset(
            input_file,
            tmp_path / "output",
            train_ratio=0.8,
            validation_ratio=0.1,
            test_ratio=0.2,
        )