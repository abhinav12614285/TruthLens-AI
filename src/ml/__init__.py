__all__ = ["predict"]


def predict(text: str) -> dict:
    from src.ml.predict import predict as _predict

    return _predict(text)
