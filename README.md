# Legal RAG System

A hybrid Retrieval-Augmented Generation (RAG) system for querying Indian legal documents — statutes (BNS, BNSS, BSA, IPC, CrPC, etc.) and court judgments — with grounded answers and verifiable citations.

---

## Architecture & Pipeline

1. **Query Expansion** (`scripts/retrieval_pipeline.py`): Expands common Indian statutory abbreviations (`BNS`, `BNSS`, `IPC`, `CrPC`, `CPC`, `IEA`, `BSA`) before search.
2. **Hybrid Retrieval**:
   - **Dense embeddings**: `BAAI/bge-m3` (via `sentence-transformers`) for semantic matching.
   - **Sparse embeddings**: `Qdrant/bm25` (via `fastembed`) for exact legal terms, section numbers, and citations.
   - **Vector store**: Local Qdrant (`data/qdrant_db`, collection `legal_documents`).
3. **Cross-Encoder Reranking**: `BAAI/bge-reranker-base` narrows retrieved candidates down to the most relevant chunks.
4. **Grounded Generation** (`scripts/llm_generator.py`): Local `qwen3:4b` via Ollama generates structured answers (`Summary`, `Analysis`, `Laws`, `Cases`, `Sources`) strictly from retrieved chunks, with real-time NDJSON streaming.
5. **Web Interface** (`api/main.py` + `frontend/index.html`): FastAPI backend serving the REST/streaming API and web UI on port `8000`.

---

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.10+ |
| Backend API | FastAPI + Uvicorn |
| Frontend | HTML / CSS / JavaScript (`frontend/index.html`) |
| Dense Embeddings | `BAAI/bge-m3` (`sentence-transformers`) |
| Sparse Retrieval | `Qdrant/bm25` (`fastembed`) |
| Reranker | `BAAI/bge-reranker-base` (`CrossEncoder`) |
| Vector Database | Qdrant (local storage at `data/qdrant_db`) |
| LLM | Ollama (`qwen3:4b`, local inference) |

---

## Project Structure

```text
legal-rag/
├── api/
│   └── main.py                  # FastAPI server, API routes & static frontend mount
├── frontend/
│   ├── index.html               # Web UI
│   └── README.md
├── scripts/
│   ├── retrieval_pipeline.py    # LegalRetriever (hybrid search + reranking)
│   ├── llm_generator.py         # Ollama qwen3:4b prompt & streaming generator
│   ├── extract_tar.py           # Corpus extraction scripts
│   ├── extract_text.py          # PDF text extraction
│   ├── clean_text.py            # Text cleaning
│   ├── chunk_documents.py       # Legal-aware chunking
│   ├── ingest_qdrant.py         # Qdrant ingestion scripts
│   └── ...                      # Statute parsing, evaluation & diagnostics
├── data/
│   ├── metadata/                # Document metadata JSON files
│   ├── statute_chunks.jsonl     # Preprocessed statute chunks
│   └── qdrant_db/               # Local Qdrant vector DB (downloaded from Releases)
├── research/                    # Research notes & analysis
├── start_server.py              # Cross-platform startup check & launcher
├── start.bat                    # Windows startup script
├── start.sh                     # Bash startup script (Linux/macOS/Git Bash)
├── run.bat                      # Simple Windows launcher
├── quick-test.py                # Diagnostic test script
└── requirements.txt             # Python dependencies
```

---

## System Setup Guide

### Prerequisites

- **Python 3.10+** ([python.org](https://www.python.org/downloads/))
- **Git** ([git-scm.com](https://git-scm.com/))
- **Ollama** ([ollama.com](https://ollama.com/download))
- ~5–8 GB free disk space (for Python packages, Hugging Face embedding/reranker models, Ollama `qwen3:4b`, and the extracted Qdrant database)

---

### 1. Clone the Repository

```bash
git clone https://github.com/AtharvaMa/legal-rag.git
cd legal-rag
```

---

### 2. Create a Virtual Environment & Install Dependencies

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
*(If PowerShell blocks `Activate.ps1`, run `.\.venv\Scripts\pip.exe install -r requirements.txt` directly or activate via Command Prompt with `.venv\Scripts\activate.bat`.)*

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

### 3. Set Up Ollama & Pull the LLM (`qwen3:4b`)

1. Install Ollama from [ollama.com](https://ollama.com/download).
2. Pull the model used by the backend:
   ```bash
   ollama pull qwen3:4b
   ```
3. Make sure the Ollama server is running on `http://localhost:11434`:
   ```bash
   ollama serve
   ```
   *(On Windows/macOS, the Ollama desktop app usually runs this automatically in the background. You can verify with `ollama list`.)*

---

### 4. Download & Extract the Prebuilt Qdrant Database

Because the vector database (`storage.sqlite`, ~956 MB uncompressed) exceeds GitHub's 100 MB Git file limit, it is hosted as a compressed asset (`qdrant_db.zip`, ~400 MB) in **GitHub Releases**.

1. Go to the [Releases page](https://github.com/AtharvaMa/legal-rag/releases) and download `qdrant_db.zip`.
2. Extract it into the `data/` folder inside `legal-rag`:

   **Windows (PowerShell):**
   ```powershell
   tar -xf path\to\qdrant_db.zip -C data
   ```

   **Linux / macOS:**
   ```bash
   unzip path/to/qdrant_db.zip -d data
   ```

3. Verify the extracted folder structure looks exactly like this (do **not** nest `qdrant_db/qdrant_db/`):
   ```text
   legal-rag/
   └── data/
       └── qdrant_db/
           ├── meta.json
           └── collection/
               └── legal_documents/
                   └── storage.sqlite
   ```

---

### 5. Start the Application

Make sure you are inside the `legal-rag/` directory with your virtual environment activated and Ollama running, then start the server using any of the options below:

**Recommended (runs pre-flight checks for Ollama, `qwen3:4b`, and `data/qdrant_db`):**
```bash
python start_server.py
```

**Or use the platform scripts / Uvicorn directly:**
- **Windows:** `start.bat` (or `run.bat`)
- **Linux / macOS / Git Bash:** `./start.sh`
- **Manual:**
  ```bash
  python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
  ```

> **Note on first startup:** The first run downloads `BAAI/bge-m3`, `Qdrant/bm25`, and `BAAI/bge-reranker-base` from Hugging Face and loads them into memory (~60 seconds once cached).

---

### 6. Open the Web UI

Once you see:
```text
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

Open your browser to:
- **Frontend UI:** http://localhost:8000
- **Health check:** http://localhost:8000/api/health (returns `{"status":"ok","retriever_loaded":true}`)

*(Always open `http://localhost:8000` in your browser rather than opening `frontend/index.html` directly as a `file://` URL.)*

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Returns server & retriever readiness status |
| `POST` | `/api/ask` | Accepts `{"query": "..."}` and returns `{query, answer, sources}` |
| `POST` | `/api/ask-stream` | Accepts `{"query": "..."}` and streams NDJSON sources + generated tokens |
| `GET` | `/` | Serves the frontend UI (`frontend/index.html`) |

---

## Troubleshooting

- **Run diagnostics:**
  ```bash
  python quick-test.py
  ```
- **Ollama not reachable / model missing:**
  - Verify Ollama is running: `curl http://localhost:11434/api/tags`
  - Ensure `qwen3:4b` is installed: `ollama pull qwen3:4b`
- **Database not found:**
  - Confirm `data/qdrant_db/collection/legal_documents/storage.sqlite` exists and is not nested under `data/qdrant_db/qdrant_db/`.
- **Port `8000` already in use:**
  ```bash
  python -m uvicorn api.main:app --port 8001
  ```
  Then open http://localhost:8001.
