"""Tests for CSV utilities."""

import pandas as pd
import pytest

from member1_data_testing.src.data.tables import (
    read_csv,
    write_csv,
)


def test_write_and_read_csv(tmp_path):
    df = pd.DataFrame({
        "text": ["Article one", "Article two"],
        "label": ["real", "fake"],
    })

    file_path = tmp_path / "data" / "sample.csv"

    write_csv(df, file_path)
    result = read_csv(file_path)

    pd.testing.assert_frame_equal(df, result)


def test_read_csv_missing_file():
    with pytest.raises(FileNotFoundError):
        read_csv("missing.csv")


def test_read_csv_rejects_wrong_extension(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("sample")

    with pytest.raises(ValueError):
        read_csv(file_path)


def test_write_csv_rejects_non_dataframe(tmp_path):
    with pytest.raises(TypeError):
        write_csv(["not", "a", "dataframe"], tmp_path / "data.csv")