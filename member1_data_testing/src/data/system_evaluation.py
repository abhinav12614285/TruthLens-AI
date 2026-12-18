"""Evaluate factual verdicts from the application, tracking abstentions separately."""

from __future__ import annotations

from collections import Counter
from typing import Callable

from member1_data_testing.src.data.evaluate import evaluate_predictions


def evaluate_system(rows: list[dict], analyze: Callable[[str], dict]) -> tuple[dict, list[dict]]:
    """Evaluate binary ground truth against completed API analyses.

    Unverified, unavailable and failed requests are counted separately and never
    converted to false predictions.
    """
    if not rows:
        raise ValueError("The evaluation dataset is empty.")
    details = []
    truth, predictions = [], []
    counts = Counter()
    for index, row in enumerate(rows, 1):
        label = str(row["label"]).strip().lower()
        if label not in {"0", "1", "real", "fake", "true", "false"}:
            raise ValueError(f"Invalid ground truth on row {index}: {label}")
        actual = 1 if label in {"1", "fake", "false"} else 0
        record = {"claim_id": row.get("claim_id") or str(index), "text": str(row["text"]),
                  "label": actual, "prediction": "", "outcome": "", "error_type": "", "detail": ""}
        try:
            response = analyze(str(row["text"]))
        except (RuntimeError, TimeoutError) as exc:
            response = {"status": "error", "message": str(exc)}
        status = response.get("status")
        analysis = response.get("analysis") or {}
        verdict = analysis.get("verdict") if isinstance(analysis, dict) else None
        if status != "completed":
            outcome = "unavailable"
            record["detail"] = str(response.get("message") or status or "No completed analysis")
        elif verdict == "unverified":
            outcome = "abstained"
        elif verdict in {"supported", "contradicted"}:
            predicted = int(verdict == "contradicted")
            record["prediction"] = predicted
            truth.append(actual)
            predictions.append(predicted)
            outcome = "correct" if predicted == actual else "incorrect"
            if outcome == "incorrect":
                record["error_type"] = "false_positive" if predicted == 1 else "false_negative"
        else:
            outcome = "unavailable"
            record["detail"] = "Missing or unexpected verdict"
        record["outcome"] = outcome
        counts[outcome] += 1
        details.append(record)
    total = len(rows)
    decided = len(truth)
    report = {"total": total, "decided": decided, "coverage": round(decided / total, 4),
              "counts": {key: counts[key] for key in ("correct", "incorrect", "abstained", "unavailable")},
              "correct_fraction_all": round(counts["correct"] / total, 4),
              "metrics_on_decided": evaluate_predictions(truth, predictions) if decided else None}
    return report, details
