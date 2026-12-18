"""Evaluate one or more labeled datasets against the running FastAPI app."""

import argparse
import json
from pathlib import Path
import sys

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from member1_data_testing.src.data.system_evaluation import evaluate_system


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datasets", nargs="+", type=Path, help="CSV files with text and label columns")
    parser.add_argument("--api", default="http://127.0.0.1:8000")
    parser.add_argument("--output", type=Path, required=True, help="New directory for this run")
    parser.add_argument("--timeout", type=float, default=60)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output directory already exists. Choose a new run directory.")
    frames = [pd.read_csv(path, dtype=str, keep_default_na=False) for path in args.datasets]
    for frame in frames:
        if not {"text", "label"}.issubset(frame.columns) or frame.empty:
            parser.error("Each dataset must contain text and label columns and at least one row.")
        if not frame.label.str.strip().str.lower().isin(["0", "1", "real", "fake", "true", "false"]).all():
            parser.error("Dataset contains unsupported labels.")
    args.output.mkdir(parents=True)
    with requests.Session() as session:
        def analyze(text):
            try:
                response = session.post(args.api.rstrip("/") + "/analyze",
                                        json={"input_type": "text", "content": text}, timeout=args.timeout)
                response.raise_for_status()
                return response.json()
            except (requests.RequestException, ValueError):
                return {"status": "error", "message": "API request failed"}

        for index, (path, frame) in enumerate(zip(args.datasets, frames), 1):
            report, details = evaluate_system(frame.to_dict("records"), analyze)
            name = f"{index:02d}_{path.stem}"
            (args.output / f"{name}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
            pd.DataFrame(details).to_csv(args.output / f"{name}_outcomes.csv", index=False)
            print(f"{path}: {json.dumps(report['counts'])}; coverage={report['coverage']}")
    print(f"Results saved to {args.output}")


if __name__ == "__main__":
    main()
