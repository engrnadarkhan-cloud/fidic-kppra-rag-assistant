import os
import streamlit as st

from rag_engine import ContractRAGEngine
from retriever import HybridRetriever

st.set_page_config(
    page_title="FIDIC (1992) & KPPRA (2014) Contract Assistant",
    page_icon="🏗️",
    layout="wide",
)

# Initialize permanent memory for the text box so it never resets on button clicks
if "user_query_input" not in st.session_state:
    st.session_state["user_query_input"] = ""


@st.cache_resource(show_spinner="Loading FIDIC (1992) & KPPRA (2014) Hybrid Index...")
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
# SIDEBAR CONFIGURATION
# ==============================================================================
with st.sidebar:
    st.header("⚙️ Query Settings")

    mode = st.radio(
        "1. Select Assistance Mode:",
        options=["Problem Resolution", "Information Lookup"],
        help="Choose 'Problem Resolution' for step-by-step action plans or 'Information Lookup' for exact clause explanations.",
    )

    doc_label = st.selectbox(
        "2. Target Document Scope:",
        options=[
            "Auto-Detect (FIDIC 1992 + KPPRA 2014)",
            "FIDIC Red Book (Reprinted 1992)",
            "KPPRA Rules (2014)",
        ],
    )
    doc_scope_map = {
        "Auto-Detect (FIDIC 1992 + KPPRA 2014)": "ALL",
        "FIDIC Red Book (Reprinted 1992)": "FIDIC_1992",
        "KPPRA Rules (2014)": "KPPRA_2014",
    }
    selected_doc_scope = doc_scope_map[doc_label]

    st.divider()
    st.subheader("🧪 Quick Test Scenarios")
    if st.button("FIDIC: Late Claim Notice (45 Days)"):
        st.session_state["user_query_input"] = (
            "The contractor submitted a notice for an additional financial claim 45 days after "
            "the event occurred on site. What does FIDIC 1992 say and how should the Engineer respond?"
        )
    if st.button("KPPRA: Abnormally Low Bid"):
        st.session_state["user_query_input"] = (
            "The lowest evaluated bidder quoted 28% below our estimated BOQ cost. "
            "What is the procedure under KPPRA Rules 2014 before awarding the contract?"
        )

    if not get_groq_api_key():
        st.divider()
        st.session_state["manual_groq_key"] = st.text_input(
            "Enter Groq API Key:", type="password"
        )

# ==============================================================================
# MAIN WORKSPACE
# ==============================================================================
st.title("🏗️ FIDIC (1992) & KPPRA (2014) Clause-Backed Assistant")
st.caption(
    "Grounded Hybrid Corrective RAG for Civil Engineering Contract Administration & Public Procurement"
)

try:
    retriever = load_retriever()
except FileNotFoundError as e:
    st.error(f"⚠️ Index Missing: {e}")
    st.info("Ensure `faiss_index.bin` and `chunks_store.pkl` are inside the `data/` folder.")
    st.stop()

user_query = st.text_area(
    "Describe your site issue or procurement question in plain language:",
    key="user_query_input",
    height=110,
    placeholder="e.g., Contractor is delaying work due to heavy rains and asking for Extension of Time...",
)

if st.button("🔍 Analyze & Retrieve Clauses", type="primary"):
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
        with st.status("Running Hybrid Corrective RAG Pipeline...", expanded=True) as status:
            st.write("1️⃣ Translating plain language & resolving document scope...")
            st.write("2️⃣ Searching FAISS semantic vectors + BM25 exact clause keywords...")
            st.write("3️⃣ Running Corrective Relevance Inspector...")
            result = engine.run_pipeline(
                user_query=cleaned_query,
                mode=mode,
                user_doc_scope=selected_doc_scope,
            )
            status.update(label="Analysis Complete!", state="complete", expanded=False)

        st.session_state["last_result"] = result
        st.session_state["verified_by_engineer"] = False
    except Exception as exc:
        st.error(f"Pipeline Error: {exc}")

# ==============================================================================
# DISPLAY RESULT & HUMAN-IN-THE-LOOP VERIFICATION GATE
# ==============================================================================
if "last_result" in st.session_state:
    res = st.session_state["last_result"]
    routing = res["routing"]

    st.info(
        f"**Active Document Filter:** `{routing['doc_filter']}` | "
        f"**Translated Terms:** `{routing['legal_keywords'] or 'Direct Query'}`"
    )

    st.markdown(res["answer"])

    if res["verified_chunks"]:
        with st.expander("📚 View Verified Source Clauses (Raw PDF Evidence)", expanded=False):
            for idx, chunk in enumerate(res["verified_chunks"], start=1):
                st.markdown(
                    f"**Evidence {idx}: {chunk['doc_name']} — {chunk['ref_no']} ({chunk['title']})** "
                    f"*(RRF Score: {chunk['rrf_score']})*"
                )
                st.text(chunk["text"])
                st.divider()

        st.subheader("🛡️ Engineer Verification Gate")
        verified = st.checkbox(
            "I have cross-checked the cited clauses above against the contract's Particular Conditions / SBDs.",
            key="verified_by_engineer",
        )
        if verified:
            st.success("✅ Verified for Official Reference. Copy formatted note below:")
            st.code(res["answer"], language="markdown")
