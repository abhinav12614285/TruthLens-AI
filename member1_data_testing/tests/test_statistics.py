"""Tests for dataset statistics."""

import pandas as pd
import pytest

from member1_data_testing.src.data.statistics import generate_statistics


def test_generate_basic_statistics():
    df = pd.DataFrame({
        "text": ["Hello world", "Fake news article", "Real news"],
        "label": ["fake", "fake", "real"],
    })

    report = generate_statistics(df)

    assert report["total_articles"] == 3
    assert report["fake_articles"] == 2
    assert report["real_articles"] == 1


def test_class_distribution_percentages():
    df = pd.DataFrame({
        "text": ["Article 1", "Article 2", "Article 3", "Article 4"],
        "label": ["fake", "fake", "real", "real"],
    })

    report = generate_statistics(df)

    assert report["class_distribution"]["fake"]["percentage"] == 50.0
    assert report["class_distribution"]["real"]["percentage"] == 50.0


def test_article_length_statistics():
    df = pd.DataFrame({
        "text": ["ABC", "ABCDE"],
    })

    report = generate_statistics(df)

    assert report["average_article_length"] == 4.0
    assert report["minimum_article_length"] == 3
    assert report["maximum_article_length"] == 5


def test_empty_dataset():
    df = pd.DataFrame({
        "text": pd.Series(dtype="str"),
        "label": pd.Series(dtype="str"),
    })

    report = generate_statistics(df)

    assert report["total_articles"] == 0
    assert report["average_article_length"] == 0


def test_missing_text_column():
    df = pd.DataFrame({
        "label": ["fake", "real"],
    })

    with pytest.raises(ValueError):
        generate_statistics(df)


def test_non_dataframe_input():
    with pytest.raises(TypeError):
        generate_statistics(["Article one"])