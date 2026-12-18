"""Tests for FastAPI URL extraction, verdict rules, and /analyze endpoint."""

from __future__ import annotations

from unittest.mock import patch

from member4_app_integration.src.api.extractor import ExtractedArticle
from member4_app_integration.src.api.main import AnalysisRequest, analyze_news
from member4_app_integration.src.api.verdict import combine_verdict


def test_verdict_rules_cover_all_four_blueprint_cases():
    r1 = combine_verdict({"fake_probability": 0.2}, {"status": "contradicted", "sources": ["https://a.com"]})
    assert r1["verdict"] == "contradicted"
    assert r1["verdict_label"] == "Likely false, with sources"

    r2 = combine_verdict({"fake_probability": 0.2}, {"status": "supported", "sources": ["https://b.com"]})
    assert r2["verdict"] == "supported"
    assert r2["verdict_label"] == "Likely true, with sources"

    r3 = combine_verdict({"fake_probability": 0.78, "key_words": ["breaking", "secret"]}, {"status": "unverified"})
    assert r3["verdict"] == "unverified"
    assert r3["verdict_label"] == "Unverified: writing style looks suspicious"
    assert r3["style_assessment"]["key_words"] == ["breaking", "secret"]

    r4 = combine_verdict({"fake_probability": 0.45}, {"status": "unverified"})
    assert r4["verdict"] == "unverified"
    assert r4["verdict_label"] == "Unverified"


def test_analyze_url_extracts_article_and_returns_preview():
    fake_article = ExtractedArticle(
        url="https://example.org/news",
        title="Example News",
        text="Clean extracted article body text for verification.",
        method="trafilatura",
    )
    with patch(
        "member4_app_integration.src.api.main.extract_article_from_url",
        return_value=fake_article,
    ):
        body = analyze_news(
            AnalysisRequest(input_type="url", content="https://example.org/news")
        )

    assert body["extracted_article"]["title"] == "Example News"
    assert body["extracted_article"]["method"] == "trafilatura"


def test_analyze_runs_connected_predict_and_check():
    def mock_predict(text: str):
        return {"fake_probability": 0.82, "key_words": ["urgent", "shocking"]}

    def mock_check(text: str):
        return {"status": "unverified", "evidence": [], "sources": []}

    with patch(
        "member4_app_integration.src.api.main._resolve_callable",
        side_effect=[mock_predict, mock_check],
    ):
        body = analyze_news(
            AnalysisRequest(input_type="text", content="Urgent shocking rumor text.")
        )

    assert body["status"] == "completed"
    assert body["analysis"]["verdict_label"] == "Unverified: writing style looks suspicious"
    assert body["analysis"]["style_assessment"]["key_words"] == ["urgent", "shocking"]
