from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from member1_data_testing.src.data.tables import read_csv, write_csv
from member1_data_testing.src.data.clean import clean_dataset

if __name__ == "__main__":
    data_dir = PROJECT_ROOT / "member1_data_testing" / "data"

    input_path = data_dir / "processed" / "combined.csv"
    output_path = data_dir / "processed" / "cleaned.csv"

    print("Loading original dataset...")

    data = read_csv(input_path)

    print("Cleaning dataset...")

    cleaned_data, report = clean_dataset(data)

    write_csv(cleaned_data, output_path)

    print("\nCLEANING REPORT")
    print("=" * 35)

    for key, value in report.items():
        print(f"{key}: {value}")

    print(f"\nCleaned dataset saved to: {output_path}")