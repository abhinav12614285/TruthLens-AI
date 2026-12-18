"""Combined verdict engine implementing TruthLens AI blueprint rules."""

from __future__ import annotations

from typing import Any


def _safe_probability(raw: Any) -> float | None:
    if raw is None:
        return None
    try:
        val = float(raw)
    except (TypeError, ValueError):
        return None
    if val > 1.0 and val <= 100.0:
        val /= 100.0
    if 0.0 <= val <= 1.0:
        return round(val, 4)
    return None


def combine_verdict(
    style_result: dict[str, Any] | None,
    fact_check_result: dict[str, Any] | None,
) -> dict[str, Any]:
    """Combine Member 2 style output and Member 3 fact-check output.

    Implements the blueprint's Starting Verdict Rules:
    - contradicted -> Likely false, with sources
    - supported -> Likely true, with sources
    - unverified + fake_probability >= 0.7 -> Unverified: writing style looks suspicious
    - unverified + fake_probability < 0.7 -> Unverified
    """
    style = style_result if isinstance(style_result, dict) else {}
    fact = fact_check_result if isinstance(fact_check_result, dict) else {}

    fake_prob = _safe_probability(style.get("fake_probability"))
    key_words = style.get("key_words") or []
    if not isinstance(key_words, list):
        key_words = []

    raw_style_label = style.get("style_label") or style.get("label")
    if not raw_style_label:
        if fake_prob is not None and fake_prob >= 0.7:
            raw_style_label = "Suspicious writing style"
        elif fake_prob is not None:
            raw_style_label = "Neutral writing style"
        else:
            raw_style_label = "Not available"

    status = str(fact.get("status") or "unverified").strip().lower()
    if status not in {"supported", "contradicted", "unverified"}:
        status = "unverified"

    evidence = fact.get("evidence") or []
    sources = fact.get("sources") or []
    has_sources = isinstance(sources, list) and len(sources) > 0

    if status == "contradicted":
        verdict = "contradicted"
        verdict_label = "Likely false, with sources" if has_sources else "Likely false"
        confidence = 0.85 if has_sources else 0.72
        explanation = (
            "Retrieved fact-checking evidence contradicts the primary claim."
        )
    elif status == "supported":
        verdict = "supported"
        verdict_label = "Likely true, with sources" if has_sources else "Likely true"
        confidence = 0.88 if has_sources else 0.74
        explanation = (
            "Retrieved fact-checking evidence supports the primary claim."
        )
    else:
        verdict = "unverified"
        if fake_prob is not None and fake_prob >= 0.7:
            verdict_label = "Unverified: writing style looks suspicious"
            confidence = round(1.0 - (fake_prob * 0.5), 2)
            explanation = (
                "The writing style exhibits suspicious patterns, but factual evidence "
                "is currently insufficient to confirm or refute the claim."
            )
        else:
            verdict_label = "Unverified"
            confidence = 0.50
            explanation = (
                "Insufficient evidence is available to determine factual accuracy."
            )

    return {
        "verdict": verdict,
        "verdict_label": verdict_label,
        "confidence": confidence,
        "style_assessment": {
            "label": raw_style_label,
            "style_label": raw_style_label,
            "fake_probability": fake_prob,
            "key_words": key_words,
        },
        "fact_check": {
            "status": status,
            "evidence": evidence if isinstance(evidence, list) else [],
            "sources": sources if isinstance(sources, list) else [],
        },
        "explanation": explanation,
    }
