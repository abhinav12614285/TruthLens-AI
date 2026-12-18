"""FastAPI backend for TruthLens AI."""

from __future__ import annotations

import importlib
import logging
from typing import Any, Callable, Literal
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from member4_app_integration.src.api.extractor import (
    ArticleExtractionError,
    extract_article_from_url,
)
from member4_app_integration.src.api.verdict import combine_verdict

logger = logging.getLogger(__name__)

app = FastAPI(
    title="TruthLens AI API",
    description="Backend API for news analysis, URL extraction, and fact-checking.",
    version="1.1.0",
)

# Allow the Streamlit frontend to communicate with this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalysisRequest(BaseModel):
    input_type: Literal["text", "url"]
    content: str = Field(min_length=1, max_length=50000)


def _resolve_callable(module_candidates: tuple[str, ...], func_name: str) -> Callable[[str], dict[str, Any]] | None:
    """Safely look up predict() or check() once Member 2 / Member 3 modules are implemented."""
    for mod_path in module_candidates:
        try:
            mod = importlib.import_module(mod_path)
            fn = getattr(mod, func_name, None)
            if callable(fn):
                return fn
        except ImportError:
            continue
    return None


@app.get("/")
def home():
    return {
        "message": "Welcome to TruthLens AI API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    ml_ready = _resolve_callable(
        ("member2_ml_model.src.ml.predict", "member2_ml_model.src.ml"),
        "predict",
    ) is not None
    fc_ready = _resolve_callable(
        ("member3_fact_check.src.factcheck.check", "member3_fact_check.src.factcheck"),
        "check",
    ) is not None
    return {
        "status": "healthy",
        "service": "TruthLens AI Backend",
        "modules": {
            "url_extractor": True,
            "ml_style_model": ml_ready,
            "fact_checker": fc_ready,
        },
    }


@app.post("/analyze")
def analyze_news(request: AnalysisRequest):
    content = request.content.strip()
    if not content:
        raise HTTPException(status_code=400, detail="Input cannot be empty.")

    extracted_meta: dict[str, Any] | None = None
    article_text = content

    if request.input_type == "url":
        parsed_url = urlparse(content)
        if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
            raise HTTPException(
                status_code=400,
                detail="Please provide a valid HTTP or HTTPS URL.",
            )
        try:
            extracted = extract_article_from_url(content)
            article_text = extracted.text
            extracted_meta = {
                "url": extracted.url,
                "title": extracted.title,
                "method": extracted.method,
                "char_count": len(extracted.text),
                "preview": extracted.text[:400],
            }
        except ArticleExtractionError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    predict_fn = _resolve_callable(
        ("member2_ml_model.src.ml.predict", "member2_ml_model.src.ml"),
        "predict",
    )
    check_fn = _resolve_callable(
        ("member3_fact_check.src.factcheck.check", "member3_fact_check.src.factcheck"),
        "check",
    )

    if predict_fn is None and check_fn is None:
        return {
            "status": "accepted",
            "input_type": request.input_type,
            "extracted_article": extracted_meta,
            "message": (
                "Input processed successfully. "
                "ML (Member 2) and fact-checking (Member 3) modules are awaiting integration."
            ),
            "analysis": None,
        }

    modules = {}

    def run_module(name, function):
        if function is None:
            modules[name] = "unavailable"
            return None
        try:
            result = function(article_text)
            if not isinstance(result, dict):
                raise ValueError("Module did not return a dictionary")
            modules[name] = "completed"
            return result
        except Exception:
            logger.exception("Analysis module %s failed", name)
            modules[name] = "failed"
            return None

    style_result = run_module("ml_style_model", predict_fn)
    fact_result = run_module("fact_checker", check_fn)
    complete = all(state == "completed" for state in modules.values())
    if style_result is None and fact_result is None:
        return {
            "status": "unavailable",
            "input_type": request.input_type,
            "extracted_article": extracted_meta,
            "modules": modules,
            "message": "Analysis modules are currently unavailable.",
            "analysis": None,
        }
    combined = combine_verdict(style_result, fact_result)

    return {
        "status": "completed" if complete else "partial",
        "input_type": request.input_type,
        "extracted_article": extracted_meta,
        "modules": modules,
        "message": "Analysis completed." if complete else "Some analysis modules were unavailable.",
        "analysis": combined,
    }
