"""TruthLens AI — Interactive news verification dashboard."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import pandas as pd
import streamlit as st

from member4_app_integration.app.components.backend_client import (
    DEFAULT_API_URL,
    check_backend_health,
    submit_analysis,
)
from member4_app_integration.app.components.results import display_results
from member4_app_integration.app.components.samples import (
    PREVIEW_SPECIMENS,
    get_verdict_meta,
    normalize_probability,
)


@st.cache_data(ttl="15s", show_spinner=False)
def _get_backend_health(api_url: str):
    return check_backend_health(api_url, timeout=1.5)


def _clear_inputs() -> None:
    st.session_state.dashboard_text_input = ""
    st.session_state.dashboard_url_input = ""
    st.session_state.active_result = None
    st.session_state.active_submission = None


def _queue_specimen(specimen_key: str) -> None:
    st.session_state.pending_specimen = specimen_key


def _record_history(
    *,
    mode: str,
    input_type: str,
    content: str,
    verdict_label: str,
    style_prob: float | None,
    result_payload: dict[str, Any],
) -> None:
    excerpt = " ".join(content.strip().split())
    if len(excerpt) > 72:
        excerpt = f"{excerpt[:69]}..."

    entry = {
        "time": datetime.now().strftime("%H:%M:%S"),
        "mode": "Preview" if mode == "preview" else "Live API",
        "input_type": input_type.upper(),
        "excerpt": excerpt,
        "verdict": verdict_label,
        "style_risk": style_prob if style_prob is not None else 0.0,
        "has_style_risk": style_prob is not None,
        "payload": result_payload,
    }
    st.session_state.analysis_history.insert(0, entry)
    st.session_state.analysis_history = st.session_state.analysis_history[:25]


def _inspect_history_row() -> None:
    click = st.session_state.get("history_inspect_btn")
    if not click:
        return
    row_idx = click.get("row") if isinstance(click, dict) else getattr(click, "row", None)
    history = st.session_state.get("analysis_history", [])
    if row_idx is not None and 0 <= row_idx < len(history):
        st.session_state.active_result = history[row_idx]["payload"]


# Apply queued specimen before instantiating bound widgets.
pending_key = st.session_state.get("pending_specimen")
if pending_key and pending_key in PREVIEW_SPECIMENS:
    specimen = PREVIEW_SPECIMENS[pending_key]
    st.session_state.dashboard_input_mode = "Article text"
    st.session_state.dashboard_text_input = specimen["content"]
    specimen_payload = {
        "mode": "preview",
        "title": specimen["title"],
        "analysis": specimen["analysis"],
    }
    st.session_state.active_result = specimen_payload
    st.session_state.active_submission = specimen["content"]
    style_pct = normalize_probability(specimen["analysis"]["style_assessment"].get("fake_probability"))
    verdict_meta = get_verdict_meta(specimen["analysis"].get("verdict"))
    _record_history(
        mode="preview",
        input_type="text",
        content=specimen["content"],
        verdict_label=verdict_meta.label,
        style_prob=style_pct,
        result_payload=specimen_payload,
    )
    st.session_state.pending_specimen = None

# --------------------------------------------------
# HEADER & BACKEND STATUS TOOLBAR
# --------------------------------------------------
health = _get_backend_health(st.session_state.api_base_url)

with st.container(horizontal=True, vertical_alignment="center"):
    with st.container(gap=None):
        st.title("Verification dashboard", icon=":material/query_stats:", anchor=False)
        st.caption(
            "Submit an article or URL to inspect linguistic style signals, retrieved evidence, and combined verdicts."
        )

    with st.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center", width="content"):
        st.badge(
            f"Backend: {health.status_label}",
            icon=":material/check_circle:" if health.online else ":material/warning:",
            color="green" if health.online else "orange",
        )
        if st.button("Refresh", icon=":material/refresh:", type="tertiary", key="dash_refresh_health"):
            _get_backend_health.clear()
            st.rerun()
        with st.popover("API settings", icon=":material/tune:"):
            updated_url = st.text_input(
                "FastAPI base URL",
                value=st.session_state.api_base_url,
                key="dash_api_url_input",
                help="Default local server is http://127.0.0.1:8000.",
            )
            with st.container(horizontal=True):
                if st.button("Apply", type="primary", key="dash_apply_api_url"):
                    cleaned = updated_url.strip() or DEFAULT_API_URL
                    st.session_state.api_base_url = cleaned
                    _get_backend_health.clear()
                    st.rerun()
                if st.button("Reset default", key="dash_reset_api_url"):
                    st.session_state.api_base_url = DEFAULT_API_URL
                    _get_backend_health.clear()
                    st.rerun()
            st.caption(health.detail)

st.space("small")

# --------------------------------------------------
# SESSION TELEMETRY KPI STRIP
# --------------------------------------------------
history = st.session_state.analysis_history
supported_count = sum(1 for item in history if item["verdict"] in {"Supported", "Verified"})
unverified_count = sum(1 for item in history if item["verdict"] in {"Unverified", "Inconclusive", "Pending modules"})
contradicted_count = sum(1 for item in history if item["verdict"] == "Contradicted")

kpi1, kpi2, kpi3, kpi4 = st.columns(4, gap="medium")
kpi1.metric(
    label="Session checks",
    value=str(len(history)),
    delta="Current browser session",
    delta_color="off",
    border=True,
    height="stretch",
)
kpi2.metric(
    label="Supported",
    value=str(supported_count),
    delta="Evidence corroborated",
    delta_color="off",
    border=True,
    height="stretch",
)
kpi3.metric(
    label="Unverified / pending",
    value=str(unverified_count),
    delta="Insufficient evidence",
    delta_color="off",
    border=True,
    height="stretch",
)
kpi4.metric(
    label="Contradicted",
    value=str(contradicted_count),
    delta="Conflicting records",
    delta_color="off",
    border=True,
    height="stretch",
)

st.space("small")

# --------------------------------------------------
# SUBMISSION COMPOSER + PREVIEW SPECIMENS
# --------------------------------------------------
composer_col, specimens_col = st.columns([1.6, 0.9], gap="medium")

with composer_col:
    with st.container(border=True, height="stretch"):
        st.subheader("Submit content for verification", icon=":material/article:", anchor=False)

        input_mode = st.segmented_control(
            "Input mode",
            ["Article text", "Article URL"],
            key="dashboard_input_mode",
            persist_state="session",
        )
        # Fallback if a user clicks the already-selected pill to deselect
        if input_mode is None:
            input_mode = "Article text"

        if input_mode == "Article text":
            submission_content = st.text_area(
                "News article or claim",
                key="dashboard_text_input",
                height=210,
                placeholder="Paste the complete article text or claim to examine...",
                help="Include headline and body paragraphs for richer style and claim extraction.",
                persist_state="session",
            )
            char_count = len(submission_content.strip())
            st.caption(f"{char_count:,} / 50,000 characters")
            input_type = "text"
        else:
            submission_content = st.text_input(
                "Article URL",
                key="dashboard_url_input",
                placeholder="https://example.com/news-article",
                help="Enter a valid HTTP or HTTPS news article URL.",
                persist_state="session",
            )
            st.caption(
                "FastAPI validates HTTP/HTTPS URL formatting; automated article scraping plugs in via Member 3."
            )
            input_type = "url"

        st.space("stretch")

        with st.container(horizontal=True, vertical_alignment="center"):
            analyze_clicked = st.button(
                "Analyze with backend",
                icon=":material/search:",
                type="primary",
                key="dashboard_analyze_btn",
                width="stretch",
            )
            st.button(
                "Clear",
                icon=":material/restart_alt:",
                key="dashboard_clear_btn",
                on_click=_clear_inputs,
            )

with specimens_col:
    with st.container(border=True, height="stretch"):
        st.subheader("Preview specimens", icon=":material/menu_book:", anchor=False)
        st.caption(
            "Load an example dossier to inspect how TruthLens AI presents style signals alongside evidence."
        )

        specimen_icons = {
            "Sensational claim without evidence": ":material/help:",
            "Corroborated meteorological bulletin": ":material/verified:",
            "Contradicted viral policy rumor": ":material/error:",
        }

        for idx, (label, spec) in enumerate(PREVIEW_SPECIMENS.items()):
            st.button(
                label,
                icon=specimen_icons.get(label, ":material/description:"),
                key=f"specimen_btn_{idx}",
                width="stretch",
                on_click=_queue_specimen,
                args=(label,),
            )

        st.space("stretch")
        st.caption(
            "Specimens render locally as UI previews and are explicitly labeled so they are never confused with live ML output."
        )

# --------------------------------------------------
# BACKEND SUBMISSION HANDLER
# --------------------------------------------------
if analyze_clicked:
    cleaned_content = submission_content.strip()
    if not cleaned_content:
        st.warning(
            "Enter news text or an article URL before running an analysis.",
            title="Missing input",
            icon=":material/warning:",
        )
    else:
        with st.spinner("Sending request to TruthLens AI backend..."):
            api_response = submit_analysis(
                content=cleaned_content,
                input_type=input_type,
                base_url=st.session_state.api_base_url,
            )

        if not api_response.ok:
            st.error(
                api_response.error_message or "Backend request failed.",
                title="Analysis request failed",
                icon=":material/error:",
            )
        else:
            payload = api_response.payload or {}
            analysis_data = payload.get("analysis")
            st.session_state.active_submission = cleaned_content

            if isinstance(analysis_data, dict):
                live_payload = {
                    "mode": "partial" if payload.get("status") == "partial" else "live",
                    "title": "Live backend analysis",
                    "analysis": analysis_data,
                    "raw": payload,
                }
                st.session_state.active_result = live_payload
                verdict_meta = get_verdict_meta(analysis_data.get("verdict"))
                style_obj = analysis_data.get("style_assessment") or {}
                style_pct = normalize_probability(
                    style_obj.get("fake_probability") if isinstance(style_obj, dict) else None
                )
                _record_history(
                    mode="live",
                    input_type=input_type,
                    content=cleaned_content,
                    verdict_label=verdict_meta.label,
                    style_prob=style_pct,
                    result_payload=live_payload,
                )
            else:
                pending_payload = {
                    "mode": "accepted_pending",
                    "title": "Input accepted by FastAPI",
                    "raw": payload,
                }
                st.session_state.active_result = pending_payload
                _record_history(
                    mode="live",
                    input_type=input_type,
                    content=cleaned_content,
                    verdict_label="Pending modules",
                    style_prob=None,
                    result_payload=pending_payload,
                )

# --------------------------------------------------
# ACTIVE ANALYSIS RESULT
# --------------------------------------------------
active = st.session_state.active_result
if active:
    st.space("small")
    mode = active.get("mode")

    if mode == "preview":
        st.info(
            "Displayed from built-in preview specimens to demonstrate the full report UI. "
            "Use **Analyze with backend** to test live FastAPI requests.",
            title=f"Preview specimen · {active.get('title', '')}",
            icon=":material/visibility:",
        )
        display_results(active["analysis"])

    elif mode in {"live", "partial"}:
        if mode == "partial":
            st.warning("Partial analysis. One or more modules did not complete.")
        else:
            st.success(
                "Live analysis returned by the connected TruthLens AI backend.",
                icon=":material/check_circle:",
            )
        display_results(active["analysis"])

    elif mode == "accepted_pending":
        raw = active.get("raw") or {}
        with st.container(border=True):
            with st.container(horizontal=True, vertical_alignment="center"):
                st.subheader("Input accepted by backend", icon=":material/check_circle:", anchor=False)
                with st.container(horizontal=True, horizontal_alignment="right", width="content"):
                    st.badge("Awaiting ML & fact-check modules", icon=":material/pending:", color="blue")

            st.markdown(
                f"FastAPI validated your `{raw.get('input_type', 'text')}` submission and returned "
                "`analysis: null`. No final verdict is generated until the style-analysis (Member 2) "
                "and fact-checking (Member 3) modules are wired into `POST /analyze`."
            )

            extracted = raw.get("extracted_article")
            if isinstance(extracted, dict) and extracted.get("preview"):
                st.markdown(
                    f"**Extracted article** ({extracted.get('method', 'extractor')} · "
                    f"{extracted.get('char_count', 0):,} chars)"
                )
                if extracted.get("title"):
                    st.caption(f"Title: {extracted['title']}")
                st.text(extracted["preview"])

            json_expander = st.expander("Inspect raw backend JSON", on_change="rerun")
            if json_expander.open:
                with json_expander:
                    st.json(raw)

# --------------------------------------------------
# SESSION VERIFICATION HISTORY & ANALYTICS
# --------------------------------------------------
if st.session_state.analysis_history:
    st.space("small")
    with st.container(border=True):
        st.subheader("Session activity", icon=":material/history:", anchor=False)
        st.caption("Checks recorded during this browser session. Select a row action to reload its dossier.")

        tab_log, tab_chart = st.tabs(
            ["Recent checks", "Verdict distribution"],
            key="session_activity_tabs",
            on_change="rerun",
        )

        if tab_log.open:
            with tab_log:
                history_df = pd.DataFrame(
                    [
                        {
                            "Time": item["time"],
                            "Source": item["mode"],
                            "Type": item["input_type"],
                            "Verdict": item["verdict"],
                            "Style risk": item["style_risk"] if item["has_style_risk"] else None,
                            "Excerpt": item["excerpt"],
                            "Action": ":material/visibility: Inspect",
                        }
                        for item in st.session_state.analysis_history
                    ]
                )
                st.dataframe(
                    history_df,
                    hide_index=True,
                    alt="Recent TruthLens AI verification checks from the current session.",
                    column_config={
                        "Time": st.column_config.TextColumn("Time", width="small"),
                        "Source": st.column_config.TextColumn("Source", width="small"),
                        "Type": st.column_config.TextColumn("Type", width="small"),
                        "Verdict": st.column_config.TextColumn("Verdict", width="medium"),
                        "Style risk": st.column_config.ProgressColumn(
                            "Style risk",
                            min_value=0,
                            max_value=100,
                            format="%.1f%%",
                        ),
                        "Excerpt": st.column_config.TextColumn("Submitted excerpt", width="large"),
                        "Action": st.column_config.ButtonColumn(
                            "Dossier",
                            on_click=_inspect_history_row,
                            key="history_inspect_btn",
                        ),
                    },
                )

        if tab_chart.open:
            with tab_chart:
                counts_df = (
                    pd.DataFrame(st.session_state.analysis_history)
                    .groupby("verdict", as_index=False)
                    .size()
                    .rename(columns={"verdict": "Verdict", "size": "Count"})
                )
                st.echarts_chart(
                    {
                        "dataset": {"source": counts_df},
                        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
                        "xAxis": {"type": "category"},
                        "yAxis": {"type": "value", "minInterval": 1},
                        "series": [
                            {
                                "type": "bar",
                                "barMaxWidth": 48,
                                "encode": {"x": "Verdict", "y": "Count"},
                            }
                        ],
                    },
                    height=240,
                    alt="Bar chart summarizing session checks grouped by verdict category.",
                )
