import html
import streamlit as st


def display_results(result):
    """
    Display TruthLens AI analysis results.

    Expected structure:
    {
        "verdict": "Unverified",
        "confidence": 0.85,
        "style_assessment": {
            "style_label": "Suspicious Writing Style",
            "fake_probability": 0.72
        },
        "fact_check": {
            "status": "unverified",
            "evidence": [],
            "sources": []
        },
        "explanation": "..."
    }
    """

    # Validate incoming result
    if not isinstance(result, dict):
        st.error("Invalid analysis result received.")
        return

    # -----------------------------------------
    # RESULTS STYLING
    # -----------------------------------------

    st.markdown("""
    <style>
        .result-heading {
            color: #2563eb;
            font-size: 28px;
            font-weight: 800;
            margin-bottom: 5px;
        }

        .result-subtitle {
            color: #94a3b8;
            font-size: 13px;
            margin-bottom: 20px;
        }

        .result-card {
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(148,163,184,0.3);
            border-radius: 13px;
            padding: 19px;
            margin-bottom: 12px;
        }

        .result-label {
            color: #94a3b8;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1px;
        }

        .result-value {
            color: inherit;
            font-size: 21px;
            font-weight: 750;
            margin-top: 8px;
        }

        .result-description {
            color: #94a3b8;
            font-size: 13px;
            line-height: 1.6;
            margin-top: 7px;
        }

        .result-section-title {
            color: #3b82f6;
            font-size: 19px;
            font-weight: 750;
            margin-top: 22px;
            margin-bottom: 12px;
        }
    </style>
    """, unsafe_allow_html=True)

    # -----------------------------------------
    # HEADER
    # -----------------------------------------

    st.markdown(
        '<div class="result-heading">Analysis Report</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="result-subtitle">'
        'A structured breakdown of your submitted news article.'
        '</div>',
        unsafe_allow_html=True
    )

    # -----------------------------------------
    # OVERALL ASSESSMENT
    # -----------------------------------------

    st.markdown(
        '<div class="result-section-title">FINAL ASSESSMENT</div>',
        unsafe_allow_html=True
    )

    verdict = result.get("verdict") or "Unverified"
    verdict = html.escape(str(verdict))

    st.markdown(
        f"""
        <div class="result-card">
            <div class="result-label">OVERALL VERDICT</div>
            <div class="result-value">{verdict}</div>
            <div class="result-description">
                This assessment reflects the information returned
                by the connected analysis modules.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Confidence
    confidence = result.get("confidence")

    if confidence is not None:
        try:
            confidence_value = float(confidence)

            if 0 <= confidence_value <= 1:
                confidence_value *= 100

            if 0 <= confidence_value <= 100:
                st.metric(
                    "Assessment Confidence",
                    f"{confidence_value:.1f}%"
                )
                st.progress(confidence_value / 100)
            else:
                st.warning("Confidence value is outside the valid range.")

        except (TypeError, ValueError):
            st.warning("Confidence value could not be displayed.")

    # -----------------------------------------
    # WRITING STYLE ANALYSIS
    # -----------------------------------------

    st.markdown(
        '<div class="result-section-title">'
        '01 | Writing Style Analysis</div>',
        unsafe_allow_html=True
    )

    st.caption("Examine the linguistic patterns identified in the article.")

    style = result.get("style_assessment") or {}

    if not isinstance(style, dict):
        style = {}

    col1, col2 = st.columns(2)

    with col1:
        style_label = html.escape(
            str(style.get("style_label") or "Not available")
        )

        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-label">STYLE CLASSIFICATION</div>
                <div class="result-value">{style_label}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        probability = style.get("fake_probability")

        if probability is not None:
            try:
                probability_value = float(probability)

                if 0 <= probability_value <= 1:
                    probability_value *= 100

                if 0 <= probability_value <= 100:
                    st.markdown(
                        f"""
                        <div class="result-card">
                            <div class="result-label">
                                STYLE-BASED FAKE PROBABILITY
                            </div>
                            <div class="result-value">
                                {probability_value:.1f}%
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    st.progress(probability_value / 100)
                else:
                    st.info("Style probability is outside the valid range.")

            except (TypeError, ValueError):
                st.info("Style probability is unavailable.")
        else:
            st.markdown(
                """
                <div class="result-card">
                    <div class="result-label">
                        STYLE-BASED FAKE PROBABILITY
                    </div>
                    <div class="result-value">Not available</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.info(
        "A suspicious writing style or high model probability "
        "does not prove that an article is factually false."
    )

    # -----------------------------------------
    # FACT CHECKING / EVIDENCE EXAMINATION
    # -----------------------------------------

    st.markdown(
        '<div class="result-section-title">'
        '02 | Evidence Examination</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Review the evidence and sources returned by fact-checking."
    )

    fact_check = result.get("fact_check") or {}

    if not isinstance(fact_check, dict):
        fact_check = {}

    status = fact_check.get("status", "Unverified")

    allowed_statuses = {
        "verified": "Verified",
        "unverified": "Unverified",
        "false": "False",
        "true": "True",
        "partially verified": "Partially Verified",
        "inconclusive": "Inconclusive"
    }

    status_text = str(status).strip().lower()

    if status_text not in allowed_statuses:
        status_text = "unverified"

    st.markdown(
        f"""
        <div class="result-card">
            <div class="result-label">EVIDENCE STATUS</div>
            <div class="result-value">
                {allowed_statuses[status_text]}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Supporting evidence
    st.markdown("**Supporting Evidence**")

    evidence = fact_check.get("evidence") or []

    if isinstance(evidence, list) and evidence:
        for item in evidence:
            st.write(f"- {item}")
    else:
        st.caption("No reliable supporting evidence has been connected yet.")

    # Sources
    st.markdown("**Sources**")

    sources = fact_check.get("sources") or []

    if isinstance(sources, list) and sources:
        for source in sources:
            st.write(f"- {source}")
    else:
        st.caption("No sources have been provided.")

    # -----------------------------------------
    # EXPLANATION
    # -----------------------------------------

    st.markdown(
        '<div class="result-section-title">'
        '03 | Explanation</div>',
        unsafe_allow_html=True
    )

    explanation = result.get("explanation")

    if explanation:
        st.write(explanation)
    else:
        st.info(
            "No explanation has been provided by the analysis modules yet."
        )

    # -----------------------------------------
    # FOOTER
    # -----------------------------------------

    st.divider()

    st.caption(
        "TruthLens AI | Think critically. Verify responsibly."
    )