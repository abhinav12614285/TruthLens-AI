"""Train TF-IDF + Logistic Regression (Member 2 contract used by Member 4)."""

from __future__ import annotations

from pathlib import Path

from member1_data_testing.src.data.tables import read_csv
from member2_ml_model.src.ml.pure_model import PureTfidfLogReg
from member4_app_integration.src.paths import DATA_PROCESSED, MODELS, ensure_dirs

MODEL_PATH = MODELS / "tfidf_logreg.joblib"
PURE_MODEL_PATH = MODELS / "tfidf_logreg_pure.json"


def sklearn_available() -> bool:
    try:
        import sklearn  # noqa: F401
        import pandas  # noqa: F401
        import joblib  # noqa: F401

        return True
    except Exception:
        return False


def train_from_csv(train_csv: Path | None = None, out_path: Path | None = None) -> Path:
    ensure_dirs()
    train_csv = train_csv or (DATA_PROCESSED / "train.csv")
    if not train_csv.exists():
        from member1_data_testing.src.data.prepare import prepare_splits

        prepare_splits()
    rows = read_csv(train_csv)
    texts = [str(r["text"]) for r in rows]
    labels = [int(r["label"]) for r in rows]

    if sklearn_available():
        import joblib
        import pandas as pd
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import Pipeline

        target = out_path or MODEL_PATH
        pipeline = Pipeline(
            [
                (
                    "tfidf",
                    TfidfVectorizer(
                        lowercase=True,
                        ngram_range=(1, 2),
                        min_df=2,
                        max_df=0.9,
                        max_features=40000,
                        stop_words="english",
                    ),
                ),
                (
                    "clf",
                    LogisticRegression(
                        max_iter=400,
                        class_weight="balanced",
                        solver="liblinear",
                    ),
                ),
            ]
        )
        frame = pd.DataFrame({"text": texts, "label": labels})
        pipeline.fit(frame["text"], frame["label"])
        joblib.dump(pipeline, target)
        return target

    target = out_path or PURE_MODEL_PATH
    model = PureTfidfLogReg()
    model.fit(texts, labels)
    model.save(target)
    return target
