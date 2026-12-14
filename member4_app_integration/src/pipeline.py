"""End-to-end: input → clean → style + receipts → verdict."""

from __future__ import annotations

from member1_data_testing.src.data.clean import clean_text
from member3_fact_check.src.factcheck.check import check
from member3_fact_check.src.factcheck.extract import extract_from_url, is_url
from member2_ml_model.src.ml.predict import predict
from member4_app_integration.src.verdict import combine_verdict


def resolve_text(text: str | None, url: str | None) -> dict:
    raw_text = (text or "").strip()
    raw_url = (url or "").strip()
    extraction = {"url": raw_url, "title": "", "text": "", "error": ""}

    if raw_url:
        extraction = extract_from_url(raw_url)
        article = extraction.get("text") or ""
        title = extraction.get("title") or ""
        merged = " ".join(part for part in (title, article, raw_text) if part).strip()
        return {"text": merged, "extraction": extraction}

    if is_url(raw_text) and not raw_url:
        extraction = extract_from_url(raw_text)
        article = extraction.get("text") or ""
        title = extraction.get("title") or ""
        merged = " ".join(part for part in (title, article) if part).strip()
        return {"text": merged, "extraction": extraction}

    return {"text": raw_text, "extraction": extraction}


def analyze(text: str | None = None, url: str | None = None) -> dict:
    resolved = resolve_text(text, url)
    extraction = resolved["extraction"]
    if extraction.get("error") and not resolved["text"]:
        return {
            "label": "Unverified",
            "score": 0.5,
            "reasons": [extraction["error"]],
            "sources": [],
            "evidence_status": "unverified",
            "key_words": [],
            "claims": [],
            "input_preview": "",
            "extraction": extraction,
        }

    cleaned = clean_text(resolved["text"])
    if len(cleaned) < 20:
        return {
            "label": "Unverified",
            "score": 0.5,
            "reasons": ["Please paste a longer English claim, article, or a working news link."],
            "sources": [],
            "evidence_status": "unverified",
            "key_words": [],
            "claims": [],
            "input_preview": cleaned,
            "extraction": extraction,
        }

    style = predict(cleaned)
    evidence = check(cleaned)
    result = combine_verdict(style, evidence)
    result["input_preview"] = cleaned[:600]
    result["extraction"] = extraction
    result["style"] = style
    result["evidence"] = {
        "status": evidence.get("status"),
        "note": evidence.get("note"),
        "claims": evidence.get("claims"),
    }
    return result
