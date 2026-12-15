"""Dataset validation utilities for TruthLens AI."""

import pandas as pd

VALID_LABELS = {"fake", "real"}
REQUIRED_COLUMNS = {"text", "label"}


def validate_dataset(dataframe):
    """
    Validate a news dataset and return a validation report.

    Checks:
    - Required columns
    - Missing values
    - Empty article text
    - Invalid labels
    - Duplicate articles
    - Class distribution
    """

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame.")

    missing_columns = REQUIRED_COLUMNS - set(dataframe.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    total_records = len(dataframe)

    missing_values = dataframe[
        ["text", "label"]
    ].isna().sum().to_dict()

    empty_text_records = (
        dataframe["text"]
        .fillna("")
        .astype(str)
        .str.strip()
        .eq("")
        .sum()
    )

    labels = (
        dataframe["label"]
        .dropna()
        .astype(str)
        .str.strip()
        .str.lower()
    )

    invalid_labels = sorted(
        set(labels.unique()) - VALID_LABELS
    )

    duplicate_records = int(
        dataframe.duplicated(subset=["text"]).sum()
    )

    class_distribution = labels.value_counts().to_dict()

    report = {
        "total_records": total_records,
        "missing_values": missing_values,
        "empty_text_records": int(empty_text_records),
        "invalid_labels": invalid_labels,
        "duplicate_records": duplicate_records,
        "class_distribution": class_distribution,
       "is_valid": bool(
    sum(missing_values.values()) == 0
    and empty_text_records == 0
    and not invalid_labels
    and duplicate_records == 0
),
    }

    return report