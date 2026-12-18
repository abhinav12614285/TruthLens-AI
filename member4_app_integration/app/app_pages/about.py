"""TruthLens AI — Project overview, objectives, and team modules."""

from __future__ import annotations

import streamlit as st

st.title("About TruthLens AI", icon=":material/info:", anchor=False)
st.caption(
    "Fake news and misinformation detection built around explainability and critical thinking."
)

# --------------------------------------------------
# MISSION & CORE PRINCIPLE
# --------------------------------------------------
col_mission, col_principle = st.columns([1.2, 0.8], gap="medium")

with col_mission:
    with st.container(border=True, height="stretch"):
        st.subheader("Project objectives", anchor=False)
        st.markdown(
            "- Analyse news content and surface suspicious linguistic writing patterns.\n"
            "- Detect potentially misleading or unsubstantiated factual claims.\n"
            "- Retrieve supporting or contradicting evidence with traceable sources.\n"
            "- Present verdicts clearly while communicating uncertainty honestly."
        )

with col_principle:
    with st.container(border=True, height="stretch"):
        st.subheader("Design principle", anchor=False)
        st.info(
            "A suspicious writing style does not automatically mean that a claim is false. "
            "TruthLens AI separates stylistic risk from factual verification so readers can "
            "judge both signals independently.",
            icon=":material/verified:",
        )

st.space("small")

# --------------------------------------------------
# TEAM MODULES & TECH STACK
# --------------------------------------------------
with st.container(border=True):
    st.subheader("Modular architecture", anchor=False)
    st.caption("Four coordinated workstreams defined across the TruthLens AI repository.")
    st.table(
        [
            {
                "Module": "member1_data_testing",
                "Role": "Data and testing lead",
                "Responsibility": "Dataset collection, deduplication, preprocessing, train/val/test splits, and validation suites.",
            },
            {
                "Module": "member2_ml_model",
                "Role": "ML model lead",
                "Responsibility": "Writing-style model training, calibration, evaluation, and style probability prediction.",
            },
            {
                "Module": "member3_fact_check",
                "Role": "Fact-checking lead",
                "Responsibility": "Claim extraction, evidence search, source retrieval, and stance verification.",
            },
            {
                "Module": "member4_app_integration",
                "Role": "App & integration lead",
                "Responsibility": "FastAPI backend, Streamlit landing page, verification dashboard, and report UI.",
            },
        ],
        border="horizontal",
        alt="TruthLens AI module responsibilities across data, ML modeling, fact checking, and app integration.",
    )

st.space("small")

with st.container(border=True):
    st.subheader("Technology stack", anchor=False)
    with st.container(horizontal=True):
        for tech in ["Python 3.13", "Streamlit", "FastAPI", "Pandas", "Scikit-learn", "Trafilatura", "BeautifulSoup", "Pytest"]:
            st.badge(tech, color="gray")
