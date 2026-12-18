"""UI and integration tests for the TruthLens AI Streamlit application."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from member4_app_integration.app.components.backend_client import (
    AnalysisResponse,
    BackendHealth,
)

APP_ENTRYPOINT = str(
    Path(__file__).resolve().parents[1] / "app" / "main.py"
)


def test_landing_page_renders_and_navigates_to_dashboard() -> None:
    with patch(
        "member4_app_integration.app.components.backend_client.check_backend_health",
        return_value=BackendHealth(online=False, status_label="Offline", detail="Offline"),
    ):
        at = AppTest.from_file(APP_ENTRYPOINT, default_timeout=10).run()
        assert not at.exception
        assert len(at.title) >= 1
        assert "Separate how a claim sounds" in at.title[0].value

        at.button(key="landing_try_specimen").click().run()
        assert not at.exception
        assert "Verification dashboard" in at.title[0].value
        assert at.session_state["active_result"]["mode"] == "preview"


def test_dashboard_live_backend_pending_response() -> None:
    with (
        patch(
            "member4_app_integration.app.components.backend_client.check_backend_health",
            return_value=BackendHealth(online=True, status_label="Online", detail="Healthy"),
        ),
        patch(
            "member4_app_integration.app.components.backend_client.submit_analysis",
            return_value=AnalysisResponse(
                ok=True,
                payload={
                    "status": "accepted",
                    "input_type": "text",
                    "message": "Input received successfully.",
                    "analysis": None,
                },
            ),
        ),
    ):
        at = AppTest.from_file(APP_ENTRYPOINT, default_timeout=10).run()
        at.switch_page("app_pages/dashboard.py").run()
        assert not at.exception

        at.text_area(key="dashboard_text_input").set_value(
            "City transit schedules will adjust for seasonal maintenance."
        )
        at.button(key="dashboard_analyze_btn").click().run()

        assert not at.exception
        assert at.session_state["active_result"]["mode"] == "accepted_pending"
        assert len(at.session_state["analysis_history"]) == 1


def test_dashboard_renders_live_analysis_result() -> None:
    live_analysis = {
        "verdict": "supported",
        "confidence": 0.9,
        "style_assessment": {
            "label": "Neutral reporting style",
            "fake_probability": 0.11,
        },
        "fact_check": {
            "status": "supported",
            "evidence": ["Official transit bulletin confirms schedule update."],
            "sources": ["https://example.org/transit-bulletin"],
        },
        "explanation": "Style is neutral and official transit bulletins corroborate the update.",
    }

    with (
        patch(
            "member4_app_integration.app.components.backend_client.check_backend_health",
            return_value=BackendHealth(online=True, status_label="Online", detail="Healthy"),
        ),
        patch(
            "member4_app_integration.app.components.backend_client.submit_analysis",
            return_value=AnalysisResponse(
                ok=True,
                payload={
                    "status": "completed",
                    "input_type": "text",
                    "analysis": live_analysis,
                },
            ),
        ),
    ):
        at = AppTest.from_file(APP_ENTRYPOINT, default_timeout=10).run()
        at.switch_page("app_pages/dashboard.py").run()
        at.text_area(key="dashboard_text_input").set_value("Transit update notice.")
        at.button(key="dashboard_analyze_btn").click().run()

        assert not at.exception
        assert at.session_state["active_result"]["mode"] == "live"
        assert len(at.echarts_chart) >= 1


def test_methodology_and_about_pages_render_without_error() -> None:
    with patch(
        "member4_app_integration.app.components.backend_client.check_backend_health",
        return_value=BackendHealth(online=False, status_label="Offline", detail="Offline"),
    ):
        at = AppTest.from_file(APP_ENTRYPOINT, default_timeout=10).run()
        at.switch_page("app_pages/methodology.py").run()
        assert not at.exception
        assert "How TruthLens AI works" in at.title[0].value

        at.switch_page("app_pages/about.py").run()
        assert not at.exception
        assert "About TruthLens AI" in at.title[0].value
