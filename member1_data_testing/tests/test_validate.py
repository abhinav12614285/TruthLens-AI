"""Tests for the dataset validation module."""

import pandas as pd
import pytest

from member1_data_testing.src.data.validate import validate_dataset


def test_valid_dataset():
    df = pd.DataFrame({
        "text": ["Article one", "Article two"],
        "label": ["fake", "real"],
    })

    report = validate_dataset(df)

    assert report["is_valid"] is True
    assert report["total_records"] == 2


def test_missing_columns():
    df = pd.DataFrame({
        "text": ["Article one"],
    })

    with pytest.raises(ValueError):
        validate_dataset(df)


def test_missing_values():
    df = pd.DataFrame({
        "text": ["Article one", None],
        "label": ["fake", "real"],
    })

    report = validate_dataset(df)

    assert report["missing_values"]["text"] == 1
    assert report["is_valid"] is False


def test_empty_text():
    df = pd.DataFrame({
        "text": ["Article one", "   "],
        "label": ["fake", "real"],
    })

    report = validate_dataset(df)

    assert report["empty_text_records"] == 1
    assert report["is_valid"] is False


def test_invalid_labels():
    df = pd.DataFrame({
        "text": ["Article one", "Article two"],
        "label": ["fake", "unknown"],
    })

    report = validate_dataset(df)

    assert "unknown" in report["invalid_labels"]
    assert report["is_valid"] is False


def test_duplicate_articles():
    df = pd.DataFrame({
        "text": ["Same article", "Same article"],
        "label": ["fake", "real"],
    })

    report = validate_dataset(df)

    assert report["duplicate_records"] == 1
    assert report["is_valid"] is False


def test_non_dataframe_input():
    with pytest.raises(TypeError):
        validate_dataset(["Article one"])