# 🏛️ TN-Gov Portal AI: Hybrid Ensemble + Corrective RAG (CRAG) Pipeline

A production-grade, conversational AI search system designed to extract deep structural guidelines, eligibility criteria, and application forms from the official Tamil Nadu government portals. Built with an elegant **Glassmorphic Streamlit Dashboard UI**, the backend implements a zero-hallucination **Ensemble-Corrective RAG (CRAG)** architecture.

---

## 🚀 Key Features & Architecture Highlights

* **Granular Table-Row Crawler (`scraper.py`):** A custom recursive crawler that completely strips DOM clutter (headers, footers, navigation) and extracts tabular data elements directly from deep leaf nodes (`?id=...`) as crisp, metadata-injected key-value pairs.
* **Custom Hybrid Ensemble Search (`rag_pipeline.py`):** Combines **Lexical BM25 Keyword Search** (40% weight) with **Dense FAISS Vector Embeddings** (60% weight) to eliminate semantic drift, ensuring perfect accuracy on precise scheme numbers and unique department terms.
* **CRAG Evaluator Gatekeeper:** A strict inline LLM quality control engine that checks context relevance in real-time. If the database lacks operational details, a "circuit-breaker" triggers to block hallucinations, providing safe official system paths instead.
* **Contextual Multi-Turn Memory:** Backed by `FileChatMessageHistory` to seamlessly resolve pronouns and maintain strict administrative rule tracking across multi-step conversations.

---

## 📁 Repository Structure

```text
Hackathon-Week-2/
├── data/
│   └── scraped_services.json     # Cleaned, deduplicated leaf-node JSON export
├── db/
│   ├── faiss_index/             # Local dense vector store binaries
│   └── chat_history/            # Persistent multi-turn session records
├── src/
│   ├── app.py                   # Transparent Glassmorphic Streamlit Dashboard UI
│   ├── rag_pipeline.py          # Custom Hybrid Retriever + CRAG Engine
│   ├── scraper.py               # Duplicate-free recursive web table crawler
│   ├── preprocess.py            # Hierarchical structural data chunker
│   └── vector_store.py          # Ingestion utility to populate database matrices
├── .gitignore                   # Safe configuration exclusion tracking file
├── README.md                    # Project blueprint and documentation
└── requirements.txt             # Environment application dependencies