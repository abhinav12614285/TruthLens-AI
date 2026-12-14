__all__ = ["predict"]


def predict(text: str) -> dict:
    from member2_ml_model.src.ml.predict import predict as _predict

    return _predict(text)
