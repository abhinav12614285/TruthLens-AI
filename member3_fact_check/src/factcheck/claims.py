"""Pull 1–3 main claims from an article (headline + key sentences)."""

from __future__ import annotations

import re

SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
SIGNAL_RE = re.compile(
    r"\b(claim|claims|said|says|according|report|study|found|announced|alleges|alleged)\b",
    re.I,
)


def _sentences(text: str) -> list[str]:
    parts = SENTENCE_RE.split(text.strip())
    return [p.strip() for p in parts if len(p.strip()) > 20]


def extract_claims(text: str, limit: int = 3) -> list[str]:
    if not text:
        return []
    sentences = _sentences(text)
    if not sentences:
        return [text.strip()[:280]]
    ranked: list[tuple[int, str]] = []
    for index, sentence in enumerate(sentences[:12]):
        score = 0
        if index == 0:
            score += 5
        if SIGNAL_RE.search(sentence):
            score += 3
        if re.search(r"\d", sentence):
            score += 1
        if 40 <= len(sentence) <= 240:
            score += 1
        ranked.append((score, sentence))
    ranked.sort(key=lambda item: item[0], reverse=True)
    unique: list[str] = []
    for _, sentence in ranked:
        if sentence not in unique:
            unique.append(sentence)
        if len(unique) >= limit:
            break
    return unique
