"""TruthLens AI — Methodology and integration pipeline page."""

from __future__ import annotations

import streamlit as st

st.title("How TruthLens AI works", icon=":material/account_tree:", anchor=False)
st.caption(
    "A transparent pipeline where writing-style analysis and evidence retrieval stay strictly decoupled."
)

# --------------------------------------------------
# ARCHITECTURE FLOW DIAGRAM
# --------------------------------------------------
with st.container(border=True):
    st.subheader("Verification pipeline", anchor=False)
    st.caption("Data flow defined by the TruthLens AI integration contract.")
    st.mermaid_chart(
        """
        flowchart LR
            A["Article text or URL"] --> B["FastAPI validation"]
            B --> C["Member 2: ML style model"]
            B --> D["Member 3: Fact check"]
            C --> E["Combined assessment"]
            D --> E
            E --> F["Supported / Contradicted / Unverified"]
        """,
        alt="Verification pipeline diagram showing text or URL input flowing through FastAPI validation into parallel ML style analysis and fact-checking modules before producing a combined verdict.",
        width="stretch",
    )

st.space("small")

# --------------------------------------------------
# FOUR PIPELINE STEPS
# --------------------------------------------------
steps = [
    (
        "01",
        ":material/article:",
        "Submit text or URL",
        "FastAPI validates non-empty text (up to 50,000 characters) or a valid HTTP/HTTPS URL before dispatching downstream modules.",
    ),
    (
        "02",
        ":material/analytics:",
        "ML writing-style signal",
        "Member 2's model outputs a style label and `fake_probability`, measuring linguistic cues rather than factual truth.",
    ),
    (
        "03",
        ":material/search:",
        "Claim & evidence retrieval",
        "Member 3 extracts verifiable claims, searches reference sources, and classifies evidence as `supported`, `contradicted`, or `unverified`.",
    ),
    (
        "04",
        ":material/fact_check:",
        "Combined dossier",
        "Member 4 merges both assessments into a structured report with preserved source links and a clear uncertainty explanation.",
    ),
]

with st.grid(2, gap="medium"):
    for number, icon, title, desc in steps:
        with st.container(border=True, height="stretch"):
            st.caption(f"Step {number}")
            st.markdown(f"**{icon} {title}**")
            st.markdown(desc)

st.space("small")

# --------------------------------------------------
# INTEGRATION CONTRACT SAFEGUARDS
# --------------------------------------------------
with st.container(border=True):
    st.subheader("Core integration rules", anchor=False)
    st.table(
        [
            {"Rule": "Standardized schema", "Guarantee": "Every module returns the agreed JSON contract."},
            {"Rule": "Uncertainty honesty", "Guarantee": "Missing evidence is never treated as proof of falsehood."},
            {"Rule": "Decoupled style score", "Guarantee": "Suspicious writing style cannot independently force a False verdict."},
            {"Rule": "Graceful degradation", "Guarantee": "Modules handle timeouts, invalid URLs, and pending integrations cleanly."},
            {"Rule": "Source provenance", "Guarantee": "Retrieved evidence snippets and source URLs are preserved for inspection."},
        ],
        border="horizontal",
        alt="Five TruthLens AI integration rules ensuring schema consistency, uncertainty transparency, and source provenance.",
    )
