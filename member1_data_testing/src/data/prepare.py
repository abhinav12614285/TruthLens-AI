"""Dataset preparation pipeline for TruthLens AI."""

from pathlib import Path
import random
import pandas as pd

from member1_data_testing.src.data.clean import clean_dataset
from member1_data_testing.src.data.tables import read_csv, write_csv


def _allocate_counts(total, ratios):
    """Allocate records across three splits, keeping each non-empty."""
    if total < 3:
        raise ValueError(
            "Each label must have at least 3 records for stratified splitting."
        )

    remaining = total - 3
    counts = [1, 1, 1]

    quotas = [remaining * ratio for ratio in ratios]
    additions = [int(quota) for quota in quotas]

    for i, count in enumerate(additions):
        counts[i] += count

    leftover = remaining - sum(additions)

    order = sorted(
        range(3),
        key=lambda i: quotas[i] - additions[i],
        reverse=True,
    )

    for i in order[:leftover]:
        counts[i] += 1

    return counts


def prepare_dataset(
    input_path,
    output_dir,
    train_ratio=0.70,
    validation_ratio=0.15,
    test_ratio=0.15,
    random_state=42,
):
    """Clean, stratify, split and save a news dataset."""

    ratios = (train_ratio, validation_ratio, test_ratio)

    if any(ratio <= 0 for ratio in ratios):
        raise ValueError("All split ratios must be greater than zero.")

    if abs(sum(ratios) - 1.0) > 1e-9:
        raise ValueError("Split ratios must add up to 1.0.")

    raw_data = read_csv(input_path)
    cleaned_data, cleaning_report = clean_dataset(raw_data)

    if cleaned_data.empty:
        raise ValueError("No valid records remain after cleaning.")

    if cleaned_data["label"].nunique() != 2:
        raise ValueError("Dataset must contain both fake and real labels.")

    rng = random.Random(random_state)

    train_parts = []
    validation_parts = []
    test_parts = []

    # Split each label separately to preserve class proportions.
    for label in sorted(cleaned_data["label"].unique()):
        group = cleaned_data[
            cleaned_data["label"] == label
        ]

        indices = list(group.index)
        rng.shuffle(indices)

        train_count, validation_count, test_count = (
            _allocate_counts(len(indices), ratios)
        )

        train_parts.append(group.loc[indices[:train_count]])
        validation_parts.append(
            group.loc[
                indices[
                    train_count:train_count + validation_count
                ]
            ]
        )
        test_parts.append(
            group.loc[
                indices[train_count + validation_count:]
            ]
        )

    train_data = pd.concat(train_parts)
    validation_data = pd.concat(validation_parts)
    test_data = pd.concat(test_parts)

    # Shuffle records within each final split.
    def shuffle_dataframe(data):
        indices = list(data.index)
        rng.shuffle(indices)
        return data.loc[indices].reset_index(drop=True)

    train_data = shuffle_dataframe(train_data)
    validation_data = shuffle_dataframe(validation_data)
    test_data = shuffle_dataframe(test_data)

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    write_csv(train_data, output_path / "train.csv")
    write_csv(validation_data, output_path / "validation.csv")
    write_csv(test_data, output_path / "test.csv")

    report = {
        "cleaning": cleaning_report,
        "train_records": len(train_data),
        "validation_records": len(validation_data),
        "test_records": len(test_data),
        "total_records": len(cleaned_data),
        "class_distribution": {
            split_name: split["label"].value_counts().to_dict()
            for split_name, split in [
                ("train", train_data),
                ("validation", validation_data),
                ("test", test_data),
            ]
        },
    }

    return report