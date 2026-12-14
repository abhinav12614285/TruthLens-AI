from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from member1_data_testing.src.data.prepare import prepare_splits, split_summary
from member1_data_testing.src.data.tables import write_csv
from member4_app_integration.src.paths import DATA_PROCESSED, OUTPUTS, ensure_dirs


def main() -> None:
    ensure_dirs()
    splits = prepare_splits()
    summary = split_summary(splits)
    out = OUTPUTS / "split_summary.csv"
    write_csv(out, summary, ["split", "rows", "fake", "real", "sources"])
    for row in summary:
        print(row)
    print(f"Wrote {DATA_PROCESSED / 'train.csv'}")
    print(f"Wrote {DATA_PROCESSED / 'val.csv'}")
    print(f"Wrote {DATA_PROCESSED / 'test.csv'}")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
