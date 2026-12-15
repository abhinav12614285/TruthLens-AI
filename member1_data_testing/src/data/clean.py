"""Data cleaning utilities for TruthLens AI."""

import re
import pandas as pd

VALID_LABELS = {"fake", "real"}


def clean_text(text):
    """Normalize whitespace and remove unwanted characters."""
    if pd.isna(text):
        return ""

    text = str(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def clean_dataset(df):
    """Clean a news dataset."""

    required_columns = {"text", "label"}
    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    data = df.copy()
    original_count = len(data)

    data["text"] = data["text"].apply(clean_text)

    data["label"] = (
        data["label"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    # Remove empty text and invalid labels.
    data = data[data["text"] != ""]
    data = data[data["label"].isin(VALID_LABELS)]

    # Remove articles with conflicting labels.
    conflicting_texts = data.groupby("text")["label"].nunique()
    conflicting_texts = conflicting_texts[
        conflicting_texts > 1
    ].index

    data = data[~data["text"].isin(conflicting_texts)]

    # Remove remaining duplicate articles.
    data = data.drop_duplicates(subset=["text"], keep="first")

    data = data.reset_index(drop=True)

    report = {
        "original_records": original_count,
        "cleaned_records": len(data),
        "removed_records": original_count - len(data),
        "conflicting_articles_removed": len(conflicting_texts),
    }

    return data, report