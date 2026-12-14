from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from member2_ml_model.src.ml.train import MODEL_PATH, train_from_csv


def main() -> None:
    path = train_from_csv()
    print(f"Saved model to {path or MODEL_PATH}")


if __name__ == "__main__":
    main()
