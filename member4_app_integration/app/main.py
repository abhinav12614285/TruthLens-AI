import streamlit as st
from member4_app_integration.app.components.results import display_results

# Page configuration
st.set_page_config(
    page_title="TruthLens AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background-color: #0e0e0e;
        color: #ffffff;
    }

    [data-testid="stSidebar"] {
        background-color: #171717;
    }

    .main-title {
        font-size: 42px;
        font-weight: 700;
        color: white;
        margin-bottom: 0;
    }

    .subtitle {
        color: #a3a3a3;
        font-size: 16px;
    }

    .stButton button {
        background-color: white;
        color: black;
        border-radius: 8px;
        font-weight: 600;
        border: none;
    }

    .stButton button:hover {
        background-color: #d4d4d4;
        color: black;
    }

    .info-card {
        background-color: #1c1c1c;
        padding: 20px;
        border: 1px solid #333333;
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("🔍 TruthLens AI")
    st.caption("Fake News & Misinformation Detector")
    st.divider()

    page = st.radio(
        "Navigation",
        ["Dashboard", "About", "How It Works"]
    )

    st.divider()
    st.caption("TruthLens AI | Project 2026")

# Dashboard
if page == "Dashboard":

    st.markdown(
        '<p class="main-title">TruthLens AI</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Understand the news. Examine the evidence. '
        'Think critically.</p>',
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("Analyze a News Article")

    input_method = st.radio(
        "Choose input method",
        ["Paste News Text", "Enter Article URL"],
        horizontal=True
    )

    if input_method == "Paste News Text":
        news_input = st.text_area(
            "News content",
            placeholder="Paste the news article you want to analyze...",
            height=220
        )
    else:
        news_input = st.text_input(
            "Article URL",
            placeholder="https://example.com/news-article"
        )

    if st.button("Analyze News", use_container_width=True):
      if not news_input.strip():
        st.warning("Please enter news text or an article URL.")
    else:
        st.success("Input received successfully!")

        st.info(
            "The analysis engine is not connected yet. "
            "Results will appear here after integration."
        )
    st.divider()

    st.subheader("What TruthLens AI Provides")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="info-card">
            <h3>01 | Style Analysis</h3>
            <p>Examines writing patterns and linguistic signals.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="info-card">
            <h3>02 | Fact Checking</h3>
            <p>Examines claims against available supporting evidence.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="info-card">
            <h3>03 | Final Assessment</h3>
            <p>Combines available analysis into an understandable report.</p>
        </div>
        """, unsafe_allow_html=True)

# About page
elif page == "About":
    st.title("About TruthLens AI")
    st.write(
        "TruthLens AI is a project designed to help users examine "
        "news articles through writing-style analysis and fact-checking."
    )

# How It Works page
elif page == "How It Works":
    st.title("How It Works")
    st.write("1. Submit a news article or URL.")
    st.write("2. Examine writing-style patterns.")
    st.write("3. Check claims against available evidence.")
    st.write("4. Display an explainable assessment.")