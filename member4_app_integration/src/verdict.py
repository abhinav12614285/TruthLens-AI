"""Honest verdict rules (Member 4 codes, team review)."""

from __future__ import annotations

STYLE_THRESHOLD = 0.7
LABEL_LIKELY_FALSE = "Likely false"
LABEL_LIKELY_TRUE = "Likely true"
LABEL_UNVERIFIED_STYLE = "Unverified: writing style looks suspicious"
LABEL_UNVERIFIED = "Unverified"


def combine_verdict(style: dict, evidence: dict) -> dict:
    fake_probability = float(style.get("fake_probability", 0.5))
    if not 0.0 <= fake_probability <= 1.0:
      fake_probability = 0.5
    key_words = list(style.get("key_words") or [])
    status = (evidence.get("status") or "unverified").lower()
    sources = list(evidence.get("sources") or [])
    claims = list(evidence.get("claims") or [])
    note = evidence.get("note") or ""

    reasons: list[str] = []
    if status == "contradicted":
        label = LABEL_LIKELY_FALSE
        reasons.append("Trusted fact-checks contradict the main claim.")
    elif status == "supported":
        label = LABEL_LIKELY_TRUE
        reasons.append("Trusted fact-checks support the main claim.")
    elif fake_probability >= STYLE_THRESHOLD:
        label = LABEL_UNVERIFIED_STYLE
        reasons.append(
            f"No solid fact-check match was found, and the style reader score is {fake_probability:.2f} (≥ {STYLE_THRESHOLD:.1f})."
        )
    else:
        label = LABEL_UNVERIFIED
        reasons.append(
            "No solid fact-check match was found, so the app will not guess Real or Fake."
        )

    if key_words:
        reasons.append("Style trigger words: " + ", ".join(key_words[:8]) + ".")
    if claims:
        reasons.append("Main claim(s) checked: " + " | ".join(claims[:3]))
    if note:
        reasons.append(note)

    public_sources = [
        {
            "title": item.get("title") or "Source",
            "url": item.get("url") or "",
            "publisher": item.get("publisher") or "",
            "rating": item.get("rating") or "",
        }
        for item in sources
        if item.get("url")
    ]

    return {
        "label": label,
        "score": round(fake_probability, 4),
        "reasons": reasons,
        "sources": public_sources,
        "evidence_status": status,
        "key_words": key_words,
        "claims": claims,
    }
