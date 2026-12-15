from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from member1_data_testing.src.data.tables import read_csv

dataset_path = (
    PROJECT_ROOT
    / "member1_data_testing"
    / "data"
    / "processed"
    / "combined.csv"
)

data = read_csv(dataset_path)

# Find articles that appear with more than one label.
label_counts = data.groupby("text")["label"].nunique()
conflicts = label_counts[label_counts > 1]

# Count repeated article texts.
duplicate_texts = data["text"].duplicated().sum()

print("DUPLICATE ANALYSIS")
print("=" * 35)
print(f"Repeated article records: {duplicate_texts}")
print(f"Articles with conflicting labels: {len(conflicts)}")