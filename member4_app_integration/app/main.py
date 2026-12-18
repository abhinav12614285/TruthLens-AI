"""TruthLens AI — Streamlit multipage application entrypoint."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from member4_app_integration.app.components.backend_client import DEFAULT_API_URL

st.set_page_config(
    page_icon=":material/fact_check:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Initialize session-scoped state in one place.
if "api_base_url" not in st.session_state:
    st.session_state.api_base_url = DEFAULT_API_URL
if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []
if "active_result" not in st.session_state:
    st.session_state.active_result = None
if "active_submission" not in st.session_state:
    st.session_state.active_submission = None
if "pending_specimen" not in st.session_state:
    st.session_state.pending_specimen = None
if "dashboard_input_mode" not in st.session_state:
    st.session_state.dashboard_input_mode = "Article text"
if "dashboard_text_input" not in st.session_state:
    st.session_state.dashboard_text_input = ""
if "dashboard_url_input" not in st.session_state:
    st.session_state.dashboard_url_input = ""

pages = [
    st.Page(
        "app_pages/landing.py",
        title="Overview",
        icon=":material/home:",
        default=True,
        help=(
            "TruthLens AI overview: editorial landing page, live specimen dossier, "
            "and three-stage misinformation verification summary."
        ),
    ),
    st.Page(
        "app_pages/dashboard.py",
        title="Dashboard",
        icon=":material/query_stats:",
        help=(
            "Verification workspace: submit article text or URLs to the FastAPI backend, "
            "preview sample specimens, and inspect session verification history."
        ),
    ),
    st.Page(
        "app_pages/methodology.py",
        title="How it works",
        icon=":material/account_tree:",
        help=(
            "Verification architecture, pipeline diagram, and integration contract rules "
            "separating writing style from factual evidence."
        ),
    ),
    st.Page(
        "app_pages/about.py",
        title="About",
        icon=":material/info:",
        help=(
            "Project mission, core objectives, and team module responsibilities "
            "across TruthLens AI."
        ),
    ),
]

current_page = st.navigation(pages, position="top")
current_page.run()
