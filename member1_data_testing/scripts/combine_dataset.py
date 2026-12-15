"""Combine fake and real news CSV files for TruthLens AI."""

from pathlib import Path
import sys
import pandas as pd

# Add the main project directory to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from member1_data_testing.src.data.tables import write_csv
def combine_datasets(raw_dir, output_path):
    raw_dir = Path(raw_dir)

    fake_path = raw_dir / "Fake.csv"
    real_path = raw_dir / "True.csv"

    if not fake_path.exists() or not real_path.exists():
        raise FileNotFoundError(
            "Both Fake.csv and True.csv must exist in the raw folder."
        )

    print("Loading fake news dataset...")
    fake_data = pd.read_csv(fake_path)

    print("Loading real news dataset...")
    real_data = pd.read_csv(real_path)

    for name, dataframe in [
        ("Fake.csv", fake_data),
        ("True.csv", real_data),
    ]:
        if "text" not in dataframe.columns:
            raise ValueError(f"{name} must contain a 'text' column.")

    fake_data["label"] = "fake"
    real_data["label"] = "real"

    combined = pd.concat(
        [fake_data, real_data],
        ignore_index=True,
    )

    # Combine title and article text when title is available.
    if "title" in combined.columns:
        combined["text"] = (
            combined["title"].fillna("").astype(str)
            + ". "
            + combined["text"].fillna("").astype(str)
        )

    # Preserve subject as optional source information.
    if "subject" in combined.columns:
        combined["source"] = combined["subject"]
    else:
        combined["source"] = "unknown"

    combined = combined[["text", "label", "source"]]

    output_path = Path(output_path)
    write_csv(combined, output_path)

    print("\nDatasets combined successfully!")
    print(f"Total articles: {len(combined)}")
    print(f"Fake articles: {(combined['label'] == 'fake').sum()}")
    print(f"Real articles: {(combined['label'] == 'real').sum()}")
    print(f"Saved to: {output_path}")

    return combined


if __name__ == "__main__":
    member_root = Path(__file__).resolve().parents[1]

    raw_dir = member_root / "data" / "raw"
    output_path = member_root / "data" / "processed" / "combined.csv"

    combine_datasets(raw_dir, output_path)