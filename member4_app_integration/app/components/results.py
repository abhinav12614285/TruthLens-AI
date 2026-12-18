"""Reusable analysis report component for TruthLens AI."""

from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

import pandas as pd
import streamlit as st

from member4_app_integration.app.components.samples import (
    extract_style_label,
    get_verdict_meta,
    normalize_probability,
)


def _format_source_item(source: Any) -> str:
    """Format a source entry as a clickable Markdown link when it is an HTTP(S) URL."""
    text = str(source).strip()
    parsed = urlparse(text)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        label = parsed.netloc.removeprefix("www.")
        if parsed.path and parsed.path != "/":
            label = f"{label}{parsed.path}"
        return f"- [{label}]({text})"
    return f"- {text}"


def display_results(result: dict[str, Any]) -> None:
    """Render a structured TruthLens AI analysis report.

    Follows INTEGRATION_CONTRACT.md by keeping ML writing-style signals,
    evidence-based fact-checking, and the final combined assessment distinct.
    """
    if not isinstance(result, dict):
        st.error("Invalid analysis result received.", icon=":material/error:")
        return

    verdict_meta = get_verdict_meta(result.get("verdict"))
    display_verdict = str(result.get("verdict_label") or verdict_meta.label)
    confidence_pct = normalize_probability(result.get("confidence"))

    style = result.get("style_assessment")
    if not isinstance(style, dict):
        style = {}
    style_label = extract_style_label(style)
    style_prob_pct = normalize_probability(style.get("fake_probability"))
    key_words = style.get("key_words") if isinstance(style.get("key_words"), list) else []

    fact_check = result.get("fact_check")
    if not isinstance(fact_check, dict):
        fact_check = {}
    fact_meta = get_verdict_meta(fact_check.get("status"))
    evidence = fact_check.get("evidence")
    sources = fact_check.get("sources")

    # --------------------------------------------------
    # TOP DOSSIER SUMMARY
    # --------------------------------------------------
    with st.container(border=True):
        with st.container(horizontal=True, vertical_alignment="center"):
            with st.container(gap=None):
                st.subheader("Verification dossier", icon=":material/fact_check:", anchor=False)
                st.caption(verdict_meta.summary)
            with st.container(horizontal=True, horizontal_alignment="right", width="content"):
                st.badge(
                    f"Verdict: {verdict_meta.label}",
                    icon=verdict_meta.icon,
                    color=verdict_meta.color,
                )

        st.space("small")

        col_verdict, col_conf, col_style = st.columns(3, gap="medium")
        col_verdict.metric(
            label="Final verdict",
            value=display_verdict,
            delta=f"Evidence: {fact_meta.label}",
            delta_color="off",
            border=True,
            height="stretch",
            help="Combined assessment anchored on retrieved evidence rather than style alone.",
        )

        col_conf.metric(
            label="Assessment confidence",
            value=f"{confidence_pct:.1f}%" if confidence_pct is not None else "Pending",
            delta="Calibrated certainty" if confidence_pct is not None else "Awaiting modules",
            delta_color="off",
            border=True,
            height="stretch",
            help="Overall certainty reported by the verification pipeline.",
        )

        col_style.metric(
            label="Style risk signal",
            value=f"{style_prob_pct:.1f}%" if style_prob_pct is not None else "Pending",
            delta=style_label,
            delta_color="off",
            border=True,
            height="stretch",
            help="ML classifier score for sensational or misleading writing patterns, not factual truth.",
        )

        if style_prob_pct is not None or confidence_pct is not None:
            chart_rows = []
            if style_prob_pct is not None:
                chart_rows.append({"Signal": "Style risk score", "Percentage": style_prob_pct})
            if confidence_pct is not None:
                chart_rows.append({"Signal": "Assessment confidence", "Percentage": confidence_pct})
            chart_df = pd.DataFrame(chart_rows)

            takeaway_parts = []
            if style_prob_pct is not None:
                takeaway_parts.append(f"style risk at {style_prob_pct:.1f}%")
            if confidence_pct is not None:
                takeaway_parts.append(f"assessment confidence at {confidence_pct:.1f}%")

            st.space("small")
            st.echarts_chart(
                {
                    "dataset": {"source": chart_df},
                    "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
                    "grid": {"left": 160, "right": 32, "top": 16, "bottom": 28},
                    "xAxis": {"type": "value", "min": 0, "max": 100, "axisLabel": {"formatter": "{value}%"}},
                    "yAxis": {"type": "category", "inverse": True},
                    "series": [
                        {
                            "type": "bar",
                            "barWidth": 20,
                            "encode": {"x": "Percentage", "y": "Signal"},
                            "label": {"show": True, "position": "right", "formatter": "{@[1]}%"},
                        }
                    ],
                },
                height=140,
                alt=f"Signal comparison showing {', '.join(takeaway_parts)}.",
            )

    # --------------------------------------------------
    # MODULE 01 & MODULE 02 SIDE BY SIDE
    # --------------------------------------------------
    left_col, right_col = st.columns(2, gap="medium")

    with left_col:
        with st.container(border=True, height="stretch"):
            with st.container(horizontal=True, vertical_alignment="center"):
                st.markdown("**01 · Writing style analysis**")
                with st.container(horizontal=True, horizontal_alignment="right", width="content"):
                    st.badge("ML module", icon=":material/analytics:", color="blue")

            st.caption("Linguistic and structural patterns detected by the style classifier.")
            st.markdown(f"**Classification:** {style_label}")

            if style_prob_pct is not None:
                st.progress(
                    style_prob_pct / 100.0,
                    text=f"Style-based fake probability: {style_prob_pct:.1f}%",
                )
            elif style.get("fake_probability") is not None:
                st.warning("Style probability is outside the valid 0–100% range.")
            else:
                st.caption("Style probability is not available for this run.")

            if key_words:
                st.markdown("**Key indicative words**")
                with st.container(horizontal=True):
                    for kw in key_words[:10]:
                        st.badge(str(kw), color="gray")

            st.space("small")
            st.info(
                "A high style-risk score reflects suspicious phrasing or tone—it is not proof that a claim is factually false.",
                title="Epistemic safeguard",
                icon=":material/info:",
            )

    with right_col:
        with st.container(border=True, height="stretch"):
            with st.container(horizontal=True, vertical_alignment="center"):
                st.markdown("**02 · Evidence examination**")
                with st.container(horizontal=True, horizontal_alignment="right", width="content"):
                    st.badge(
                        fact_meta.label,
                        icon=fact_meta.icon,
                        color=fact_meta.color,
                    )

            st.caption("Claims cross-checked against retrieved evidence and reference sources.")

            st.markdown("**Evidence findings**")
            if isinstance(evidence, list) and evidence:
                st.markdown("\n".join(f"- {item}" for item in evidence))
            else:
                st.caption("No corroborating or contradicting evidence items were returned.")

            st.markdown("**Sources**")
            if isinstance(sources, list) and sources:
                st.markdown("\n".join(_format_source_item(src) for src in sources))
            else:
                st.caption("No external reference sources attached yet.")

    # --------------------------------------------------
    # MODULE 03 EXPLANATION
    # --------------------------------------------------
    with st.container(border=True):
        st.markdown("**03 · Combined assessment explanation**")
        explanation = result.get("explanation")
        if explanation:
            st.markdown(str(explanation))
        else:
            st.info(
                "No narrative explanation was supplied by the connected modules.",
                icon=":material/description:",
            )
