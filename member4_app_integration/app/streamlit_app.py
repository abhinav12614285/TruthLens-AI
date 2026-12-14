from __future__ import annotations

import sys
from html import escape
from pathlib import Path
from urllib.parse import urlparse

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from member4_app_integration.src.pipeline import analyze
from member4_app_integration.src.verdict import (
    LABEL_LIKELY_FALSE,
    LABEL_LIKELY_TRUE,
    LABEL_UNVERIFIED,
    LABEL_UNVERIFIED_STYLE,
)


def render_html(body: str) -> None:
    st.markdown(body, unsafe_allow_html=True)


st.set_page_config(
    page_title="TruthLens AI",
    page_icon="TL",
    layout="wide",
    initial_sidebar_state="collapsed",
)

render_html(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: "Inter", sans-serif; }
    .stApp { background: #ffffff; color: #111111; }
    .block-container { max-width: 1180px; padding-top: 1.25rem; padding-bottom: 2rem; }
    header[data-testid="stHeader"], #MainMenu, footer { visibility: hidden; }
    .brand { font-size: 1.35rem; font-weight: 800; color: #111111; }
    .brand span { color: #777777; }
    .hero { background: #f5f5f5; border: 1px solid #dddddd; border-radius: 22px; padding: 2.6rem; }
    .hero h1 { font-size: clamp(2.2rem, 5vw, 3.5rem); line-height: 1.08; margin: 0 0 1rem 0; }
    .hero h1 span { color: #777777; }
    .hero p { color: #555555; font-size: 1.05rem; line-height: 1.7; }
    .tag { display: inline-block; background: #ffffff; border: 1px solid #dddddd; border-radius: 999px; padding: 7px 14px; font-size: .8rem; font-weight: 700; margin-bottom: 1rem; }
    .hero-visual { background: #f5f5f5; border: 1px solid #dddddd; border-radius: 22px; min-height: 270px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 12px; }
    .shield { font-size: 5rem; }
    .pill { background: #ffffff; border: 1px solid #dddddd; border-radius: 999px; padding: 8px 14px; font-size: .85rem; }
    .feature-card, .source-card, .verdict-card { background: #ffffff; border: 1px solid #dddddd; border-radius: 16px; padding: 1.25rem; margin-bottom: 1rem; }
    .feature-card h3 { margin: 0 0 .5rem 0; }
    .feature-card p, .muted { color: #666666; }
    .section-heading { text-align: center; margin: 3rem 0 1.5rem; }
    .section-heading h2 { margin: .25rem 0; }
    .verdict-title { font-size: 1.8rem; font-weight: 800; margin: .4rem 0; }
    .kw { display: inline-block; background: #eeeeee; border-radius: 999px; padding: 5px 10px; margin: 3px; font-size: .85rem; }
    .stButton > button { border-radius: 9px; min-height: 2.8rem; font-weight: 700; }
    .stTextArea textarea, .stTextInput input { border-radius: 9px; }
    </style>
    """
)

SAMPLES = {
    "Sensational forward": (
        "",
        "SHOCKING: Secret documents reveal that microchip vaccines are a hoax invented "
        "to control the public. Share this before they delete it.",
    ),
    "Measured news style": (
        "",
        "Health officials reported 40 new cases of seasonal influenza this week, "
        "according to a briefing held on Monday. Researchers said the figures match earlier projections.",
    ),
    "Well-known false claim": (
        "",
        "The COVID-19 vaccines contain microchips that governments use to track people worldwide.",
    ),
}

if "page" not in st.session_state:
    st.session_state.page = "Home"
if "article_text" not in st.session_state:
    st.session_state.article_text = ""
if "news_url" not in st.session_state:
    st.session_state.news_url = ""


def go_to(page: str) -> None:
    st.session_state.page = page
    st.rerun()


def load_sample() -> None:
    choice = st.session_state.get("sample_choice", "Select a sample...")
    if choice in SAMPLES:
        url, text = SAMPLES[choice]
        st.session_state.news_url = url
        st.session_state.article_text = text


nav_left, nav_right = st.columns([2, 5])
with nav_left:
    render_html('<div class="brand">TruthLens <span>AI</span></div>')
with nav_right:
    nav1, nav2, nav3, nav4 = st.columns(4)
    with nav1:
        if st.button("Home", use_container_width=True):
            go_to("Home")
    with nav2:
        if st.button("Features", use_container_width=True):
            go_to("Features")
    with nav3:
        if st.button("How It Works", use_container_width=True):
            go_to("How It Works")
    with nav4:
        if st.button("Try It Now", type="primary", use_container_width=True):
            go_to("Try It")

st.divider()

if st.session_state.page == "Home":
    left, right = st.columns([1.2, 0.8], gap="large")
    with left:
        render_html(
            """
            <div class="hero">
                <div class="tag">AI-POWERED FAKE NEWS DETECTION</div>
                <h1>Guard the truth in <span>an era of misinformation.</span></h1>
                <p>TruthLens AI combines writing-style analysis with fact-checking evidence
                to help you separate facts from fiction.</p>
            </div>
            """
        )
        st.write("")
        a, b = st.columns(2)
        with a:
            if st.button("Try It Now", type="primary", use_container_width=True):
                go_to("Try It")
        with b:
            if st.button("Explore Features", use_container_width=True):
                go_to("Features")

    with right:
        render_html(
            """
            <div class="hero-visual">
                <div class="shield">&#128737;</div>
                <div class="pill">Verified content</div>
                <div class="pill">Questionable content</div>
                <div class="pill">Potential misinformation</div>
            </div>
            """
        )

    render_html(
        """
        <div class="section-heading">
            <small>OUR FEATURES</small>
            <h2>Technology to combat misinformation</h2>
        </div>
        """
    )
    features = [
        ("01", "AI-Powered Detection", "Analyzes writing patterns and suspicious language."),
        ("02", "Fast Analysis", "Provides a quick style and evidence assessment."),
        ("03", "Evidence Checking", "Looks for supporting or contradicting fact checks."),
        ("04", "Transparent Results", "Displays the verdict, score, reasons and sources."),
    ]
    cols = st.columns(4)
    for col, (number, title, description) in zip(cols, features):
        with col:
            render_html(
                f"""
                <div class="feature-card">
                    <div class="tag">{number}</div>
                    <h3>{escape(title)}</h3>
                    <p>{escape(description)}</p>
                </div>
                """
            )

elif st.session_state.page == "Features":
    st.title("Powerful tools. Clearer information.")
    features = [
        ("01", "Style Reader", "Examines sensational wording and writing-style signals."),
        ("02", "Receipt Checker", "Checks whether relevant fact-check evidence is available."),
        ("03", "Risk Score", "Displays the model's estimated style-risk score."),
        ("04", "Transparent Verdict", "Explains why the result was produced."),
    ]
    for number, title, description in features:
        render_html(
            f"""
            <div class="feature-card">
                <div class="tag">{number}</div>
                <h3>{escape(title)}</h3>
                <p>{escape(description)}</p>
            </div>
            """
        )
    if st.button("Try the detector", type="primary"):
        go_to("Try It")

elif st.session_state.page == "How It Works":
    st.title("How TruthLens AI works")
    steps = [
        ("01", "Submit content", "Paste an English claim, article or news link."),
        ("02", "Style Reader", "The model examines writing-style signals."),
        ("03", "Receipt Checker", "The app looks for relevant evidence."),
        ("04", "Review the result", "Read the verdict, score, reasons and sources."),
    ]
    for number, title, description in steps:
        render_html(
            f"""
            <div class="feature-card">
                <div class="tag">{number}</div>
                <h3>{escape(title)}</h3>
                <p>{escape(description)}</p>
            </div>
            """
        )
    st.warning(
        "This is a prototype. A style score is not proof that a claim is false."
    )
    if st.button("Check a claim", type="primary"):
        go_to("Try It")

elif st.session_state.page == "Try It":
    st.title("TruthLens AI Detector")
    st.caption("Analyze a claim or article and review the available evidence.")

    left, right = st.columns([1.35, 0.85], gap="large")
    with left:
        st.subheader("Submit your content")
        url = st.text_input(
            "News link (optional)",
            key="news_url",
            placeholder="https://example.com/news-article",
        )
        text = st.text_area(
            "Article or claim",
            key="article_text",
            height=230,
            placeholder="Paste a headline, WhatsApp forward or article here...",
        )
        run = st.button(
            "Analyze with TruthLens AI",
            type="primary",
            use_container_width=True,
        )

    with right:
        st.subheader("Try a sample")
        st.selectbox(
            "Choose an example",
            ["Select a sample..."] + list(SAMPLES.keys()),
            key="sample_choice",
        )
        st.button(
            "Load sample",
            on_click=load_sample,
            use_container_width=True,
        )
        render_html(
            """
            <div class="feature-card">
                <h3>How to get started</h3>
                <p>1. Paste a claim or article.</p>
                <p>2. Optionally add a news link.</p>
                <p>3. Click Analyze.</p>
                <p>4. Review the verdict and evidence.</p>
            </div>
            """
        )

    if run:
        if not (text or "").strip() and not (url or "").strip():
            st.warning("Please enter an article, claim or news link.")
        else:
            with st.spinner("Running the style reader and receipt checker..."):
                try:
                    result = analyze(text=text, url=url)
                except Exception as exc:
                    st.error("The analysis could not be completed.")
                    st.exception(exc)
                else:
                    label = str(result["label"])
                    score = max(0.0, min(1.0, float(result["score"])))

                    styles = {
                        LABEL_LIKELY_TRUE: ("#eeeeee", "#111111", "SUPPORTED"),
                        LABEL_LIKELY_FALSE: ("#222222", "#ffffff", "CONTRADICTED"),
                        LABEL_UNVERIFIED_STYLE: ("#e5e5e5", "#222222", "STYLE WARNING"),
                        LABEL_UNVERIFIED: ("#f5f5f5", "#222222", "UNVERIFIED"),
                    }
                    background, foreground, status = styles.get(
                        label, ("#f5f5f5", "#222222", "UNVERIFIED")
                    )

                    st.divider()
                    st.subheader("Analysis results")
                    render_html(
                        f"""
                        <div class="verdict-card" style="background:{background};border-color:#dddddd;">
                            <div style="color:{foreground};font-weight:700;">{status}</div>
                            <div class="verdict-title" style="color:{foreground};">
                                {escape(label)}
                            </div>
                            <div style="color:{foreground};">TruthLens AI analysis result</div>
                        </div>
                        """
                    )

                    st.subheader("Style risk score")
                    st.progress(score)
                    st.caption(
                        f"{score:.2f} / 1.00 - This is a style-model score, "
                        "not proof that the claim is false."
                    )

                    reasons_column, sources_column = st.columns(2, gap="large")
                    with reasons_column:
                        st.subheader("Why this verdict")
                        reasons = result.get("reasons") or []
                        if reasons:
                            for reason in reasons:
                                st.write(f"- {escape(str(reason))}")
                        else:
                            st.write("No additional explanation was returned.")

                        words = result.get("key_words") or []
                        if words:
                            st.subheader("Style trigger words")
                            safe_words = " ".join(
                                f'<span class="kw">{escape(str(word))}</span>'
                                for word in words
                            )
                            render_html(safe_words)

                    with sources_column:
                        st.subheader("Sources you can open")
                        valid_sources = 0
                        for item in result.get("sources") or []:
                            source_url = str(item.get("url") or "")
                            parsed = urlparse(source_url)
                            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                                continue

                            valid_sources += 1
                            publisher = escape(str(item.get("publisher") or "Fact check"))
                            title = escape(str(item.get("title") or source_url))
                            safe_url = escape(source_url, quote=True)
                            rating = escape(str(item.get("rating") or "")).strip()
                            render_html(
                                f"""
                                <div class="source-card">
                                    <b>{publisher}</b>
                                    {f'<div class="muted">{rating}</div>' if rating else ''}
                                    <a href="{safe_url}" target="_blank" rel="noopener noreferrer">
                                        {title}
                                    </a>
                                </div>
                                """
                            )

                        if valid_sources == 0:
                            st.info(
                                "No clickable fact-check receipts were returned. "
                                "The result remains Unverified when evidence is missing."
                            )

                    with st.expander("View submitted content and extraction details"):
                        preview = result.get("input_preview") or ""
                        if preview:
                            st.write(preview)
                        extraction = result.get("extraction") or {}
                        if extraction.get("url"):
                            st.caption(f"Extracted URL: {extraction['url']}")
                        if extraction.get("error"):
                            st.warning(extraction["error"])

render_html(
    """
    <div style="text-align:center;padding:2rem 1rem 0;color:#777777;">
        <b style="color:#111111;">TruthLens AI</b>
        <p>Think before you share. Verify before you believe.</p>
        <small>AI-powered misinformation detection | Academic prototype</small>
    </div>
    """
)
