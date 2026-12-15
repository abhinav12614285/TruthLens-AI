import streamlit as st


def display_results(result):
    """
    Display the combined TruthLens AI analysis.

    Expected structure:
    {
        "verdict": "...",
        "style_assessment": {...},
        "fact_check": {...},
        "explanation": "..."
    }
    """

    st.divider()
    st.header("Analysis Results")

    verdict = result.get("verdict", "Inconclusive")

    st.subheader("Overall Assessment")
    st.info(f"Assessment: {verdict}")

    # Writing style analysis
    style = result.get("style_assessment", {})

    st.subheader("Writing Style Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Style Classification",
            style.get("style_label", "Not available")
        )

    with col2:
        probability = style.get("fake_probability")

        if probability is not None:
            st.metric(
                "Model Fake Probability",
                f"{float(probability) * 100:.1f}%"
            )
        else:
            st.metric("Model Fake Probability", "Not available")

    st.caption(
        "This probability represents the model's style-based assessment, "
        "not proof that the article is factually false."
    )

    # Fact checking
    fact_check = result.get("fact_check", {})

    st.subheader("Fact-Checking Results")

    status = fact_check.get("status", "unverified")
    st.write(f"**Status:** {status.title()}")

    evidence = fact_check.get("evidence", [])

    if evidence:
        st.write("**Evidence:**")

        for item in evidence:
            st.write(f"- {item}")

    sources = fact_check.get("sources", [])

    if sources:
        st.write("**Sources:**")

        for source in sources:
            st.write(f"- {source}")

    # Explanation
    st.subheader("Explanation")

    st.write(
        result.get(
            "explanation",
            "No explanation is available."
        )
    )