from unittest.mock import patch

from member4_app_integration.src.api.main import AnalysisRequest, analyze_news


def test_missing_module_is_reported_as_partial():
    with patch("member4_app_integration.src.api.main._resolve_callable",
               side_effect=[lambda text: {"fake_probability": 0.8}, None]):
        result = analyze_news(AnalysisRequest(input_type="text", content="Example"))
    assert result["status"] == "partial"
    assert result["modules"]["fact_checker"] == "unavailable"
    assert result["analysis"]["verdict"] == "unverified"


def test_module_failure_does_not_create_a_completed_verdict():
    def fail(text):
        raise RuntimeError("Example failure")

    with patch("member4_app_integration.src.api.main._resolve_callable",
               side_effect=[fail, lambda text: {"status": "unverified"}]):
        result = analyze_news(AnalysisRequest(input_type="text", content="Example"))
    assert result["status"] == "partial"
    assert result["modules"]["ml_style_model"] == "failed"
