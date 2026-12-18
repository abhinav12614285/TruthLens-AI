"""Reference specimens and normalization helpers aligned with INTEGRATION_CONTRACT.md."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class VerdictMeta:
    label: str
    color: str
    icon: str
    summary: str


VERDICT_STYLE_MAP: dict[str, VerdictMeta] = {
    "supported": VerdictMeta(
        label="Supported",
        color="green",
        icon=":material/verified:",
        summary="Retrieved evidence supports the primary factual claims.",
    ),
    "verified": VerdictMeta(
        label="Verified",
        color="green",
        icon=":material/verified:",
        summary="Retrieved evidence supports the primary factual claims.",
    ),
    "true": VerdictMeta(
        label="Supported",
        color="green",
        icon=":material/verified:",
        summary="Retrieved evidence supports the primary factual claims.",
    ),
    "partially verified": VerdictMeta(
        label="Partially verified",
        color="blue",
        icon=":material/info:",
        summary="Some claims are corroborated, while others remain open.",
    ),
    "unverified": VerdictMeta(
        label="Unverified",
        color="orange",
        icon=":material/help:",
        summary="Available evidence is insufficient to confirm or refute the claim.",
    ),
    "inconclusive": VerdictMeta(
        label="Inconclusive",
        color="orange",
        icon=":material/help:",
        summary="Evidence is mixed or insufficient for a definitive verdict.",
    ),
    "contradicted": VerdictMeta(
        label="Contradicted",
        color="red",
        icon=":material/error:",
        summary="Retrieved evidence conflicts with the primary factual claims.",
    ),
    "false": VerdictMeta(
        label="Contradicted",
        color="red",
        icon=":material/error:",
        summary="Retrieved evidence conflicts with the primary factual claims.",
    ),
}


def get_verdict_meta(raw_status: Any) -> VerdictMeta:
    """Return consistent semantic label, badge color, and icon for any verdict/status string."""
    key = str(raw_status or "unverified").strip().lower()
    if key in VERDICT_STYLE_MAP:
        return VERDICT_STYLE_MAP[key]
    cleaned = str(raw_status or "Unverified").strip()
    return VerdictMeta(
        label=cleaned.capitalize(),
        color="gray",
        icon=":material/info:",
        summary="Assessment returned by connected analysis modules.",
    )


def normalize_probability(raw_value: Any) -> float | None:
    """Normalize a 0..1 or 0..100 numeric score into a 0..100 percentage float."""
    if raw_value is None:
        return None
    try:
        value = float(raw_value)
    except (TypeError, ValueError):
        return None
    if 0.0 <= value <= 1.0:
        value *= 100.0
    if 0.0 <= value <= 100.0:
        return round(value, 1)
    return None


def extract_style_label(style_assessment: dict[str, Any]) -> str:
    """Support both INTEGRATION_CONTRACT (`label`) and preview (`style_label`) keys."""
    raw = style_assessment.get("style_label") or style_assessment.get("label")
    return str(raw).strip() if raw else "Not available"


PREVIEW_SPECIMENS: dict[str, dict[str, Any]] = {
    "Sensational claim without evidence": {
        "input_type": "text",
        "title": "Sensational claim without corroborating sources",
        "source_note": "Preview specimen · Matches INTEGRATION_CONTRACT.md",
        "content": (
            "BREAKING: Secret internal memo reveals major national grid shutdown "
            "scheduled for midnight tonight! Share immediately before mainstream "
            "outlets delete this report."
        ),
        "analysis": {
            "verdict": "unverified",
            "confidence": 0.42,
            "style_assessment": {
                "label": "Suspicious writing style",
                "fake_probability": 0.78,
            },
            "fact_check": {
                "status": "unverified",
                "evidence": [
                    "No corroborating advisories found from national grid operators or official bulletins.",
                    "Language relies on urgency cues ('Share immediately', 'before outlets delete') without named attribution.",
                ],
                "sources": [],
            },
            "explanation": (
                "The ML style classifier flagged strong sensational and urgent phrasing "
                "(78.0% style risk). However, because no authoritative evidence is available "
                "yet, the factual verdict remains Unverified rather than Contradicted."
            ),
        },
    },
    "Corroborated meteorological bulletin": {
        "input_type": "text",
        "title": "Neutral public advisory with verifiable source data",
        "source_note": "Preview specimen · Supported claim pattern",
        "content": (
            "Regional meteorological agencies issued a coastal flood watch through Thursday "
            "evening following sustained gale-force winds and above-normal spring tides."
        ),
        "analysis": {
            "verdict": "supported",
            "confidence": 0.91,
            "style_assessment": {
                "label": "Neutral reporting style",
                "fake_probability": 0.12,
            },
            "fact_check": {
                "status": "supported",
                "evidence": [
                    "Coastal flood watch matches official meteorological bulletin parameters and tide-gauge readings.",
                    "Timeframe and affected shoreline zones align with published agency advisories.",
                ],
                "sources": [
                    "https://www.weather.gov/",
                    "https://oceanservice.noaa.gov/facts/springtide.html",
                ],
            },
            "explanation": (
                "Writing style exhibits low sensationalism (12.0% style risk) and "
                "retrieved public agency bulletins corroborate the flood watch details."
            ),
        },
    },
    "Contradicted viral policy rumor": {
        "input_type": "text",
        "title": "Viral post contradicted by primary public records",
        "source_note": "Preview specimen · Contradicted claim pattern",
        "content": (
            "A new federal rule passed yesterday imposes an automatic 18% surcharge on "
            "all domestic debit card transactions starting this Monday."
        ),
        "analysis": {
            "verdict": "contradicted",
            "confidence": 0.88,
            "style_assessment": {
                "label": "Suspicious writing style",
                "fake_probability": 0.81,
            },
            "fact_check": {
                "status": "contradicted",
                "evidence": [
                    "No rule or statutory amendment establishing an 18% debit surcharge appears in the official register.",
                    "Payment network fee schedules and central bank notices confirm no Monday surcharge takes effect.",
                ],
                "sources": [
                    "https://www.federalregister.gov/",
                    "https://www.federalreserve.gov/",
                ],
            },
            "explanation": (
                "Both linguistic signals and retrieved primary records point away from "
                "credibility: style risk is elevated (81.0%), and official regulatory "
                "registers contradict the claimed surcharge."
            ),
        },
    },
}
