from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
DATA_FRESH = ROOT / "data" / "fresh_test"
MODELS = ROOT / "models"
OUTPUTS = ROOT / "outputs"


def ensure_dirs() -> None:
    for path in (DATA_RAW, DATA_PROCESSED, DATA_FRESH, MODELS, OUTPUTS):
        path.mkdir(parents=True, exist_ok=True)
