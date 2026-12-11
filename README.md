🏛️ ClauseDesk AI — FIDIC (1992) & KPPRA (2014) Contract Intelligence

An enterprise-grade Hybrid Corrective Retrieval-Augmented Generation (CRAG) assistant built for Civil Engineers, Sub-Divisional Officers (SDOs), Resident Engineers (REs), and Public Procurement Officials.

ClauseDesk AI bridges the gap between plain-language site or tendering issues and formal contractual/procurement law by retrieving verified, verbatim provisions from:

FIDIC Conditions of Contract for Works of Civil Engineering Construction (4th Edition, 1987 — Reprinted 1992)

Khyber Pakhtunkhwa Public Procurement Regulatory Authority (KPPRA) Rules, 2014

🎯 Key Features

Dual Assistance Modes:

Problem Resolution: Generates step-by-step operational and contractual action plans with notice timelines backed by exact clauses/rules.

Information Lookup: Provides concise, authoritative explanations of specific rules, definitions, and obligations.

Plain-Language to Legal Query Routing: Automatically translates everyday engineering scenarios (including mixed English/Roman Urdu terminology) into formal FIDIC/KPPRA legal keywords and routes queries to the relevant corpus.

Metadata-Filtered Hybrid Retrieval (FAISS + BM25 + RRF): Combines dense semantic vector search (all-MiniLM-L6-v2) with sparse exact-keyword matching (BM25Okapi) via Reciprocal Rank Fusion (RRF) so both conceptual problems and exact rule/sub-clause numbers are captured accurately.

Corrective Relevance Gate (Zero-Hallucination Guardrail): A dedicated relevance inspector grades retrieved chunks before generation. If no relevant provision exists in the indexed documents, the system strictly outputs "Information not found..." rather than hallucinating or mixing in FIDIC 1999/2017 editions.

Human-in-the-Loop (HITL) Engineer Verification Gate: Displays verbatim raw PDF source excerpts alongside similarity scores and requires an explicit engineer verification check before unlocking official Markdown note export/download.

🏗️ System Architecture

[OFFLINE INDEXING — Run Once]
FIDIC_1992.pdf (149 Clauses) + KPPRA_2014.pdf (81 Rules)
       │
       ▼ Structure-Aware Regex Clause/Rule Splitter + Metadata Tagging
[ data/faiss_index.bin (Dense Vectors) ] + [ data/chunks_store.pkl (BM25 Corpus) ]

================================================================================

[RUNTIME PIPELINE — Streamlit Cloud]
Plain-Language Query + Mode + Corpus Scope
       │
       ▼ 1. Query Router & Legal Term Expander (Llama-3.1-8B)
       ▼ 2. Metadata-Filtered Hybrid Search (FAISS + BM25 -> RRF Top-8)
       ▼ 3. Corrective Relevance Grader (Circuit Breaker -> Top-3 Verified)
       ▼ 4. Grounded Structured Synthesizer (GPT-OSS-120B, Temp = 0.1)
       ▼ 5. Engineer Verification & Official Memo Export Gate


📂 Repository Structure

fidic-kppra-rag-assistant/
├── .streamlit/
│   └── config.toml           # Light executive UI theme configuration
├── data/
│   ├── faiss_index.bin       # Pre-built FAISS vector index
│   └── chunks_store.pkl      # Structured clause metadata & BM25 tokenized store
├── config.py                 # Central settings, model IDs & RCTC anti-hallucination prompts
├── retriever.py              # Metadata-filtered Hybrid Search (FAISS + BM25 + RRF)
├── rag_engine.py             # Query router, corrective grader & grounded generator
├── app.py                    # Executive Streamlit frontend & HITL verification gate
├── requirements.txt          # Pinned lightweight dependencies for Streamlit Cloud
└── README.md                 # Project documentation


🚀 Quick Setup & Deployment

1. Clone the Repository

git clone https://github.com/<your-username>/fidic-kppra-rag-assistant.git
cd fidic-kppra-rag-assistant


2. Install Dependencies

pip install -r requirements.txt


3. Configure API Key

Create a .streamlit/secrets.toml file locally (or add it under App Settings → Secrets on Streamlit Community Cloud):

GROQ_API_KEY = "gsk_your_groq_api_key_here"


4. Run Locally

streamlit run app.py


🛡️ Disclaimer

This tool is designed as a decision-support and rapid clause-retrieval assistant for engineering and procurement professionals. Always cross-check outputs against FIDIC Part II (Particular Conditions of Contract), Standard Bidding Documents (SBDs), and subsequent KPPRA amendments/notifications before issuing official contractual correspondence.
