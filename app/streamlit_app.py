from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

from src.pipeline import analyze
from src.verdict import (
    LABEL_LIKELY_FALSE,
    LABEL_LIKELY_TRUE,
    LABEL_UNVERIFIED,
    LABEL_UNVERIFIED_STYLE,
)

st.set_page_config(
    page_title="ClaimCheck — Fake News Detector",
    page_icon="📰",
    layout="wide",
)

VERDICT_COLORS = {
    LABEL_LIKELY_FALSE: ("#7f1d1d", "#fee2e2"),
    LABEL_LIKELY_TRUE: ("#14532d", "#dcfce7"),
    LABEL_UNVERIFIED_STYLE: ("#9a3412", "#ffedd5"),
    LABEL_UNVERIFIED: ("#1e3a5f", "#e0f2fe"),
}

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Source+Sans+3:wght@400;600;700&display=swap');
      html, body, [class*="css"]  { font-family: "Source Sans 3", sans-serif; }
      .hero-title { font-family: Fraunces, Georgia, serif; font-size: 2.4rem; line-height: 1.15; margin-bottom: 0.2rem; }
      .hero-sub { color: #475569; font-size: 1.05rem; max-width: 46rem; }
      .verdict-card { border-radius: 18px; padding: 1.2rem 1.4rem; border: 1px solid rgba(15,23,42,0.08); }
      .verdict-label { font-family: Fraunces, Georgia, serif; font-size: 1.85rem; margin: 0; }
      .muted { color: #64748b; }
      .kw { display: inline-block; background: #f1f5f9; border-radius: 999px; padding: 0.15rem 0.7rem; margin: 0.15rem; font-size: 0.9rem; }
      .source-card { padding: 0.8rem 1rem; border: 1px solid #e2e8f0; border-radius: 12px; margin-bottom: 0.6rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def score_bar(score: float) -> str:
    pct = max(0, min(100, int(round(score * 100))))
    return f"""
    <div style="margin:0.6rem 0 0.2rem 0;">
      <div style="display:flex;justify-content:space-between;font-size:0.9rem;">
        <span>Style risk score</span><span><b>{score:.2f}</b> / 1.00</span>
      </div>
      <div style="height:10px;background:#e2e8f0;border-radius:999px;overflow:hidden;">
        <div style="width:{pct}%;height:10px;background:#b45309;"></div>
      </div>
    </div>
    """


with st.sidebar:
    st.markdown("### How ClaimCheck works")
    st.write(
        "Paste an English article, a short claim, or a news link. "
        "Two checks run together:"
    )
    st.markdown(
        """
        1. **Style Reader** — looks for sensational writing  
        2. **Receipt Checker** — looks up trusted fact-checks  
        """
    )
    st.info(
        "Honesty rule: if solid evidence is missing, the verdict is **Unverified**. "
        "The app will not guess Real or Fake."
    )
    st.caption("Prototype for a 2-week team project. English text only.")

st.markdown('<p class="hero-title">Is this actually true?</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-sub">ClaimCheck is a fact-checking assistant for everyday forwards and headlines. '
    "It combines writing-style clues with live fact-check receipts, and it says Unverified instead of guessing.</p>",
    unsafe_allow_html=True,
)

left, right = st.columns([1.15, 1])
with left:
    url = st.text_input("News link (optional)", placeholder="https://...")
    text = st.text_area(
        "Article or claim",
        height=220,
        placeholder="Paste a headline, WhatsApp forward, or full article in English…",
    )
    run = st.button("Check this claim", type="primary", use_container_width=True)

with right:
    st.markdown("**Try a sample**")
    samples = {
        "Sensational forward": (
            "",
            "SHOCKING: Secret documents reveal that microchip vaccines are a hoax invented to control the public. Share this before they delete it.",
        ),
        "Measured news style": (
            "",
            "Health officials reported 40 new cases of seasonal influenza this week, according to a briefing held on Monday. Researchers said the figures match earlier projections.",
        ),
        "Well-known false claim": (
            "",
            "The COVID-19 vaccines contain microchips that governments use to track people worldwide.",
        ),
    }
    choice = st.selectbox("Examples", ["—"] + list(samples))
    if choice != "—":
        url, text = samples[choice]
        st.caption("Sample loaded. Click **Check this claim**.")

if run:
    if not (text or "").strip() and not (url or "").strip():
        st.warning("Paste some English text or a web link first.")
    else:
        with st.spinner("Running the style reader and receipt checker…"):
            result = analyze(text=text, url=url)

        label = result["label"]
        fg, bg = VERDICT_COLORS.get(label, ("#0f172a", "#f8fafc"))
        st.markdown(
            f"""
            <div class="verdict-card" style="background:{bg};color:{fg};">
              <p class="muted" style="margin:0;">Verdict</p>
              <p class="verdict-label">{label}</p>
              {score_bar(float(result["score"]))}
            </div>
            """,
            unsafe_allow_html=True,
        )

        r1, r2 = st.columns(2)
        with r1:
            st.subheader("Why this verdict")
            for reason in result.get("reasons") or []:
                st.write(f"- {reason}")
            words = result.get("key_words") or []
            if words:
                st.markdown(
                    "Trigger words: "
                    + " ".join(f'<span class="kw">{w}</span>' for w in words),
                    unsafe_allow_html=True,
                )
        with r2:
            st.subheader("Sources you can open")
            sources = result.get("sources") or []
            if not sources:
                st.write("No clickable fact-check receipts yet. That is why the app stays honest with Unverified.")
            for item in sources:
                rating = f" · {item['rating']}" if item.get("rating") else ""
                publisher = item.get("publisher") or "Fact check"
                st.markdown(
                    f"""
                    <div class="source-card">
                      <div><b>{publisher}</b>{rating}</div>
                      <a href="{item.get("url")}" target="_blank">{item.get("title") or item.get("url")}</a>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with st.expander("What was checked"):
            preview = result.get("input_preview") or ""
            if preview:
                st.write(preview)
            extraction = result.get("extraction") or {}
            if extraction.get("url"):
                st.caption(f"From URL: {extraction.get('url')}")
            if extraction.get("error"):
                st.warning(extraction["error"])
