"""HTTP client helpers for communicating with the TruthLens AI FastAPI backend."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import requests

DEFAULT_API_URL = "http://127.0.0.1:8000"


@dataclass(frozen=True)
class BackendHealth:
    online: bool
    status_label: str
    detail: str


@dataclass(frozen=True)
class AnalysisResponse:
    ok: bool
    payload: dict[str, Any] | None = None
    error_message: str | None = None


def check_backend_health(base_url: str = DEFAULT_API_URL, timeout: float = 2.0) -> BackendHealth:
    """Query the FastAPI /health endpoint and return a non-throwing status summary."""
    cleaned_url = base_url.rstrip("/")
    try:
        response = requests.get(f"{cleaned_url}/health", timeout=timeout)
        response.raise_for_status()
        body = response.json()
        service = body.get("service", "TruthLens AI Backend")
        status = body.get("status", "healthy")
        return BackendHealth(
            online=True,
            status_label="Online",
            detail=f"{service} ({status})",
        )
    except requests.exceptions.ConnectionError:
        return BackendHealth(
            online=False,
            status_label="Offline",
            detail="Backend unreachable. Start FastAPI on port 8000 to run live requests.",
        )
    except requests.exceptions.Timeout:
        return BackendHealth(
            online=False,
            status_label="Timeout",
            detail="Backend health check timed out.",
        )
    except requests.exceptions.RequestException as exc:
        return BackendHealth(
            online=False,
            status_label="Unavailable",
            detail=f"Health check failed: {exc}",
        )


def submit_analysis(
    content: str,
    input_type: str = "text",
    base_url: str = DEFAULT_API_URL,
    timeout: int = 30,
) -> AnalysisResponse:
    """Submit text or a URL to POST /analyze and return structured status or error."""
    cleaned_url = base_url.rstrip("/")
    try:
        response = requests.post(
            f"{cleaned_url}/analyze",
            json={"input_type": input_type, "content": content.strip()},
            timeout=timeout,
        )
        if response.status_code >= 400:
            detail = _extract_error_detail(response)
            return AnalysisResponse(ok=False, error_message=detail)

        return AnalysisResponse(ok=True, payload=response.json())
    except requests.exceptions.ConnectionError:
        return AnalysisResponse(
            ok=False,
            error_message=(
                "Cannot connect to the FastAPI backend. "
                "Start it with `uvicorn member4_app_integration.src.api.main:app --reload`."
            ),
        )
    except requests.exceptions.Timeout:
        return AnalysisResponse(
            ok=False,
            error_message="The backend took too long to respond. Please try again.",
        )
    except requests.exceptions.RequestException as exc:
        return AnalysisResponse(
            ok=False,
            error_message=f"Request failed: {exc}",
        )


def _extract_error_detail(response: requests.Response) -> str:
    """Extract a readable message from FastAPI JSON error responses."""
    try:
        data = response.json()
        detail = data.get("detail")
        if isinstance(detail, str) and detail:
            return detail
        if isinstance(detail, list) and detail:
            first = detail[0]
            if isinstance(first, dict) and "msg" in first:
                return str(first["msg"])
    except ValueError:
        pass
    return f"Backend returned HTTP {response.status_code}."
