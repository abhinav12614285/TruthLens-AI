"""Collect review candidates and validate a manually reviewed holdout."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
import requests

FIELDS = ("claim_id", "text", "label", "verdict", "source_url", "fact_check_org", "collected_date")
API_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"


def binary_rating(rating: str) -> str | None:
    """Only map explicit binary ratings. Mixed or unfamiliar ratings need review."""
    normalized = rating.strip().lower()
    if normalized in {"true", "correct"}:
        return "0"
    if normalized in {"false", "incorrect", "pants on fire", "pants on fire!"}:
        return "1"
    return None


def collect_candidates(key: str, publisher: str, limit: int = 100, max_age_days: int = 365,
                       get=requests.get) -> pd.DataFrame:
    """Fetch candidates from one publisher. Review them before using as ground truth."""
    if not key or not publisher or limit < 1 or max_age_days < 1:
        raise ValueError("A key, publisher, positive limit and age are required.")
    rows, seen, tokens = [], set(), set()
    token = None
    while len(rows) < limit:
        params = {"key": key, "reviewPublisherSiteFilter": publisher, "languageCode": "en",
                  "maxAgeDays": max_age_days, "pageSize": min(50, limit)}
        if token:
            params["pageToken"] = token
        try:
            response = get(API_URL, params=params, timeout=30)
            response.raise_for_status()
            body = response.json()
        except (requests.RequestException, ValueError) as exc:
            raise RuntimeError("Fact Check API request failed. Check API access and quota.") from None
        for claim in body.get("claims", []):
            text = str(claim.get("text") or "").strip()
            fingerprint = " ".join(text.casefold().split())
            if not fingerprint or fingerprint in seen:
                continue
            reviews = claim.get("claimReview") or []
            for review in reviews:
                if not str(review.get("languageCode", "en")).lower().startswith("en"):
                    continue
                url = str(review.get("url") or "")
                org = (review.get("publisher") or {}).get("name") or ""
                if not valid_url(url) or not org:
                    continue
                rating = str(review.get("textualRating") or "")
                label = binary_rating(rating)
                rows.append({"claim_id": f"FC-{len(rows)+1:03d}", "text": text,
                             "label": label or "", "verdict": {"0": "supported", "1": "contradicted"}.get(label, ""),
                             "source_url": url, "fact_check_org": org,
                             "collected_date": date.today().isoformat(), "original_rating": rating,
                             "review_date": review.get("reviewDate", "")})
                seen.add(fingerprint)
                break
            if len(rows) >= limit:
                break
        token = body.get("nextPageToken")
        if not token or token in tokens:
            break
        tokens.add(token)
    return pd.DataFrame(rows, columns=[*FIELDS, "original_rating", "review_date"])


def valid_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def validate_fresh_claims(frame: pd.DataFrame, min_count: int = 100,
                          training_files: tuple[Path, ...] = ()) -> list[str]:
    """Return validation issues. A reviewed binary label is required for every row."""
    missing = set(FIELDS) - set(frame.columns)
    if missing:
        return [f"Missing columns: {sorted(missing)}"]
    data = frame.fillna("").astype(str)
    issues = []
    if len(data) < min_count:
        issues.append(f"Expected at least {min_count} claims, found {len(data)}.")
    for field in FIELDS:
        if data[field].str.strip().eq("").any():
            issues.append(f"Empty values in {field}.")
    for field in ("claim_id", "text"):
        normalized = data[field].str.casefold().str.split().str.join(" ")
        if normalized.duplicated().any():
            issues.append(f"Duplicate {field} values.")
    expected = {"0": "supported", "1": "contradicted"}
    if any(expected.get(label) != verdict for label, verdict in zip(data.label, data.verdict)):
        issues.append("Labels must be 0/supported or 1/contradicted.")
    if not data.source_url.map(valid_url).all():
        issues.append("Every claim needs an HTTP(S) fact-check URL.")
    for value in data.collected_date:
        try:
            date.fromisoformat(value)
        except ValueError:
            issues.append("Invalid collected_date; use YYYY-MM-DD.")
            break
    texts = set(data.text.map(lambda s: " ".join(s.casefold().split())))
    for path in training_files:
        other = pd.read_csv(path, usecols=["text"], dtype=str).fillna("")
        overlap = texts.intersection(other.text.map(lambda s: " ".join(s.casefold().split())))
        if overlap:
            issues.append(f"{len(overlap)} exact normalized text overlaps with {path}.")
    return issues
