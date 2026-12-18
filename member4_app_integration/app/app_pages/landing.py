"""TruthLens AI — Editorial overview and landing page."""

from __future__ import annotations

import streamlit as st

from member4_app_integration.app.components.backend_client import check_backend_health


def _open_dashboard_with_specimen(specimen_key: str) -> None:
    st.session_state.pending_specimen = specimen_key


def _go_to_dashboard() -> None:
    st.switch_page("app_pages/dashboard.py")


def _go_to_methodology() -> None:
    st.switch_page("app_pages/methodology.py")


@st.cache_data(ttl="15s", show_spinner=False)
def _cached_health(api_url: str) -> tuple[bool, str]:
    health = check_backend_health(api_url, timeout=1.2)
    return health.online, health.status_label


api_online, api_status = _cached_health(st.session_state.api_base_url)

# --------------------------------------------------
# HERO SECTION
# --------------------------------------------------
hero_left, hero_right = st.columns([1.15, 0.85], gap="large", vertical_alignment="center")

with hero_left:
    with st.container(horizontal=True, vertical_alignment="center"):
        st.badge("Misinformation forensics", icon=":material/fact_check:", color="blue")
        st.badge(
            f"API: {api_status}",
            icon=":material/check_circle:" if api_online else ":material/warning:",
            color="green" if api_online else "orange",
        )

    st.title("Separate how a claim sounds from whether it is true.", anchor=False)
    st.markdown(
        "TruthLens AI examines news articles, claims, and URLs through two independent "
        "lenses: machine-learning writing-style analysis and evidence-based fact checking. "
        "Sensational language raises a flag—never a verdict without verifiable sources."
    )

    st.space("small")

    with st.container(horizontal=True, vertical_alignment="center"):
        if st.button(
            "Open dashboard",
            icon=":material/query_stats:",
            type="primary",
            key="landing_open_dashboard",
        ):
            _go_to_dashboard()
        if st.button(
            "How it works",
            icon=":material/account_tree:",
            key="landing_open_methodology",
        ):
            _go_to_methodology()

    st.space("small")
    st.caption(
        "Independent ML style scoring  ·  Evidence-anchored verdicts  ·  Preserved source URLs"
    )

with hero_right:
    with st.container(border=True):
        with st.container(horizontal=True, vertical_alignment="center"):
            st.markdown("**Specimen dossier**")
            with st.container(horizontal=True, horizontal_alignment="right", width="content"):
                st.badge("Unverified", icon=":material/help:", color="orange")

        st.caption(
            "\"Secret internal memo reveals major national grid shutdown tonight—share "
            "immediately before mainstream outlets delete this report.\""
        )

        m_col1, m_col2 = st.columns(2, gap="small")
        m_col1.metric(
            label="Style risk score",
            value="78.0%",
            delta="Suspicious tone",
            delta_color="off",
            border=True,
            height="stretch",
        )
        m_col2.metric(
            label="Fact-check status",
            value="Unverified",
            delta="0 corroborating sources",
            delta_color="off",
            border=True,
            height="stretch",
        )

        st.info(
            "Held as Unverified: elevated style risk flags urgency cues, but missing "
            "evidence is never treated as proof of falsehood.",
            icon=":material/info:",
        )

        if st.button(
            "Inspect specimen in dashboard",
            icon=":material/arrow_forward:",
            key="landing_try_specimen",
            width="stretch",
            on_click=_open_dashboard_with_specimen,
            args=("Sensational claim without evidence",),
        ):
            _go_to_dashboard()

st.space("medium")

# --------------------------------------------------
# THREE-STAGE PIPELINE
# --------------------------------------------------
st.subheader("Three-stage verification pipeline", anchor=False)
st.caption(
    "Each module reports a structured contract so uncertainty stays visible at every step."
)

stages = [
    (
        "01",
        ":material/analytics:",
        "Writing style analysis",
        "ML classifier evaluates linguistic markers, sensational phrasing, and structural patterns—reporting a style-risk probability separate from factual truth.",
    ),
    (
        "02",
        ":material/search:",
        "Evidence examination",
        "Fact-checking extracts core claims, retrieves supporting or contradicting records, and preserves verifiable source URLs for human inspection.",
    ),
    (
        "03",
        ":material/fact_check:",
        "Calibrated assessment",
        "Combines style and evidence signals into Supported, Contradicted, or Unverified with a transparent narrative explanation.",
    ),
]

stage_cols = st.columns(3, gap="medium")
for col, (number, icon, title, summary) in zip(stage_cols, stages):
    with col:
        with st.container(border=True, height="stretch"):
            st.caption(f"Stage {number}")
            st.markdown(f"**{icon} {title}**")
            st.markdown(summary)

st.space("medium")

# --------------------------------------------------
# WORKSPACE CAPABILITIES & CONTRACT SUMMARY
# --------------------------------------------------
with st.container(border=True):
    cap_left, cap_right = st.columns([1.2, 0.8], gap="large", vertical_alignment="center")
    with cap_left:
        st.subheader("Built for transparent editorial review", anchor=False)
        st.markdown(
            "Submit raw article text or an HTTP/HTTPS link from the dashboard, inspect "
            "live FastAPI validation responses, or load built-in verification specimens to "
            "preview the full multi-module dossier."
        )
    with cap_right:
        st.table(
            {
                "Input": "Article text or HTTP(S) URL",
                "Verdicts": "Supported · Contradicted · Unverified",
                "Backend": "FastAPI on `127.0.0.1:8000`",
                "Safeguard": "Style score never overrides missing evidence",
            },
            border="horizontal",
        )
