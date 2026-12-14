from member4_app_integration.src.verdict import (
    LABEL_LIKELY_FALSE,
    LABEL_LIKELY_TRUE,
    LABEL_UNVERIFIED,
    LABEL_UNVERIFIED_STYLE,
    combine_verdict,
)


def test_contradicted_wins():
    result = combine_verdict(
        {"fake_probability": 0.2, "key_words": []},
        {"status": "contradicted", "sources": [{"title": "A", "url": "https://example.com"}], "claims": ["x"]},
    )
    assert result["label"] == LABEL_LIKELY_FALSE
    assert result["sources"][0]["url"].startswith("https://")


def test_supported():
    result = combine_verdict(
        {"fake_probability": 0.9, "key_words": ["shocking"]},
        {"status": "supported", "sources": [{"title": "B", "url": "https://example.org"}], "claims": []},
    )
    assert result["label"] == LABEL_LIKELY_TRUE


def test_unverified_suspicious_style():
    result = combine_verdict(
        {"fake_probability": 0.81, "key_words": ["secret"]},
        {"status": "unverified", "sources": [], "claims": []},
    )
    assert result["label"] == LABEL_UNVERIFIED_STYLE


def test_unverified_no_guess():
    result = combine_verdict(
        {"fake_probability": 0.4, "key_words": []},
        {"status": "unverified", "sources": [], "claims": []},
    )
    assert result["label"] == LABEL_UNVERIFIED
