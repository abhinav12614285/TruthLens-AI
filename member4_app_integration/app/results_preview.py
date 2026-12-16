import streamlit as st

from member4_app_integration.app.components.results import display_results

st.set_page_config(
    page_title="TruthLens AI - Results Preview",
    page_icon="🔍",
    layout="wide"
)

st.title("TruthLens AI")
st.caption("Temporary Analysis Results Preview")

sample_result = {
    "verdict": "Unverified",
    "confidence": 0.85,

    "style_assessment": {
        "style_label": "Suspicious Writing Style",
        "fake_probability": 0.72
    },

    "fact_check": {
        "status": "unverified",
        "evidence": [
            "No reliable supporting evidence has been connected yet.",
            "The claim requires additional verification."
        ],
        "sources": [
            "Example source - replace with actual sources"
        ]
    },

    "explanation": (
        "The writing-style assessment indicates suspicious patterns. "
        "However, factual evidence is currently insufficient to "
        "determine whether the article is true or false."
    )
}

display_results(sample_result)