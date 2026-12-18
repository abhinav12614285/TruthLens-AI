"""Standalone results preview script for TruthLens AI."""

import sys
from pathlib import Path

import streamlit as st

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from member4_app_integration.app.components.results import display_results

st.set_page_config(
    page_title="TruthLens AI — Results Preview",
    page_icon=":material/fact_check:",
    layout="wide",
)

st.title("TruthLens AI · Report preview", anchor=False)
st.caption("Standalone preview of the verification dossier component.")

sample_result = {
    "verdict": "Unverified",
    "confidence": 0.42,
    "style_assessment": {
        "style_label": "Suspicious Writing Style",
        "fake_probability": 0.78,
    },
    "fact_check": {
        "status": "unverified",
        "evidence": [
            "No reliable supporting evidence has been connected yet.",
            "The claim requires additional external verification.",
        ],
        "sources": [
            "https://www.reuters.com/fact-check/",
        ],
    },
    "explanation": (
        "The writing-style assessment indicates suspicious patterns. "
        "However, factual evidence is currently insufficient to "
        "determine whether the article is true or false."
    ),
}

display_results(sample_result)
