from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "member1_data_testing" / "data" / "raw"
DATA_PROCESSED = ROOT / "member1_data_testing" / "data" / "processed"
DATA_FRESH = ROOT / "member1_data_testing" / "data" / "fresh_test"
MODELS = ROOT / "member2_ml_model" / "models"
OUTPUTS = ROOT / "member1_data_testing" / "outputs"


def ensure_dirs() -> None:
    for path in (DATA_RAW, DATA_PROCESSED, DATA_FRESH, MODELS, OUTPUTS):
        path.mkdir(parents=True, exist_ok=True)
