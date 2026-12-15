"""Dataset statistics utilities for TruthLens AI."""

import pandas as pd


def generate_statistics(dataframe):
    """
    Generate descriptive statistics for a news dataset.

    Required column:
        text

    Optional column:
        label
    """

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame.")

    if "text" not in dataframe.columns:
        raise ValueError("Dataset must contain a 'text' column.")

    text_lengths = (
        dataframe["text"]
        .fillna("")
        .astype(str)
        .str.len()
    )

    total_records = len(dataframe)

    report = {
        "total_articles": total_records,
        "average_article_length": (
            round(float(text_lengths.mean()), 2)
            if total_records else 0
        ),
        "minimum_article_length": (
            int(text_lengths.min()) if total_records else 0
        ),
        "maximum_article_length": (
            int(text_lengths.max()) if total_records else 0
        ),
    }

    if "label" in dataframe.columns:
        labels = (
            dataframe["label"]
            .dropna()
            .astype(str)
            .str.strip()
            .str.lower()
        )

        counts = labels.value_counts().to_dict()
        total_labels = sum(counts.values())

        report["class_distribution"] = {
            label: {
                "count": int(count),
                "percentage": round(
                    count / total_labels * 100, 2
                ) if total_labels else 0,
            }
            for label, count in counts.items()
        }

        report["fake_articles"] = int(counts.get("fake", 0))
        report["real_articles"] = int(counts.get("real", 0))

    return report