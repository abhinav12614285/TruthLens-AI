"""Run the complete TruthLens AI data preparation pipeline."""

import argparse
import json
from pathlib import Path

from member1_data_testing.src.data.clean import clean_dataset
from member1_data_testing.src.data.tables import read_csv, write_csv
from member1_data_testing.src.data.validate import validate_dataset
from member1_data_testing.src.data.statistics import generate_statistics
from member1_data_testing.src.data.prepare import prepare_dataset


def run_pipeline(input_path, output_dir):
    """Execute the complete data preparation pipeline."""

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("\nLoading combined dataset...")
    raw_data = read_csv(input_path)

    print("Cleaning dataset...")
    cleaned_data, cleaning_report = clean_dataset(raw_data)

    print("Validating cleaned dataset...")
    validation_report = validate_dataset(cleaned_data)

    if not validation_report["is_valid"]:
        raise ValueError("Dataset validation failed.")

    print("Generating dataset statistics...")
    statistics_report = generate_statistics(cleaned_data)

    cleaned_path = output_dir / "cleaned.csv"
    print("Saving cleaned dataset...")
    write_csv(cleaned_data, cleaned_path)

    print("Creating train, validation and test splits...")
    split_report = prepare_dataset(
        cleaned_path,
        output_dir / "splits",
    )

    final_report = {
        "cleaning": cleaning_report,
        "validation": validation_report,
        "statistics": statistics_report,
        "splitting": split_report,
    }

    report_path = output_dir / "pipeline_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(final_report, file, indent=4)

    print("\nPIPELINE COMPLETED SUCCESSFULLY!")
    print(f"Total cleaned articles: {len(cleaned_data)}")
    print(f"Training articles: {split_report['train_records']}")
    print(f"Validation articles: {split_report['validation_records']}")
    print(f"Testing articles: {split_report['test_records']}")
    print(f"Report saved to: {report_path}")

    return final_report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="TruthLens AI data preparation pipeline"
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to the combined CSV dataset",
    )

    parser.add_argument(
        "--output",
        default="member1_data_testing/data/processed",
        help="Output directory",
    )

    args = parser.parse_args()

    run_pipeline(args.input, args.output)