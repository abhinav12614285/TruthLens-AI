import textwrap
import requests
import streamlit as st
from member4_app_integration.app.components.results import display_results


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="TruthLens AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #f5f7fb !important;
    color: #17243a !important;
}

[data-testid="stSidebar"] {
    background-color: #eaf0f8 !important;
}

[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {
    color: #334155;
}

header[data-testid="stHeader"] {
    background: transparent;
}

#MainMenu, footer {
    visibility: hidden;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: #141720;
}

/* Main headings */

.hero-title {
    font-size: clamp(42px, 5vw, 68px);
    line-height: 1.08;
    font-weight: 800;
    letter-spacing: -2px;
    color: #ffffff;
}

.hero-highlight {
    color: #77aaff;
}

.hero-description {
    font-size: 17px;
    line-height: 1.8;
    color: #b6bdcc;
    max-width: 540px;
}

/* Landing page panels */

.hero-left {
    background: linear-gradient(145deg, #11141e, #080a10);
    border: 1px solid #252a38;
    border-radius: 22px;
    padding: 42px 34px;
    min-height: 510px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.hero-right {
    background: linear-gradient(145deg, #eaf2ff, #cbdfff);
    border-radius: 22px;
    padding: 28px;
    min-height: 510px;
    color: #17233b;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

/* Dashboard preview */

.preview-card {
    background: white;
    border-radius: 16px;
    padding: 24px;
    color: #17233b;
    box-shadow: 0 15px 40px rgba(35, 65, 110, 0.12);
}

.preview-label {
    font-size: 12px;
    font-weight: 700;
    color: #6880a5;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.preview-heading {
    font-size: 24px;
    font-weight: 800;
    color: #17233b;
}

.preview-row {
    padding: 13px;
    margin-top: 12px;
    border-radius: 10px;
    background: #f2f6fd;
    display: flex;
    justify-content: space-between;
    color: #273c5e;
    font-size: 14px;
}

/* Feature cards */

.feature-card {
    background: #151923;
    border: 1px solid #292f3d;
    border-radius: 16px;
    padding: 24px;
    min-height: 180px;
    transition: 0.25s ease;
}

.feature-card:hover {
    transform: translateY(-5px);
    border-color: #649cff;
}

.feature-icon {
    font-size: 28px;
    margin-bottom: 12px;
}

.feature-title {
    font-size: 19px;
    font-weight: 700;
    color: white;
}

.feature-description {
    font-size: 14px;
    line-height: 1.7;
    color: #aeb7c8;
}

/* Buttons */

.stButton > button {
    background: #3978f6;
    color: white;
    border: 1px solid #3978f6;
    border-radius: 9px;
    padding: 12px 24px;
    font-weight: 700;
    transition: 0.2s ease;
}

.stButton > button:hover {
    background: #205edb;
    border-color: #205edb;
    color: white;
    transform: translateY(-2px);
}

/* Inputs */

.stTextArea textarea, .stTextInput input {
    background: #171c27 !important;
    color: white !important;
    border: 1px solid #343d50 !important;
    border-radius: 10px !important;
}

div[data-baseweb="tab-list"] {
    gap: 12px;
}
/* PREMIUM LANDING PAGE UPGRADE */

.hero-left {
    background:
        radial-gradient(ellipse at 10% 10%, rgba(53, 112, 230, 0.17), transparent 45%),
        linear-gradient(145deg, #151b29 0%, #090c14 75%);
    border: 1px solid rgba(132, 166, 230, 0.17);
    border-radius: 24px;
    padding: 48px 38px;
    min-height: 535px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: 0 25px 70px rgba(0,0,0,0.22);
}

.hero-right {
    background:
        radial-gradient(circle at 90% 90%, rgba(79, 137, 255, 0.22), transparent 40%),
        linear-gradient(145deg, #edf4ff, #d7e6ff);
    border: 1px solid rgba(255,255,255,0.65);
    border-radius: 24px;
    padding: 32px;
    min-height: 535px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: 0 25px 70px rgba(0,0,0,0.16);
}

.hero-title {
    font-size: clamp(46px, 5vw, 72px);
    line-height: 1.04;
    letter-spacing: -2.8px;
    font-weight: 800;
}

.hero-highlight {
    background: linear-gradient(90deg, #77aaff, #4b82ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-description {
    color: #b7c2d5;
    font-size: 16px;
    line-height: 1.9;
    max-width: 500px;
}

.preview-card {
    background: rgba(255,255,255,0.94);
    border: 1px solid white;
    border-radius: 19px;
    padding: 25px;
    box-shadow: 0 20px 50px rgba(40,70,120,0.13);
}

.preview-row {
    padding: 15px;
    margin-top: 12px;
    border: 1px solid #e5ecf7;
    border-radius: 12px;
    background: #f7f9fd;
    transition: 0.25s ease;
}

.preview-row:hover {
    transform: translateX(5px);
    background: #edf3ff;
}

.feature-card {
    background: linear-gradient(145deg, #191f2d, #11151e);
    border: 1px solid #293348;
    border-radius: 18px;
    padding: 27px;
    min-height: 195px;
    transition: all 0.3s ease;
}

.feature-card:hover {
    transform: translateY(-7px);
    border-color: #548cff;
    box-shadow: 0 15px 35px rgba(40, 100, 220, 0.12);
}

.stButton > button {
    background: linear-gradient(100deg, #3478f6, #526eff);
    border: none;
    border-radius: 11px;
    padding: 14px 25px;
    font-weight: 700;
    box-shadow: 0 8px 24px rgba(55, 112, 245, 0.23);
    transition: all 0.25s ease;
}

.stButton > button:hover {
    background: linear-gradient(100deg, #2564df, #405ce9);
    box-shadow: 0 12px 30px rgba(55, 112, 245, 0.35);
    transform: translateY(-2px);
}
/* PREMIUM DASHBOARD */

.dashboard-heading {
    font-size: 42px;
    font-weight: 800;
    letter-spacing: -1.5px;
    color: white;
}

.dashboard-subtitle {
    color: #aab6ca;
    font-size: 15px;
    line-height: 1.7;
}

.dashboard-panel {
    background: linear-gradient(145deg, #171e2d, #10141e);
    border: 1px solid #2a3549;
    border-radius: 20px;
    padding: 26px;
}

.dashboard-step {
    background: linear-gradient(145deg, #171e2d, #111620);
    border: 1px solid #2a3549;
    border-radius: 16px;
    padding: 22px;
    min-height: 175px;
    transition: 0.25s ease;
}

.dashboard-step:hover {
    transform: translateY(-5px);
    border-color: #548cff;
}

.dashboard-number {
    color: #79aaff;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1.5px;
}

.dashboard-step-title {
    color: white;
    font-size: 17px;
    font-weight: 700;
    margin-top: 12px;
}

.dashboard-step-description {
    color: #aab6ca;
    font-size: 13px;
    line-height: 1.7;
    margin-top: 9px;
}

div[data-testid="stTextArea"] label,
div[data-testid="stTextInput"] label {
    color: #dce5f5;
    font-weight: 600;
}

div[data-testid="stRadio"] label {
    color: #dce5f5;
}
/* TRUTHLENS AI — REFINED LIGHT THEME */

.stApp {
    background: #f4f6fa !important;
    color: #172033 !important;
}

.block-container {
    max-width: 1380px;
}

[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #e5e9f0;
}

[data-testid="stSidebar"] * {
    color: #263449;
}

/* Main headings */

.dashboard-heading {
    color: #172033 !important;
    font-weight: 800;
}

.dashboard-subtitle {
    color: #64748b !important;
}

/* Landing page */

.hero-left {
    background: #17243a !important;
    border: 1px solid #253752;
    box-shadow: 0 8px 25px rgba(25, 45, 75, 0.08);
}

.hero-right {
    background: #eaf0f8 !important;
    border: 1px solid #dce4ef;
    box-shadow: none;
}

/* Feature cards */

.feature-card,
.dashboard-step {
    background: #ffffff !important;
    border: 1px solid #e4e9f1 !important;
    border-radius: 14px;
    box-shadow: 0 3px 12px rgba(20, 35, 60, 0.035);
    transition: border-color 0.2s ease,
                transform 0.2s ease;
}

.feature-card:hover,
.dashboard-step:hover {
    transform: translateY(-3px);
    border-color: #9bb9e8 !important;
    box-shadow: 0 7px 20px rgba(20, 35, 60, 0.06);
}

.feature-title,
.dashboard-step-title {
    color: #17243a !important;
}

.feature-description,
.dashboard-step-description {
    color: #66758b !important;
}

/* Dashboard */

.dashboard-panel {
    background: #ffffff !important;
    border: 1px solid #e4e9f1 !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff;
    border-color: #e3e8f0;
    border-radius: 14px;
}

/* Inputs */

.stTextArea textarea,
.stTextInput input {
    background: #ffffff !important;
    color: #172033 !important;
    border: 1px solid #d8e0eb !important;
    border-radius: 9px !important;
}

.stTextArea textarea:focus,
.stTextInput input:focus {
    border-color: #7298d5 !important;
    box-shadow: 0 0 0 2px rgba(75, 125, 205, 0.10);
}

/* Buttons */

.stButton > button {
    background: #315f9f;
    color: #ffffff;
    border: 1px solid #315f9f;
    border-radius: 9px;
    box-shadow: none;
}

.stButton > button:hover {
    background: #264e86;
    border-color: #264e86;
}

/* Less visual noise */

hr {
    border-color: #e2e7ef !important;
}
/* TEXT VISIBILITY FIX — LIGHT THEME */

/* General application text */
.stApp {
    color: #263449 !important;
}

.stApp p,
.stApp label,
.stApp .stMarkdown,
.stApp .stCaption,
.stApp [data-testid="stCaptionContainer"] {
    color: #40516a;
}

/* Headings */
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4 {
    color: #17243a;
}

/* Dashboard text */
.dashboard-heading {
    color: #17243a !important;
}

.dashboard-subtitle {
    color: #64748b !important;
}

.dashboard-number {
    color: #315f9f !important;
}

.dashboard-step-title,
.feature-title {
    color: #17243a !important;
}

.dashboard-step-description,
.feature-description {
    color: #64748b !important;
}

/* Keep dark landing hero text white */
.hero-left,
.hero-left .hero-title,
.hero-left .hero-description {
    color: #ffffff !important;
}

.hero-left .hero-highlight {
    color: #77aaff !important;
}

/* Keep light preview text dark */
.hero-right {
    color: #17243a !important;
}

/* Sidebar */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2 {
    color: #263449 !important;
}

/* Radio buttons and input labels */
.stRadio label,
.stTextArea label,
.stTextInput label {
    color: #263449 !important;
}

/* Input text */
.stTextArea textarea,
.stTextInput input {
    color: #17243a !important;
}

/* Placeholder text */
.stTextArea textarea::placeholder,
.stTextInput input::placeholder {
    color: #8491a5 !important;
}
/* Dark TruthLens AI heading */

.main-title,
.dashboard-heading,
.hero-title {
    color: #17243a !important;
}

/* Brand heading */
.brand-title,
.logo-text {
    color: #17243a !important;
}

/* Keep the blue accent */
.hero-highlight {
    color: #315f9f !important;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

if "page_nav" not in st.session_state:
    st.session_state.page_nav = "Landing Page"


def go_to_dashboard():
    st.session_state.page_nav = "Dashboard"


with st.sidebar:
    st.title(" TruthLens AI")
    st.caption("Fake News & Misinformation Detector")
    st.divider()

    st.radio(
        "Navigation",
        ["Landing Page", "Dashboard", "About", "How It Works"],
        key="page_nav"
    )

    st.divider()
    st.caption("AI-powered news analysis")
    st.caption("TruthLens AI | Project 2026")


page = st.session_state.page_nav


# --------------------------------------------------
# --------------------------------------------------
# PREMIUM LANDING PAGE
# --------------------------------------------------

if page == "Landing Page":

    # Top navigation
    st.html("""
    <div style="
        display:flex;
        justify-content:space-between;
        align-items:center;
        padding:10px 5px 25px 5px;
        border-bottom:1px solid #242b3a;
        margin-bottom:28px;
    "><div style="font-size:21px;font-weight:800;color:#17243a;">
    TRUTHLENS <span style="color:#315f9f;">AI</span>
</div>

        <div style="
            color:#aebbd0;
            font-size:12px;
            letter-spacing:1.5px;
            font-weight:600;
        ">
            INTELLIGENT NEWS VERIFICATION
        </div>
    </div>
    """)

    left, right = st.columns([1, 1], gap="medium")

    # LEFT HERO PANEL
    with left:

        st.html("""
        <div class="hero-left">

            <div style="
                color:#80adff;
                font-size:11px;
                font-weight:800;
                letter-spacing:2.5px;
            ">
                THE FUTURE OF NEWS VERIFICATION
            </div>

            <div style="height:28px;"></div>

            <div class="hero-title">
                Not everything<br>
                you read is<br>
                <span class="hero-highlight">the truth.</span>
            </div>

            <div style="height:22px;"></div>

            <div class="hero-description">
                In a world full of misinformation, knowing what
                to trust matters. Analyze news, examine writing
                patterns and investigate claims with TruthLens AI.
            </div>

            <div style="height:28px;"></div>

            <div style="
                color:#8d9bb2;
                font-size:11px;
                font-weight:600;
                letter-spacing:1px;
                line-height:2.3;
            ">
                ✦ STYLE ANALYSIS &nbsp;&nbsp;
                ✦ FACT CHECKING<br>
                ✦ EXPLAINABLE RESULTS
            </div>

            <div style="height:20px;"></div>

            <div style="
                color:#65748c;
                font-size:11px;
            ">
                THINK CRITICALLY. VERIFY RESPONSIBLY.
            </div>

        </div>
        """)

        st.write("")

        st.button(
            "Get Started  →",
            key="landing_get_started",
            on_click=go_to_dashboard,
            use_container_width=True
        )

    # RIGHT PRODUCT PREVIEW
    with right:

        st.html("""
        <div class="hero-right">

            <div style="
                color:#5877a4;
                font-size:11px;
                font-weight:800;
                letter-spacing:2px;
            ">
                YOUR NEWS. UNDER THE LENS.
            </div>

            <div style="height:18px;"></div>

            <div class="preview-card">

                <div style="
                    display:flex;
                    justify-content:space-between;
                    align-items:center;
                ">
                    <div style="
                        color:#7186a8;
                        font-size:10px;
                        font-weight:800;
                        letter-spacing:1.5px;
                    ">
                        TRUTHLENS ANALYTICS
                    </div>

                    <div style="
                        background:#e8f1ff;
                        color:#3978e8;
                        padding:6px 10px;
                        border-radius:20px;
                        font-size:10px;
                        font-weight:700;
                    ">
                        AI POWERED
                    </div>
                </div>

                <div style="height:18px;"></div>

                <div style="
                    font-size:26px;
                    line-height:1.2;
                    font-weight:800;
                    color:#172744;
                    letter-spacing:-0.8px;
                ">
                    See beyond<br>the headline.
                </div>

                <p style="
                    color:#7b8ba5;
                    font-size:12px;
                    line-height:1.7;
                ">
                    A smarter way to examine the information you read.
                </p>

                <div style="
                    background:#f0f5ff;
                    border:1px solid #e2ebfa;
                    padding:15px;
                    border-radius:13px;
                    margin-top:15px;
                ">
                    <div style="
                        font-size:13px;
                        color:#233b60;
                        font-weight:700;
                    ">
                        📰 News Article
                    </div>

                    <div style="
                        font-size:11px;
                        color:#8090a9;
                        margin-top:5px;
                    ">
                        Submit news content for examination
                    </div>
                </div>

                <div class="preview-row">
                    <div style="display:flex;justify-content:space-between;">
                        <span style="font-size:12px;color:#344968;">
                            ✍️ Writing Style Analysis
                        </span>
                        <b style="color:#3978f6;">01</b>
                    </div>
                </div>

                <div class="preview-row">
                    <div style="display:flex;justify-content:space-between;">
                        <span style="font-size:12px;color:#344968;">
                            🔎 Evidence Examination
                        </span>
                        <b style="color:#3978f6;">02</b>
                    </div>
                </div>

                <div class="preview-row">
                    <div style="display:flex;justify-content:space-between;">
                        <span style="font-size:12px;color:#344968;">
                            📊 Final Assessment
                        </span>
                        <b style="color:#3978f6;">03</b>
                    </div>
                </div>

                <div style="
                    margin-top:20px;
                    padding-top:14px;
                    border-top:1px solid #e6edf7;
                    color:#8292aa;
                    font-size:10px;
                ">
                    ANALYZE &nbsp; • &nbsp; VERIFY &nbsp; • &nbsp; UNDERSTAND
                </div>

            </div>

            <div style="
                text-align:right;
                color:#6b83a8;
                font-size:11px;
                margin-top:18px;
                font-weight:600;
            ">
                INTELLIGENCE MEETS INFORMATION
            </div>

        </div>
        """)

    # FEATURE SECTION
    st.write("")
    st.write("")

    st.html("""
    <div style="margin:35px 0 20px 0;">
        <div style="
            color:#79a8ff;
            font-size:11px;
            font-weight:800;
            letter-spacing:2px;
        ">
            WHY TRUTHLENS AI?
        </div>

        <div style="
            color:white;
            font-size:29px;
            font-weight:800;
            margin-top:8px;
            letter-spacing:-0.8px;
        ">
            More than just a headline.
        </div>

        <div style="
            color:#9daabd;
            font-size:14px;
            margin-top:8px;
        ">
            Tools designed to help you understand the news better.
        </div>
    </div>
    """)

    c1, c2, c3 = st.columns(3, gap="medium")

    with c1:
        st.html("""
        <div class="feature-card">
            <div style="font-size:29px;">✍️</div>
            <div class="feature-title" style="margin-top:15px;">
                Style Analysis
            </div>
            <div class="feature-description" style="margin-top:10px;">
                Examine writing patterns and linguistic signals
                that may indicate suspicious content.
            </div>
        </div>
        """)

    with c2:
        st.html("""
        <div class="feature-card">
            <div style="font-size:29px;">🔎</div>
            <div class="feature-title" style="margin-top:15px;">
                Fact Checking
            </div>
            <div class="feature-description" style="margin-top:10px;">
                Examine news claims against available
                supporting evidence.
            </div>
        </div>
        """)

    with c3:
        st.html("""
        <div class="feature-card">
            <div style="font-size:29px;">📊</div>
            <div class="feature-title" style="margin-top:15px;">
                Clear Assessment
            </div>
            <div class="feature-description" style="margin-top:10px;">
                Present analysis in an understandable format
                to encourage critical thinking.
            </div>
        </div>
        """)

    st.write("")
    st.write("")

    st.html("""
    <div style="
        border-top:1px solid #252c3b;
        padding:25px 5px;
        display:flex;
        justify-content:space-between;
        flex-wrap:wrap;
        gap:10px;
        color:#8290a5;
        font-size:11px;
    ">
        <span>© 2026 TRUTHLENS AI</span>
        <span>THINK CRITICALLY. VERIFY RESPONSIBLY.</span>
    </div>
    """)
# --------------------------------------------------
# --------------------------------------------------
# PREMIUM DASHBOARD
# --------------------------------------------------

elif page == "Dashboard":

    # Dashboard header
    st.html("""
    <div style="
        display:flex;
        justify-content:space-between;
        align-items:center;
        flex-wrap:wrap;
        gap:12px;
        border-bottom:1px solid #252c3b;
        padding-bottom:20px;
        margin-bottom:30px;
    ">
        <div style="font-size:21px;font-weight:800;color:white;">
            🔍 TRUTHLENS <span style="color:#77aaff;">AI</span>
        </div>

        <div style="
            background:#18243a;
            color:#8db5ff;
            border:1px solid #30486d;
            border-radius:20px;
            padding:7px 13px;
            font-size:11px;
            font-weight:700;
        ">
            NEWS INTELLIGENCE DASHBOARD
        </div>
    </div>

    <div style="
        color:#79aaff;
        font-size:11px;
        font-weight:800;
        letter-spacing:2px;
    ">
        YOUR ANALYSIS WORKSPACE
    </div>

<div style="
    color:#315f9f;
    font-size:11px;
    font-weight:800;
    letter-spacing:2px;
">
    YOUR ANALYSIS WORKSPACE
</div>

<div style="
    color:#17243a;
    font-size:42px;
    font-weight:800;
    letter-spacing:-1.5px;
    margin-top:10px;
">
    Analyze the <span style="color:#315f9f;">news.</span>
</div>

<div style="
    color:#17243a;
    font-size:15px;
    line-height:1.8;
    margin-top:8px;
">
    Submit an article, examine the available evidence, and
    understand the information behind the headline.
</div>

    <div class="dashboard-subtitle">
        Submit an article, examine the available evidence,
        and understand the information behind the headline.
    </div>
    """)

    st.write("")
    st.write("")

    # Input panel
    st.html("""
    <div style="
        color:white;
        font-size:21px;
        font-weight:750;
        margin-bottom:7px;
    ">
         Submit an Article
    </div>

    <div style="
        color:#9daabd;
        font-size:13px;
        margin-bottom:15px;
    ">
        Choose how you want to submit your news for analysis.
    </div>
    """)

    with st.container(border=True):

        input_method = st.radio(
            "Input method",
            ["Paste News Text", "Enter Article URL"],
            horizontal=True
        )

        input_type = (
            "text"
            if input_method == "Paste News Text"
            else "url"
        )

        if input_method == "Paste News Text":

            news_input = st.text_area(
                "News content",
                placeholder=(
                    "Paste the complete news article here..."
                ),
                height=230,
                help="Paste the article you want TruthLens AI to examine."
            )

            st.caption(
                "Tip: Include the full article for a more useful analysis."
            )

        else:

            news_input = st.text_input(
                "Article URL",
                placeholder="https://example.com/news-article",
                help="Enter a valid HTTP or HTTPS article URL."
            )

            st.caption(
                "The current backend validates the URL but does not "
                "yet fetch the article automatically."
            )

        analyze_clicked = st.button(
            "🔍  Analyze News",
            use_container_width=True,
            type="primary"
        )

    # Backend connection
    if analyze_clicked:

        if not news_input.strip():

            st.warning(
                "Please enter news text or an article URL first."
            )

        else:

            try:

                with st.spinner(
                    "Sending your article to TruthLens AI..."
                ):

                    response = requests.post(
                        "http://127.0.0.1:8000/analyze",
                        json={
                            "input_type": input_type,
                            "content": news_input.strip()
                        },
                        timeout=30
                    )

                    response.raise_for_status()
                    result = response.json()

                st.success(
                    "Your article was successfully received by the backend."
                )

                if result.get("analysis"):

                    display_results(result["analysis"])

                else:

                    st.html("""
                    <div style="
                        background:#17243a;
                        border:1px solid #36527e;
                        border-radius:15px;
                        padding:20px;
                        margin-top:15px;
                    ">
                        <div style="
                            color:#8db5ff;
                            font-size:11px;
                            font-weight:800;
                            letter-spacing:1px;
                        ">
                            INPUT RECEIVED
                        </div>

                        <div style="
                            color:white;
                            font-size:19px;
                            font-weight:750;
                            margin-top:8px;
                        ">
                            Analysis modules pending integration
                        </div>

                        <div style="
                            color:#b1bfd4;
                            font-size:13px;
                            line-height:1.7;
                            margin-top:8px;
                        ">
                            The backend has received your article.
                            The style-analysis and fact-checking modules
                            are not connected yet. No final verdict
                            can be generated at this stage.
                        </div>
                    </div>
                    """)

                    with st.expander("View backend response"):
                        st.json(result)

            except requests.exceptions.ConnectionError:

                st.error(
                    "Cannot connect to the backend. "
                    "Please make sure FastAPI is running."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "The backend took too long to respond. "
                    "Please try again."
                )

            except requests.exceptions.HTTPError as error:

                st.error(f"Backend error: {error}")

            except requests.exceptions.RequestException as error:

                st.error(f"Request failed: {error}")

    # Analysis process section
    st.write("")
    st.write("")

    st.html("""
    <div style="
        border-top:1px solid #293244;
        padding-top:28px;
        margin-top:15px;
    ">
        <div style="
            color:#79aaff;
            font-size:11px;
            font-weight:800;
            letter-spacing:2px;
        ">
            HOW IT WORKS
        </div>

        <div style="
            color:white;
            font-size:25px;
            font-weight:800;
            margin-top:8px;
        ">
            Your news, under the lens.
        </div>

        <div style="
            color:#aab6ca;
            font-size:13px;
            margin-top:7px;
        ">
            Three stages designed to help examine information.
        </div>
    </div>
    """)

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:

        st.html("""
        <div class="dashboard-step">
            <div style="font-size:27px;">✍️</div>
            <div class="dashboard-number">STEP 01</div>
            <div class="dashboard-step-title">
                Style Analysis
            </div>
            <div class="dashboard-step-description">
                Examine writing patterns, language and
                linguistic signals.
            </div>
        </div>
        """)

    with col2:

        st.html("""
        <div class="dashboard-step">
            <div style="font-size:27px;">🔎</div>
            <div class="dashboard-number">STEP 02</div>
            <div class="dashboard-step-title">
                Fact Checking
            </div>
            <div class="dashboard-step-description">
                Examine claims against available supporting
                evidence and sources.
            </div>
        </div>
        """)

    with col3:

        st.html("""
        <div class="dashboard-step">
            <div style="font-size:27px;">📊</div>
            <div class="dashboard-number">STEP 03</div>
            <div class="dashboard-step-title">
                Final Assessment
            </div>
            <div class="dashboard-step-description">
                Present an understandable assessment based
                on the connected analysis.
            </div>
        </div>
        """)

    st.write("")
    st.write("")

    st.html("""
    <div style="
        text-align:center;
        color:#77869d;
        border-top:1px solid #252c3b;
        padding-top:20px;
        font-size:11px;
    ">
        TRUTHLENS AI © 2026
        <br><br>
        Think critically. Verify responsibly.
    </div>
    """)


# --------------------------------------------------
# ABOUT PAGE
# --------------------------------------------------

elif page == "About":

    st.html(textwrap.dedent("""
        <div class="hero-title" style="font-size:42px;">
            About <span class="hero-highlight">TruthLens AI</span>
        </div>
    """))

    st.write("")

    st.markdown("""
    TruthLens AI is a project designed to help users examine
    news articles through writing-style analysis and fact-checking.

    Our goal is to encourage responsible information consumption
    and critical thinking in the digital world.
    """)

    st.divider()

    st.subheader("Our Core Objectives")

    st.markdown("""
    - Identify suspicious linguistic patterns.
    - Examine claims against available supporting evidence.
    - Provide understandable and explainable assessments.
    - Encourage users to verify information before sharing it.
    """)


# --------------------------------------------------
# HOW IT WORKS PAGE
# --------------------------------------------------

elif page == "How It Works":

    st.html(textwrap.dedent("""
        <div class="hero-title" style="font-size:42px;">
            How It <span class="hero-highlight">Works</span>
        </div>
    """))

    st.write("")

    steps = [
        ("01", "Submit News", "Paste an article or provide its URL."),
        ("02", "Style Analysis", "Examine linguistic and writing patterns."),
        ("03", "Fact Checking", "Examine claims using available evidence."),
        ("04", "Final Assessment", "Present an understandable analysis.")
    ]

    for number, title, description in steps:
        st.html(textwrap.dedent(f"""
            <div class="feature-card" style="margin-bottom:15px;">
                <div style="color:#77aaff;font-size:13px;
                            font-weight:800;">STEP {number}</div>
                <div class="feature-title">{title}</div>
                <div class="feature-description">{description}</div>
            </div>
        """))