🏛️ ClauseDesk AIContractual & Procurement Intelligence for Civil EngineersTurn plain-language site disputes and tendering questions into verified, clause-backed engineering determinations in seconds.Live App • How It Works • Key Capabilities • Architecture⚡ The Problem vs. ClauseDesk AI❌ Traditional Workflow / Generic AI✅ ClauseDesk AIFlipping through 200+ pages of FIDIC 1992 or KPPRA 2014Retrieves exact Sub-Clauses & Rules in < 3 secondsGeneric LLMs confuse FIDIC 1992 (72 clauses) with 1999 (20 clauses)Locked strictly to 149 FIDIC 1992 & 81 KPPRA 2014 provisionsConfident AI hallucinations ("tukka") in official lettersCorrective Grader blocks noise & enforces "Not Found" fallbackUnstructured chat replies unusable for official filesOutputs Executive Ruling + Citations + Action Plan + .md Export🧠 How It Works (Visual Pipeline)flowchart LR
    A["👷 Plain-Language Query<br/><i>(Site / Tender Issue)</i>"] --> B["🧭 Query Router<br/><i>Llama-3.1-8B</i>"]
    B --> C{"🔍 Hybrid Search<br/><i>FAISS + BM25 (RRF)</i>"}
    C --> D["🛡️ Corrective Grader<br/><i>Relevance Inspector</i>"]
    D -->|0 Relevant| E["🚫 Safe 'Not Found' Fallback"]
    D -->|Top-3 Verified| F["⚖️ Grounded Synthesizer<br/><i>GPT-OSS-120B (Temp 0.1)</i>"]
    F --> G["✅ Engineer Verification Gate<br/><i>Raw PDF Evidence + Export</i>"]

    style A fill:#EFF6FF,stroke:#2563EB,color:#0F172A
    style D fill:#FEF3C7,stroke:#D97706,color:#0F172A
    style F fill:#0F172A,stroke:#1E3A8A,color:#FFFFFF
    style G fill:#ECFDF5,stroke:#059669,color:#0F172A
✨ Core Highlights🎛️ Dual Operational Modes: Switch seamlessly between Problem Resolution (step-by-step notice & action plans) and Information Lookup (exact rule definitions & timelines).🔎 Two-Eyed Hybrid Retrieval: Combines FAISS Semantic Vectors (understands engineering intent) with BM25 Lexical Search (catches exact numbers like Clause 53.1, Rule 44, 28 days).🛡️ Human-in-the-Loop (HITL) Governance: Every answer unlocks an expandable Raw PDF Evidence Viewer and an Engineer Sign-Off Gate before downloading the official determination note.📂 Repository Blueprintfidic-kppra-rag-assistant/
├── 📁 .streamlit/config.toml   # Executive Navy & Slate UI theme
├── 📁 data/
│   ├── faiss_index.bin         # Pre-computed dense vector index
│   └── chunks_store.pkl        # Clause metadata + BM25 tokenized store
├── ⚙️ config.py                # Model IDs, retrieval tuning & RCTC guardrails
├── 🔍 retriever.py             # Metadata-filtered FAISS + BM25 + RRF engine
├── 🧠 rag_engine.py            # Router, Corrective Grader & Grounded Generator
├── 🖥️ app.py                   # Streamlit SaaS interface & HITL gate
└── 📦 requirements.txt         # Lightweight dependencies (< 1GB RAM footprint)
🚀 Quick Start# 1. Clone & enter repository
git clone https://github.com/<your-username>/fidic-kppra-rag-assistant.git
cd fidic-kppra-rag-assistant

# 2. Install lightweight dependencies
pip install -r requirements.txt

# 3. Add your Groq API key in .streamlit/secrets.toml
echo 'GROQ_API_KEY = "gsk_your_api_key_here"' > .streamlit/secrets.toml

# 4. Launch app
streamlit run app.py
Built for Civil & Procurement Professionals • Always cross-check outputs against FIDIC Part II (Particular Conditions) & latest KPPRA notifications.
