"""Reproducible metrics: accuracy, precision, recall, F1, confusion matrix, error log."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from member1_data_testing.src.data.tables import read_csv, write_csv
from member2_ml_model.src.ml.predict import predict
from member2_ml_model.src.ml.train import train_from_csv
from member4_app_integration.src.paths import DATA_FRESH, DATA_PROCESSED, MODELS, OUTPUTS, ensure_dirs
from member4_app_integration.src.verdict import combine_verdict


def metrics_dict(y_true: list[int], y_pred: list[int]) -> dict:
    tp = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1)
    tn = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 0)
    fp = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0)
    accuracy = (tp + tn) / max(len(y_true), 1)
    precision = tp / max(tp + fp, 1)
    recall = tp / max(tp + fn, 1)
    f1 = 2 * precision * recall / max(precision + recall, 1e-9)
    return {
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
    }


def evaluate_split(csv_path: Path, tag: str) -> dict:
    rows = read_csv(csv_path)
    y_true = [int(r["label"]) for r in rows]
    scores = []
    y_pred = []
    errors = []
    for row in rows:
        result = predict(str(row["text"]))
        score = float(result["fake_probability"])
        pred = 1 if score >= 0.5 else 0
        scores.append(score)
        y_pred.append(pred)
        if pred != int(row["label"]):
            errors.append(
                {
                    "text": str(row["text"])[:400],
                    "label": row["label"],
                    "prediction": pred,
                    "fake_probability": score,
                    "source": row.get("source", ""),
                }
            )
    report = metrics_dict(y_true, y_pred)
    report["n"] = len(rows)
    report["split"] = tag
    write_csv(
        OUTPUTS / f"errors_{tag}.csv",
        errors,
        ["text", "label", "prediction", "fake_probability", "source"],
    )
    matrix = (
        f"confusion matrix {tag} (rows=actual real/fake, cols=pred real/fake)\n"
        f"[[{report['tn']}, {report['fp']}]\n"
        f" [{report['fn']}, {report['tp']}]]\n"
    )
    (OUTPUTS / f"classification_report_{tag}.txt").write_text(matrix + json.dumps(report, indent=2), encoding="utf-8")
    return report


def evaluate_fresh_verdicts(csv_path: Path) -> dict:
    from member3_fact_check.src.factcheck.check import check

    rows = read_csv(csv_path)
    logs = []
    y_true = []
    y_pred = []
    for row in rows:
        style = predict(str(row["text"]))
        evidence = check(str(row["text"]))
        verdict = combine_verdict(style, evidence)
        expected = int(row["label"])
        predicted_fake = None
        if verdict["label"] == "Likely false":
            predicted_fake = 1
        elif verdict["label"] == "Likely true":
            predicted_fake = 0
        logs.append(
            {
                "text": row["text"],
                "label": expected,
                "verdict": verdict["label"],
                "score": verdict["score"],
                "evidence_status": verdict["evidence_status"],
                "pipeline_binary": "" if predicted_fake is None else predicted_fake,
            }
        )
        if predicted_fake is not None:
            y_true.append(expected)
            y_pred.append(predicted_fake)
    write_csv(
        OUTPUTS / "fresh_pipeline_log.csv",
        logs,
        ["text", "label", "verdict", "score", "evidence_status", "pipeline_binary"],
    )
    summary = {"fresh_n": len(rows), "fresh_decided": len(y_pred)}
    if y_pred:
        summary.update(metrics_dict(y_true, y_pred))
    return summary


def main() -> None:
    ensure_dirs()
    if not (MODELS / "tfidf_logreg.joblib").exists() and not (MODELS / "tfidf_logreg_pure.json").exists():
        train_from_csv()
    test_csv = DATA_PROCESSED / "test.csv"
    val_csv = DATA_PROCESSED / "val.csv"
    if not test_csv.exists():
        from member1_data_testing.src.data.prepare import prepare_splits

        prepare_splits()

    reports = [evaluate_split(test_csv, "test")]
    if val_csv.exists():
        reports.append(evaluate_split(val_csv, "val"))

    extra = {}
    fresh = DATA_FRESH / "recent_claims.csv"
    if fresh.exists():
        extra = evaluate_fresh_verdicts(fresh)

    payload = {"style_model": reports, "fresh_pipeline": extra}
    (OUTPUTS / "metrics.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    print(f"Wrote metrics and error logs to {OUTPUTS}")


if __name__ == "__main__":
    main()
