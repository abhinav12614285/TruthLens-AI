from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from member1_data_testing.src.data.tables import read_csv
from member1_data_testing.src.data.validate import validate_dataset

if __name__ == "__main__":
    dataset_path = (
        PROJECT_ROOT
        / "member1_data_testing"
        / "data"
        / "processed"
        / "cleaned.csv"
    )

    data = read_csv(dataset_path)
    report = validate_dataset(data)

    print("\nDATASET VALIDATION REPORT")
    print("=" * 35)

    for key, value in report.items():
        print(f"{key}: {value}")