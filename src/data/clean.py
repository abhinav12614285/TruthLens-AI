"""Text cleaning with publisher-clue removal so the style model cannot cheat."""

from __future__ import annotations

import re

# Agency and masthead giveaways that leak the true/fake split in ISOT-style data.
PUBLISHER_PATTERNS = [
    r"\bReuters\b",
    r"\bAssociated Press\b",
    r"\bAP News\b",
    r"\bAFP\b",
    r"\bAgence France[- ]Presse\b",
    r"\bANI\b",
    r"\bPTI\b",
    r"\bIANS\b",
    r"\bPress Trust of India\b",
    r"\bAsian News International\b",
    r"\bBBC News\b",
    r"\bCNN\b",
    r"\bFox News\b",
    r"\bMSNBC\b",
    r"\bAl Jazeera\b",
    r"\bNDTV\b",
    r"\bTimes of India\b",
    r"\bThe Hindu\b",
    r"\bThe New York Times\b",
    r"\bNew York Times\b",
    r"\bWashington Post\b",
    r"\bThe Guardian\b",
    r"\bUSA TODAY\b",
    r"\bUSA Today\b",
]

DATELINE_RE = re.compile(
    r"^(?:[A-Z][A-Z.'\-\s]{2,40})(?:\s*\([A-Za-z .\-]{2,40}\))?\s*[-–—:]\s+",
)
PARENS_AGENCY_RE = re.compile(r"\((?:Reuters|AP|AFP|ANI|PTI|IANS|BBC|CNN)\)", re.I)
WHITESPACE_RE = re.compile(r"\s+")
URL_RE = re.compile(r"https?://\S+|www\.\S+", re.I)


def strip_publisher_clues(text: str) -> str:
    if not text:
        return ""
    cleaned = DATELINE_RE.sub("", text.strip())
    cleaned = PARENS_AGENCY_RE.sub("", cleaned)
    for pattern in PUBLISHER_PATTERNS:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)
    return cleaned


def clean_text(text: str) -> str:
    if text is None:
        return ""
    cleaned = str(text).replace("\x00", " ")
    cleaned = URL_RE.sub(" ", cleaned)
    cleaned = strip_publisher_clues(cleaned)
    cleaned = cleaned.replace("“", '"').replace("”", '"').replace("’", "'")
    cleaned = WHITESPACE_RE.sub(" ", cleaned).strip()
    return cleaned
