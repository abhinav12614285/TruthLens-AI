"""URL text extraction (Member 4)."""

from __future__ import annotations

import re
from urllib.parse import urlparse

import requests

USER_AGENT = (
    "Mozilla/5.0 (compatible; ClaimCheck/1.0; +https://localhost; research-prototype)"
)
TIMEOUT = 12
MAX_CHARS = 20000


def is_url(value: str) -> bool:
    if not value:
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def extract_from_url(url: str) -> dict:
    """Return extracted article text and a short error if extraction fails."""
    url = url.strip()
    if not is_url(url):
        return {"url": url, "title": "", "text": "", "error": "That does not look like a web link."}

    title = ""
    text = ""
    error = ""

    try:
        import trafilatura

        downloaded = trafilatura.fetch_url(url)
        if downloaded:
            result = trafilatura.extract(
                downloaded,
                include_comments=False,
                include_tables=False,
                output_format="json",
            )
            if result:
                import json

                payload = json.loads(result)
                title = payload.get("title") or ""
                text = payload.get("text") or ""
    except Exception as exc:
        error = str(exc)

    if len(text) < 80:
        try:
            response = requests.get(
                url,
                timeout=TIMEOUT,
                headers={"User-Agent": USER_AGENT},
            )
            response.raise_for_status()
            from bs4 import BeautifulSoup

            soup = BeautifulSoup(response.text, "lxml")
            if soup.title and soup.title.string:
                title = title or soup.title.string.strip()
            for tag in soup(["script", "style", "noscript", "nav", "footer", "form"]):
                tag.decompose()
            paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
            fallback = "\n".join(p for p in paragraphs if len(p) > 40)
            if len(fallback) > len(text):
                text = fallback
        except Exception as exc:
            error = error or str(exc)

    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]
    if len(text) < 40:
        return {
            "url": url,
            "title": title,
            "text": text,
            "error": error or "Could not read enough article text from that page.",
        }
    return {"url": url, "title": title, "text": text, "error": ""}
