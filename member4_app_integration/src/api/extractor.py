"""URL article extraction utilities for TruthLens AI (Member 4)."""

from __future__ import annotations

from dataclasses import dataclass
import re
from urllib.parse import urlparse

from bs4 import BeautifulSoup
import requests
import trafilatura

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; TruthLensAI/1.0; +https://github.com/abhinav12614285/TruthLens-AI)"
    )
}


class ArticleExtractionError(Exception):
    """Raised when a URL cannot be fetched or yields no readable article text."""


@dataclass(frozen=True)
class ExtractedArticle:
    url: str
    title: str | None
    text: str
    method: str


def extract_article_from_url(url: str, timeout: int = 12) -> ExtractedArticle:
    """Fetch a web page and extract its main English article text."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ArticleExtractionError("Please provide a valid HTTP or HTTPS URL.")

    try:
        response = requests.get(url.strip(), headers=DEFAULT_HEADERS, timeout=timeout)
        response.raise_for_status()
    except requests.exceptions.RequestException as exc:
        raise ArticleExtractionError(f"Could not fetch URL: {exc}") from exc

    html_content = response.text
    if not html_content.strip():
        raise ArticleExtractionError("The target URL returned an empty response.")

    soup = BeautifulSoup(html_content, "html.parser")
    page_title = soup.title.string.strip() if soup.title and soup.title.string else None

    extracted = trafilatura.extract(
        html_content,
        include_comments=False,
        include_tables=False,
    )
    if extracted and extracted.strip():
        cleaned = re.sub(r"\s+", " ", extracted).strip()
        return ExtractedArticle(
            url=url.strip(),
            title=page_title,
            text=cleaned,
            method="trafilatura",
        )

    # Fallback: extract paragraph text from <article> or the full page
    container = soup.find("article") or soup
    paragraphs = [
        p.get_text(" ", strip=True)
        for p in container.find_all("p")
        if len(p.get_text(" ", strip=True)) > 25
    ]
    fallback_text = re.sub(r"\s+", " ", " ".join(paragraphs)).strip()
    if fallback_text:
        return ExtractedArticle(
            url=url.strip(),
            title=page_title,
            text=fallback_text,
            method="beautifulsoup",
        )

    raise ArticleExtractionError(
        "No readable article text could be extracted from the provided URL."
    )
