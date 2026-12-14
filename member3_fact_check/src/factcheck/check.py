"""Receipt Checker: check(text) -> status, sources (Member 3 contract)."""

from __future__ import annotations

import os
from functools import lru_cache

import requests
from dotenv import load_dotenv

from member3_fact_check.src.factcheck.claims import extract_claims

load_dotenv()

FACTCHECK_ENDPOINT = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
TIMEOUT = 12

FALSE_RATINGS = {
    "false",
    "fake",
    "pants on fire",
    "mostly false",
    "mostly-false",
    "incorrect",
    "misleading",
    "scam",
    "unfounded",
    "no evidence",
    "fabricated",
    "altered",
    "legend",
    "unproven",
    "unsupported",
}
TRUE_RATINGS = {
    "true",
    "mostly true",
    "mostly-true",
    "correct",
    "accurate",
    "real",
    "confirmed",
}


def _api_key() -> str:
    return os.getenv("GOOGLE_FACT_CHECK_API_KEY", "").strip()


def _rating_bucket(rating: str) -> str:
    value = (rating or "").strip().lower()
    if not value:
        return "unverified"
    if any(token in value for token in TRUE_RATINGS) and "false" not in value:
        return "supported"
    if any(token in value for token in FALSE_RATINGS) or value in {"false", "fake"}:
        return "contradicted"
    return "unverified"


def _search_claim(query: str, key: str) -> list[dict]:
    response = requests.get(
        FACTCHECK_ENDPOINT,
        params={"query": query[:300], "languageCode": "en", "pageSize": 5, "key": key},
        timeout=TIMEOUT,
    )
    if response.status_code != 200:
        return []
    payload = response.json()
    rows: list[dict] = []
    for claim in payload.get("claims", []):
        for review in claim.get("claimReview", []):
            publisher = (review.get("publisher") or {}).get("name") or ""
            rows.append(
                {
                    "title": review.get("title") or claim.get("text") or "Fact check",
                    "url": review.get("url") or "",
                    "publisher": publisher,
                    "rating": review.get("textualRating") or "",
                    "claim_text": claim.get("text") or query,
                }
            )
    return rows


def _majority_status(sources: list[dict]) -> str:
    if not sources:
        return "unverified"
    buckets = [_rating_bucket(item.get("rating", "")) for item in sources]
    contradicted = buckets.count("contradicted")
    supported = buckets.count("supported")
    if contradicted == 0 and supported == 0:
        return "unverified"
    if contradicted > supported:
        return "contradicted"
    if supported > contradicted:
        return "supported"
    return "unverified"


@lru_cache(maxsize=128)
def _cached_search(query: str, key: str) -> tuple[dict, ...]:
    return tuple(_search_claim(query, key))


def check(text: str) -> dict:
    """Return status: supported | contradicted | unverified, plus clickable sources."""
    claims = extract_claims(text, limit=3)
    key = _api_key()
    if not key:
        return {
            "status": "unverified",
            "sources": [],
            "claims": claims,
            "note": "No Google Fact Check API key is configured, so evidence is marked Unverified instead of guessed.",
        }

    sources: list[dict] = []
    queries = claims or [text[:280]]
    try:
        for query in queries:
            sources.extend(dict(item) for item in _cached_search(query, key))
    except requests.RequestException:
        return {
            "status": "unverified",
            "sources": [],
            "claims": claims,
            "note": "Fact-check lookup timed out. Marked Unverified instead of guessing.",
        }

    seen_urls: set[str] = set()
    unique: list[dict] = []
    for item in sources:
        url = item.get("url") or ""
        if url and url in seen_urls:
            continue
        if url:
            seen_urls.add(url)
        unique.append(item)

    status = _majority_status(unique)
    note = ""
    if status == "unverified":
        note = "No matching fact-check clearly supports or contradicts this claim."
    return {"status": status, "sources": unique[:8], "claims": claims, "note": note}
