"""FastAPI contract: label, score, reasons, sources."""

from __future__ import annotations
from fastapi import FastAPI, HTTPException
from fastapi import FastAPI
from pydantic import BaseModel, Field

from member4_app_integration.src.pipeline import analyze

app = FastAPI(
    title="ClaimCheck API",
    description="Fake News and Misinformation Detector — style reader + receipt checker.",
    version="1.0.0",
)


class AnalyzeRequest(BaseModel):
    text: str | None = Field(default=None, description="English article or short claim")
    url: str | None = Field(default=None, description="Optional news URL")


class Source(BaseModel):
    title: str
    url: str
    publisher: str = ""
    rating: str = ""


class AnalyzeResponse(BaseModel):
    label: str
    score: float
    reasons: list[str]
    sources: list[Source]


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze_endpoint(payload: AnalyzeRequest) -> dict:
    try:
        result = analyze(text=payload.text, url=payload.url)

        return {
            "label": result["label"],
            "score": result["score"],
            "reasons": result["reasons"],
            "sources": result["sources"],
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while analyzing the claim."
        ) from exc
