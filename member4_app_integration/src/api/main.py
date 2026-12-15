"""FastAPI backend for TruthLens AI."""

from urllib.parse import urlparse
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


app = FastAPI(
    title="TruthLens AI API",
    description="Backend API for news analysis and fact-checking.",
    version="1.0.0",
)

# Allow the Streamlit frontend to communicate with this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalysisRequest(BaseModel):
    input_type: Literal["text", "url"]
    content: str = Field(min_length=1, max_length=50000)


@app.get("/")
def home():
    return {
        "message": "Welcome to TruthLens AI API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "TruthLens AI Backend",
    }


@app.post("/analyze")
def analyze_news(request: AnalysisRequest):

    content = request.content.strip()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Input cannot be empty.",
        )

    if request.input_type == "url":
        parsed_url = urlparse(content)

        if (
            parsed_url.scheme not in {"http", "https"}
            or not parsed_url.netloc
        ):
            raise HTTPException(
                status_code=400,
                detail="Please provide a valid HTTP or HTTPS URL.",
            )

    # ML and fact-checking modules will be connected here.
    return {
        "status": "accepted",
        "input_type": request.input_type,
        "message": (
            "Input received successfully. "
            "Analysis modules are awaiting integration."
        ),
        "analysis": None,
    }