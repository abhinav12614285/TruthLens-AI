"""Style Reader: predict(text) -> fake_probability, key_words."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from member1_data_testing.src.data.clean import clean_text
from member2_ml_model.src.ml.pure_model import PureTfidfLogReg
from member2_ml_model.src.ml.train import MODEL_PATH, PURE_MODEL_PATH, train_from_csv

TOP_K = 8


def _sklearn_key_words(pipeline, text: str, top_k: int = TOP_K) -> list[str]:
    import numpy as np

    vectorizer = pipeline.named_steps["tfidf"]
    classifier = pipeline.named_steps["clf"]
    matrix = vectorizer.transform([text])
    feature_names = np.array(vectorizer.get_feature_names_out())
    coefficients = classifier.coef_[0]
    weighted = matrix.toarray()[0] * coefficients
    order = np.argsort(weighted)[::-1]
    words: list[str] = []
    for index in order:
        if weighted[index] <= 0:
            break
        token = str(feature_names[index])
        if token not in words:
            words.append(token)
        if len(words) >= top_k:
            break
    return words


@lru_cache(maxsize=1)
def load_model():
    if MODEL_PATH.exists():
        try:
            import joblib

            return ("sklearn", joblib.load(MODEL_PATH))
        except Exception:
            pass
    if PURE_MODEL_PATH.exists():
        return ("pure", PureTfidfLogReg.load(PURE_MODEL_PATH))
    path = train_from_csv()
    if path.suffix == ".json":
        return ("pure", PureTfidfLogReg.load(Path(path)))
    import joblib

    return ("sklearn", joblib.load(path))


def predict(text: str) -> dict:
    """Return fake_probability in [0, 1] and trigger words that raised the score."""
    cleaned = clean_text(text)
    if not cleaned:
        return {"fake_probability": 0.5, "key_words": []}
    kind, model = load_model()
    if kind == "sklearn":
        probability = float(model.predict_proba([cleaned])[0][1])
        words = _sklearn_key_words(model, cleaned)
    else:
        probability = float(model.fake_probability(cleaned))
        words = model.key_words(cleaned)
        probability = max(0.0, min(1.0, probability))
    return {
        "fake_probability": round(probability, 4),
        "key_words": words,
    }
