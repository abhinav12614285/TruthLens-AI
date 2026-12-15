"""Tests for the TruthLens AI data-cleaning module."""

import pandas as pd
import pytest

from member1_data_testing.src.data.clean import (
    clean_text,
    clean_dataset,
)


def test_clean_text_removes_extra_spaces():
    result = clean_text("  Fake   news   article  ")
    assert result == "Fake news article"


def test_clean_text_handles_empty_values():
    assert clean_text(None) == ""


def test_clean_dataset_removes_empty_records():
    df = pd.DataFrame({
        "text": ["Real article", "", "Fake article"],
        "label": ["real", "fake", "fake"],
    })

    cleaned, report = clean_dataset(df)

    assert len(cleaned) == 2
    assert report["removed_records"] == 1


def test_clean_dataset_standardizes_labels():
    df = pd.DataFrame({
        "text": ["Article one", "Article two"],
        "label": [" REAL ", "FAKE"],
    })

    cleaned, _ = clean_dataset(df)

    assert cleaned["label"].tolist() == ["real", "fake"]


def test_clean_dataset_removes_duplicates():
    df = pd.DataFrame({
        "text": ["Same article", "Same article"],
        "label": ["real", "real"],
    })

    cleaned, report = clean_dataset(df)

    assert len(cleaned) == 1
    assert report["removed_records"] == 1


def test_clean_dataset_rejects_missing_columns():
    df = pd.DataFrame({
        "headline": ["Example article"],
        "label": ["real"],
    })

    with pytest.raises(ValueError):
        clean_dataset(df)