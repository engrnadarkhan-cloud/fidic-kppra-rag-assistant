import os
import streamlit as st

from rag_engine import ContractRAGEngine
from retriever import HybridRetriever

# ==============================================================================
# PAGE CONFIGURATION
# ==============================================================================
st.set_page_config(
    page_title="FIDIC (1992) & KPPRA (2014) Contract Intelligence",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize permanent memory for the query box so button clicks never reset it
if "user_query_input" not in st.session_state:
    st.session_state["user_query_input"] = ""

# ==============================================================================
# CUSTOM EXECUTIVE ARCHITECTURAL & LEGAL SAAS CSS
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');

    /* Global Typography & Canvas */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    [data-testid="stAppViewContainer"] {
        background: linear-gradient(180deg, #F1F5F9 0%, #E8EEF5 100%);
        color: #0F172A;
    }

    [data-testid="stHeader"] {
        background: rgba(241, 245, 249, 0.8);
        backdrop-filter: blur(8px);
    }

    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
        max-width: 1120px;
    }

    /* =========================================================================
       SIDEBAR: DEEP EXECUTIVE NAVY CONTROL PANEL
       ========================================================================= */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0B1120 0%, #0F172A 100%);
        border-right: 1px solid #1E293B;
    }

    [data-testid="stSidebar"] * {
        color: #F1F5F9;
    }

    [data-testid="stSidebar"] hr {
        border-color: #1E293B;
        margin: 1.1rem 0;
    }

    /* Sidebar Selectbox */
    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div {
        background-color: #1E293B !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
        color: #F8FAFC !important;
    }

    /* Sidebar Scenario Buttons */
    [data-testid="stSidebar"] .stButton > button {
        width: 100%;
        text-align: left;
        justify-content: flex-start;
        background: rgba(30, 41, 59, 0.75);
        border: 1px solid #334155;
        color: #E2E8F0;
        border-radius: 10px;
        padding: 0.6rem 0.85rem;
        font-size: 0.85rem;
        font-weight: 500;
        transition: all 0.2s ease;
    }

    [data-testid="stSidebar"] .stButton > button:hover {
        background: #1E293B;
        border-color: #F59E0B;
        color: #FFFFFF;
        transform: translateX(3px);
    }

    /* Sidebar Text Input (API Key) */
    [data-testid="stSidebar"] input {
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }

    /* =========================================================================
       HERO HEADER BANNER
       ========================================================================= */
    .hero-card {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 65%, #1E3A8A 100%);
        border-radius: 16px;
        padding: 1.85rem 2.1rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 12px 30px -8px rgba(15, 23, 42, 0.22);
        border: 1px solid rgba(255, 255, 255, 0.08);
        position: relative;
        overflow: hidden;
    }

    .hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(245, 158, 11, 0.16);
        border: 1px solid rgba(245, 158, 11, 0.45);
        color: #FCD34D;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        padding: 0.28rem 0.75rem;
        border-radius: 999px;
        margin-bottom: 0.85rem;
        text-transform: uppercase;
    }

    .hero-title {
        color: #FFFFFF !important;
        font-size: 1.85rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin: 0 0 0.4rem 0;
        line-height: 1.2;
    }

    .hero-subtitle {
        color: #CBD5E1 !important;
        font-size: 0.96rem;
        font-weight: 400;
        margin: 0 0 1.25rem 0;
        line-height: 1.5;
    }

    .stats-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.65rem;
    }

    .stat-pill {
        background: rgba(255, 255, 255, 0.07);
        border: 1px solid rgba(255, 255, 255, 0.12);
        color: #E2E8F0;
        font-size: 0.78rem;
        font-weight: 500;
        padding: 0.35rem 0.8rem;
        border-radius: 8px;
    }

    .stat-pill strong {
        color: #38BDF8;
        font-family: 'JetBrains Mono', monospace;
    }

    /* =========================================================================
       MAIN WORKSPACE CARDS & INPUTS
       ========================================================================= */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 14px !important;
        box-shadow: 0 4px 18px rgba(15, 23, 42, 0.04) !important;
        padding: 0.4rem 0.6rem !important;
    }

    .section-kicker {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.74rem;
        font-weight: 600;
        color: #1D4ED8;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.25rem;
    }

    .stTextArea label p {
        color: #0F172A !important;
        font-weight: 700 !important;
        font-size: 0.98rem !important;
    }

    .stTextArea textarea {
        background-color: #F8FAFC !important;
        color: #0F172A !important;
        border: 1.5px solid #CBD5E1 !important;
        border-radius: 11px !important;
        font-size: 0.96rem !important;
        line-height: 1.55 !important;
        padding: 0.85rem !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }

    .stTextArea textarea:focus {
        background-color: #FFFFFF !important;
        border-color: #2563EB !important;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14) !important;
    }

    /* Primary Action Button */
    button[kind="primary"] {
        background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 0.65rem 1.5rem !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        letter-spacing: 0.01em;
        box-shadow: 0 6px 16px rgba(37, 99, 235, 0.28) !important;
        transition: all 0.2s ease !important;
    }

    button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 22px rgba(37, 99, 235, 0.38) !important;
    }

    /* Routing Strip Badges */
    .routing-strip {
        display: flex;
        flex-wrap: wrap;
        gap: 0.75rem;
        background: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-left: 4px solid #1D4ED8;
        border-radius: 10px;
        padding: 0.8rem 1rem;
        margin-bottom: 1rem;
        color: #1E3A8A;
        font-size: 0.86rem;
    }

    .routing-tag {
        font-family: 'JetBrains Mono', monospace;
        background: #DBEAFE;
        color: #1E40AF;
        padding: 0.15rem 0.5rem;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.8rem;
    }

    /* Report Markdown Typography */
    .report-body h3 {
        color: #0F172A !important;
        font-size: 1.12rem !important;
        font-weight: 700 !important;
        border-bottom: 1px solid #E2E8F0;
        padding-bottom: 0.35rem;
        margin-top: 1.15rem !important;
    }

    .report-body p, .report-body li {
        color: #1E293B !important;
        line-height: 1.65 !important;
        font-size: 0.95rem !important;
    }

    /* Expander & Checkbox Readability on Light Cards */
    [data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 12px !important;
    }

    [data-testid="stExpander"] summary p {
        color: #0F172A !important;
        font-weight: 600 !important;
    }

    .stCheckbox label p {
        color: #0F172A !important;
        font-weight: 600 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# CACHED RETRIEVER & KEY LOADER
# ==============================================================================
@st.cache_resource(show_spinner="Initializing FIDIC (1992) & KPPRA (2014) Hybrid Engine...")
def load_retriever() -> HybridRetriever:
    return HybridRetriever()


def get_groq_api_key() -> str:
    """Safely retrieves API key from Streamlit Secrets, Environment, or Sidebar input."""
    if "GROQ_API_KEY" in st.secrets:
        return st.secrets["GROQ_API_KEY"]
    if os.getenv("GROQ_API_KEY"):
        return os.getenv("GROQ_API_KEY", "")
    return st.session_state.get("manual_groq_key", "")


# ==============================================================================
# SIDEBAR: EXECUTIVE CONTROL PANEL
# ==============================================================================
with st.sidebar:
    st.markdown(
        """
        <div style="padding: 0.25rem 0 0.75rem 0;">
            <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.7rem; color: #F59E0B; letter-spacing: 0.08em; text-transform: uppercase;">
                Contract & Procurement OS
            </div>
            <div style="font-size: 1.25rem; font-weight: 800; color: #FFFFFF; margin-top: 2px;">
                🏛️ ClauseDesk AI
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("##### 1. Assistance Mode")
    mode = st.radio(
        "Assistance Mode",
        options=["Problem Resolution", "Information Lookup"],
        label_visibility="collapsed",
        help="Problem Resolution builds a step-by-step action plan; Information Lookup explains exact rules.",
    )

    st.markdown("##### 2. Corpus Scope")
    doc_label = st.selectbox(
        "Target Document Scope",
        options=[
            "Auto-Detect (FIDIC 1992 + KPPRA 2014)",
            "FIDIC Red Book (Reprinted 1992)",
            "KPPRA Rules (2014)",
        ],
        label_visibility="collapsed",
    )
    doc_scope_map = {
        "Auto-Detect (FIDIC 1992 + KPPRA 2014)": "ALL",
        "FIDIC Red Book (Reprinted 1992)": "FIDIC_1992",
        "KPPRA Rules (2014)": "KPPRA_2014",
    }
    selected_doc_scope = doc_scope_map[doc_label]

    st.divider()
    st.markdown("##### ⚡ Quick Site & Tender Scenarios")
    st.caption("Click any preset below to load a real-world engineering scenario:")

    if st.button("📋 FIDIC: Late Claim Notice (45 Days)"):
        st.session_state["user_query_input"] = (
            "The contractor submitted a notice for an additional financial claim 45 days after "
            "the event occurred on site. What does FIDIC 1992 say and how should the Engineer respond?"
        )
    if st.button("🌧️ FIDIC: Weather Delay & EOT Request"):
        st.session_state["user_query_input"] = (
            "Works on site were halted due to exceptionally adverse climatic conditions. "
            "Under what conditions is the contractor entitled to an Extension of Time (EOT) under FIDIC 1992?"
        )
    if st.button("📉 KPPRA: Abnormally Low Bid (28% Below)"):
        st.session_state["user_query_input"] = (
            "The lowest evaluated bidder quoted 28% below our estimated BOQ cost. "
            "What is the procedure under KPPRA Rules 2014 before awarding the contract?"
        )
    if st.button("⏱️ KPPRA: Minimum Bid Response Time"):
        st.session_state["user_query_input"] = (
            "What is the minimum response time required from publication of advertisement to bid opening "
            "for national and international competitive bidding under KPPRA Rules 2014?"
        )

    if not get_groq_api_key():
        st.divider()
        st.markdown("##### 🔑 API Credentials")
        st.session_state["manual_groq_key"] = st.text_input(
            "Enter Groq API Key:", type="password"
        )

    st.divider()
    st.caption("Engineered for Civil & Procurement Professionals • Grounded Hybrid CRAG")


# ==============================================================================
# MAIN WORKSPACE: HERO BANNER
# ==============================================================================
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">● Hybrid Corrective RAG • Zero-Hallucination Architecture</div>
        <h1 class="hero-title">FIDIC (1992) & KPPRA (2014) Contract Intelligence</h1>
        <p class="hero-subtitle">
            Translate plain-language site disputes and public procurement queries into verified,
            clause-backed engineering determinations and actionable compliance steps.
        </p>
        <div class="stats-row">
            <div class="stat-pill">📘 <strong>149</strong> FIDIC 1992 Clauses Indexed</div>
            <div class="stat-pill">⚖️ <strong>81</strong> KPPRA 2014 Rules Indexed</div>
            <div class="stat-pill">🔍 <strong>FAISS + BM25</strong> Dual-Index Retrieval</div>
            <div class="stat-pill">🛡️ <strong>HITL</strong> Engineer Verification Gate</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Load Hybrid Index
try:
    retriever = load_retriever()
except FileNotFoundError as e:
    st.error(f"⚠️ Index Missing: {e}")
    st.info("Ensure `faiss_index.bin` and `chunks_store.pkl` are inside the `data/` folder.")
    st.stop()


# ==============================================================================
# QUERY COMPOSER CARD
# ==============================================================================
with st.container(border=True):
    st.markdown('<div class="section-kicker">Step 1 • Case & Query Brief</div>', unsafe_allow_html=True)
    user_query = st.text_area(
        "Describe your site issue or procurement question in plain language:",
        key="user_query_input",
        height=120,
        placeholder="e.g., Contractor is delaying work due to heavy rains and asking for Extension of Time, or lowest bidder quoted 25% below BOQ...",
    )

    col_btn, col_hint = st.columns([1.4, 2.6])
    with col_btn:
        analyze_clicked = st.button("⚡ Analyze & Retrieve Clauses", type="primary", use_container_width=True)
    with col_hint:
        st.markdown(
            f"<div style='padding-top: 0.55rem; color: #475569; font-size: 0.84rem;'>"
            f"Active Mode: <strong>{mode}</strong> &nbsp;|&nbsp; Scope: <strong>{doc_label.split(' (')[0]}</strong>"
            f"</div>",
            unsafe_allow_html=True,
        )

if analyze_clicked:
    api_key = get_groq_api_key()
    if not api_key:
        st.warning("Please configure `GROQ_API_KEY` in Streamlit Secrets or the sidebar.")
        st.stop()

    cleaned_query = user_query.strip()
    if len(cleaned_query) < 10:
        st.warning("Please enter at least 10 characters describing your issue clearly.")
        st.stop()

    try:
        engine = ContractRAGEngine(api_key=api_key, retriever=retriever)
        with st.status("Executing 4-Stage Hybrid Corrective RAG Pipeline...", expanded=True) as status:
            st.write("1️⃣ Translating plain language into formal FIDIC/KPPRA legal terminology...")
            st.write("2️⃣ Running Metadata-Filtered FAISS Semantic + BM25 Keyword Search...")
            st.write("3️⃣ Inspecting candidate clauses via Corrective Relevance Grader...")
            result = engine.run_pipeline(
                user_query=cleaned_query,
                mode=mode,
                user_doc_scope=selected_doc_scope,
            )
            status.update(label="Clause Analysis & Determination Ready", state="complete", expanded=False)

        st.session_state["last_result"] = result
        st.session_state["verified_by_engineer"] = False
    except Exception as exc:
        st.error(f"Pipeline Error: {exc}")


# ==============================================================================
# STRUCTURED DETERMINATION & VERIFICATION GATE
# ==============================================================================
if "last_result" in st.session_state:
    res = st.session_state["last_result"]
    routing = res["routing"]

    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

    # Routing Telemetry Bar
    st.markdown(
        f"""
        <div class="routing-strip">
            <div>📂 <strong>Corpus Filter:</strong> <span class="routing-tag">{routing['doc_filter']}</span></div>
            <div>🔑 <strong>Extracted Legal Terms:</strong> <span class="routing-tag">{routing['legal_keywords'] or 'Direct Query'}</span></div>
            <div>✅ <strong>Verified Clauses:</strong> <span class="routing-tag">{len(res['verified_chunks'])}</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Executive Report Card
    with st.container(border=True):
        st.markdown('<div class="section-kicker">Step 2 • Grounded Contractual Determination</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="report-body">\n\n{res["answer"]}\n\n</div>', unsafe_allow_html=True)

    # Evidence & Human Verification Gate
    if res["verified_chunks"]:
        st.markdown("<div style='height: 0.4rem;'></div>", unsafe_allow_html=True)
        with st.expander("📚 Inspect Verbatim Source Clauses (Raw PDF Evidence)", expanded=False):
            for idx, chunk in enumerate(res["verified_chunks"], start=1):
                st.markdown(
                    f"**Evidence {idx}: `{chunk['ref_no']}` — {chunk['title']}** "
                    f"*({chunk['doc_name']} • RRF Score: `{chunk['rrf_score']}`)*"
                )
                st.code(chunk["text"], language=None)
                if idx < len(res["verified_chunks"]):
                    st.divider()

        st.markdown("<div style='height: 0.4rem;'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown('<div class="section-kicker">Step 3 • Human-in-the-Loop Governance</div>', unsafe_allow_html=True)
            st.markdown("#### 🛡️ Engineer Verification & Export Gate")
            verified = st.checkbox(
                "I have cross-checked the cited clauses above against the contract's Particular Conditions (Part II) / Standard Bidding Documents.",
                key="verified_by_engineer",
            )
            if verified:
                st.success("✅ Verified for Official Reference — Copy or download your formatted memo below:")
                st.download_button(
                    label="📥 Download Official Determination Note (.md)",
                    data=res["answer"],
                    file_name="FIDIC_KPPRA_Determination_Note.md",
                    mime="text/markdown",
                )
                st.code(res["answer"], language="markdown")
