"""TF-IDF + logistic regression in pure Python (fallback if scikit-learn cannot load)."""

from __future__ import annotations

import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

TOKEN_RE = re.compile(r"[a-z][a-z']+")
STOP = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "with", "at",
    "by", "from", "as", "is", "are", "was", "were", "be", "been", "this", "that",
    "it", "its", "their", "they", "we", "you", "your", "our", "not", "but",
}


def tokenize(text: str) -> list[str]:
    words = [w for w in TOKEN_RE.findall(text.lower()) if w not in STOP and len(w) > 2]
    grams = list(words)
    grams.extend(f"{words[i]} {words[i + 1]}" for i in range(len(words) - 1))
    return grams


class PureTfidfLogReg:
    def __init__(self, min_df: int = 2, max_features: int = 8000, seed: int = 42):
        self.min_df = min_df
        self.max_features = max_features
        self.seed = seed
        self.vocab: dict[str, int] = {}
        self.idf: list[float] = []
        self.weights: list[float] = []
        self.bias: float = 0.0

    def _tfidf_vector(self, tokens: list[str]) -> dict[int, float]:
        counts = Counter(tokens)
        if not counts:
            return {}
        max_tf = max(counts.values())
        vector: dict[int, float] = {}
        for token, tf in counts.items():
            index = self.vocab.get(token)
            if index is None:
                continue
            value = (tf / max_tf) * self.idf[index]
            vector[index] = value
        norm = math.sqrt(sum(v * v for v in vector.values())) or 1.0
        return {i: v / norm for i, v in vector.items()}

    def fit(self, texts: list[str], labels: list[int], epochs: int = 18, lr: float = 0.35) -> None:
        doc_tokens = [tokenize(text) for text in texts]
        df: dict[str, int] = defaultdict(int)
        for tokens in doc_tokens:
            for token in set(tokens):
                df[token] += 1
        scored = sorted(
            ((count, token) for token, count in df.items() if count >= self.min_df),
            reverse=True,
        )[: self.max_features]
        self.vocab = {token: i for i, (_, token) in enumerate(scored)}
        n_docs = max(len(texts), 1)
        self.idf = [0.0] * len(self.vocab)
        for token, index in self.vocab.items():
            self.idf[index] = math.log((n_docs + 1) / (df[token] + 1)) + 1.0

        dim = len(self.vocab)
        self.weights = [0.0] * dim
        self.bias = 0.0
        vectors = [self._tfidf_vector(tokens) for tokens in doc_tokens]
        rng = random.Random(self.seed)
        order = list(range(len(vectors)))
        for epoch in range(epochs):
            rng.shuffle(order)
            rate = lr / (1 + 0.04 * epoch)
            for i in order:
                y = 1.0 if int(labels[i]) == 1 else 0.0
                z = self.bias + sum(self.weights[j] * v for j, v in vectors[i].items())
                pred = 1.0 / (1.0 + math.exp(-max(min(z, 20), -20)))
                error = pred - y
                self.bias -= rate * error
                for j, v in vectors[i].items():
                    self.weights[j] -= rate * (error * v + 1e-4 * self.weights[j])

    def fake_probability(self, text: str) -> float:
        vector = self._tfidf_vector(tokenize(text))
        z = self.bias + sum(self.weights[j] * v for j, v in vector.items())
        return 1.0 / (1.0 + math.exp(-max(min(z, 20), -20)))

    def key_words(self, text: str, top_k: int = 8) -> list[str]:
        tokens = tokenize(text)
        vector = self._tfidf_vector(tokens)
        inverse = {index: token for token, index in self.vocab.items()}
        ranked = sorted(
            ((vector[j] * self.weights[j], inverse[j]) for j in vector if self.weights[j] > 0),
            reverse=True,
        )
        words: list[str] = []
        for _, token in ranked:
            if token not in words:
                words.append(token)
            if len(words) >= top_k:
                break
        return words

    def save(self, path: Path) -> None:
        payload = {
            "min_df": self.min_df,
            "max_features": self.max_features,
            "vocab": self.vocab,
            "idf": self.idf,
            "weights": self.weights,
            "bias": self.bias,
            "backend": "pure",
        }
        path.write_text(json.dumps(payload), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "PureTfidfLogReg":
        payload = json.loads(path.read_text(encoding="utf-8"))
        model = cls(min_df=payload["min_df"], max_features=payload["max_features"])
        model.vocab = {k: int(v) for k, v in payload["vocab"].items()}
        model.idf = list(payload["idf"])
        model.weights = list(payload["weights"])
        model.bias = float(payload["bias"])
        return model
