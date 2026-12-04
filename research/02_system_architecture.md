# 02: System Architecture

**Status:** Verified implementation fact  
**Last Updated:** 2026-10-21  
**Evidence:** Source code inspection, configuration files

---

## 2.1 Architecture Overview

```
Query Input
    ↓
Query Encoding (Dense + Sparse)
    ↓
Hybrid Retrieval (Qdrant: RRF Fusion)
    ↓
Cross-Encoder Reranking
    ↓
Top-K Chunks
    ↓
Context Assembly + Prompt Construction
    ↓
Local LLM Generation (Qwen3:4b)
    ↓
Structured Answer with Citations
```

**Evidence:** `scripts/retrieval_pipeline.py:27-105`, `scripts/llm_generator.py:102-221`, `api/main.py:52-76`

---

## 2.2 Component Inventory

### 2.2.1 Data Ingestion Pipeline

**Files:** `scripts/extract_text.py`, `scripts/clean_text.py`, `scripts/chunk_documents.py`, `scripts/create_metadata.py`, `scripts/compile_master_jsonl.py`, `scripts/ingest_qdrant.py`

**Execution Path (Sequential):**

1. **PDF Extraction** (`extract_text.py`)
   - Tool: PyMuPDF (`fitz`)
   - Input: `data/extracted/*.pdf` (from unpacked TAR archives)
   - Output: `data/extracted/*.txt`
   - Method: Page-by-page text extraction
   - Evidence: `scripts/extract_text.py:1-47`

2. **Text Cleaning** (`clean_text.py`)
   - Regex patterns: page numbers, broken words, excess whitespace
   - Input: `data/extracted/*.txt`
   - Output: `data/cleaned/*.txt` (4,833 files found)
   - Parallel processing: `ProcessPoolExecutor`
   - Evidence: `scripts/clean_text.py:1-123`, `ls data/cleaned/ | wc -l` → 4,833

3. **Legal-Aware Chunking** (`chunk_documents.py`)
   - Method: Structure-first, then token-based
   - Legal section detection: `LEGAL_HEADERS = [FACTS, ISSUES, ARGUMENTS, LAW, ANALYSIS, JUDGMENT, ORDER, CONCLUSION]`
   - Regex: `r'(?i)^\s*(FACTS|ISSUES?|ARGUMENTS?|...|CONCLUSION)\s*$'`
   - Text splitter: `RecursiveCharacterTextSplitter.from_tiktoken_encoder`
   - Chunk size: 800 tokens (default)
   - Chunk overlap: 100 tokens (default)
   - Tokenizer: tiktoken (OpenAI's tokenizer)
   - Output: `data/chunks/*.jsonl` (one file per document)
   - Total chunks generated: 95,185 chunks
   - Evidence: `scripts/chunk_documents.py:20-24, 86-112`, `wc -l data/processed/chunks.jsonl` → 95,185

4. **Metadata Generation** (`create_metadata.py`)
   - Strategy: Lookup from master index OR fallback defaults
   - Fallback values: `court: "Supreme Court of India"`, `year: 2023`, `case_name: "Unknown Case"`
   - Output: `data/metadata/*.json` (4,834 files)
   - Evidence: `scripts/create_metadata.py:44-71`, metadata sample shows fallback values in use

5. **Master JSONL Compilation** (`compile_master_jsonl.py`)
   - Combines chunked text with metadata sidecars
   - Output: `data/processed/chunks.jsonl` (95,185 lines)
   - Format: `{"id": "doc_chunk_N", "text": "...", "metadata": {...}}`
   - Evidence: `scripts/compile_master_jsonl.py`, chunk sample in audit

6. **Qdrant Ingestion** (`ingest_qdrant.py`)
   - Embedding model: `BAAI/bge-m3` (dense only at ingestion)
   - Batch size: 32 chunks (default)
   - ID generation: UUID v5 from chunk ID string
   - Vector normalization: Enabled (`normalize_embeddings=True`)
   - Output: `data/qdrant_db/collection/legal_documents/`
   - Evidence: `scripts/ingest_qdrant.py:23-87`, `setup_qdrant.py:14-18`

7. **Sparse Vector Backfill** (`backfill_sparse.py`)
   - Model: `Qdrant/bm25` (via fastembed)
   - Method: Scroll API, fetch existing points, generate sparse vectors, update
   - Batch size: 200 chunks
   - Evidence: `scripts/backfill_sparse.py:1-80`

---

### 2.2.2 Vector Database Configuration

**Database:** Qdrant (local, persistent)  
**Path:** `data/qdrant_db/`  
**Storage:** File-based (SQLite/RocksDB backend)  
**Collection:** `legal_documents`

**Vector Configuration:**
```python
# Dense vectors (semantic search)
"dense": models.VectorParams(
    size=1024,  # BGE-M3 embedding dimension
    distance=models.Distance.COSINE
)

# Sparse vectors (keyword search / BM25)
"sparse": models.SparseVectorParams()
```

**Evidence:** `scripts/setup_qdrant.py:31-46`, BGE-M3 dimension confirmed at line 18

**Index Type:** HNSW (Qdrant default for COSINE distance)  
**No custom index parameters found** (using Qdrant defaults)

**Payload Schema (Observed):**
```json
{
    "text": "string (chunk content)",
    "document_id": "string",
    "court": "string",
    "year": "integer",
    "case_name": "string",
    "judgment_date": "string",
    "citation": "string",
    "source": "string",
    "document_type": "string",
    "legal_section": "string (FACTS, LAW, JUDGMENT, etc.)",
    "chunk_id": "string"
}
```

**Evidence:** Chunk sample from `data/processed/chunks.jsonl`

---

### 2.2.3 Retrieval Pipeline

**Class:** `LegalRetriever` in `scripts/retrieval_pipeline.py`

**Stage 1: Query Encoding**

1. **Dense Encoding**
   - Model: `BAAI/bge-m3` (1024-dim)
   - Normalization: Enabled
   - Time: ~0.5-1s (CPU)
   - Code: `retrieval_pipeline.py:34-42`

2. **Sparse Encoding**
   - Model: `Qdrant/bm25` (via fastembed)
   - Output: `SparseVector(indices, values)`
   - Time: ~0.3-0.5s (CPU)
   - Code: `retrieval_pipeline.py:44-51`

**Stage 2: Hybrid Search**

- Method: Reciprocal Rank Fusion (RRF)
- Qdrant API: `query_points()` with prefetch
- Dense prefetch: top-20 by cosine similarity
- Sparse prefetch: top-20 by sparse inner product
- Fusion: RRF combines both rankings
- Result: Top-20 candidates
- Time: ~0.5-1s
- Code: `retrieval_pipeline.py:53-65`

**Stage 3: Cross-Encoder Reranking**

- Model: `BAAI/bge-reranker-base` (cross-encoder)
- Input: `[query, document_text[:512]]` pairs (truncated to 512 chars)
- Batch size: 16 pairs
- Output: Relevance scores for each pair
- Sorting: Descending by rerank score
- Result: Top-5 or top-8 (configurable `final_k`)
- Time: ~10-12s (CPU, 20 documents), was ~24s before optimization
- Code: `retrieval_pipeline.py:75-102`

**Evidence:** Full implementation in `scripts/retrieval_pipeline.py:11-105`, optimization notes in `PERFORMANCE_OPTIMIZATION.md`

---

### 2.2.4 Generation Pipeline

**Model:** Qwen3:4b (4 billion parameters)  
**Deployment:** Local via Ollama (http://localhost:11434)  
**Inference:** CPU-only (no GPU acceleration found in code)

**Context Assembly:**
- Top-K chunks (K=5 default in API, K=8 in CLI)
- Text truncation: 500 chars per chunk (for prompt size control)
- Metadata included: case_name, court, year, citation, page, doc_id

**Prompt Structure:**
```
System: "You are an Indian legal assistant. Answer from provided sources only.
Format: ## Summary | ## Analysis | ## Laws | ## Cases | ## Sources"

Question: {query}

SOURCES:
--- SOURCE 1 ---
Case: {case_name} | Court: {court} | Year: {year}
Citation: {citation} | Page: {page} | Doc: {doc_id}
Text: {text[:500]}...

--- SOURCE 2 ---
...
```

**Evidence:** `scripts/llm_generator.py:38-145`

**Generation Parameters:**
```python
{
    "model": "qwen3:4b",
    "temperature": 0.1,      # Low for factual accuracy
    "num_predict": 1500,     # Max output tokens
    "num_ctx": 4096,         # Context window
    "top_k": 20,
    "top_p": 0.85,
    "repeat_penalty": 1.1,
    "num_thread": 8          # CPU threads
}
```

**Evidence:** `scripts/llm_generator.py:54-61`

**Streaming:** Supported via `/api/ask-stream` endpoint  
**Time:** ~3-7s per generation (CPU, varies by response length)

---

### 2.2.5 API Layer

**Framework:** FastAPI  
**File:** `api/main.py`

**Endpoints:**

1. **`GET /api/health`**
   - Returns: `{"status": "ok", "retriever_loaded": bool}`
   - Purpose: Health check

2. **`POST /api/ask`**
   - Input: `{"query": "string (1-2000 chars)"}`
   - Process: Retrieve (initial_k=20, final_k=5) → Generate
   - Output: `{"query": str, "answer": str, "sources": [...]}`
   - Sources include: document_id, case_name, citation, page, rerank_score

3. **`POST /api/ask-stream`**
   - Same input as `/api/ask`
   - Output: NDJSON stream
   - Events: `{"type": "sources", "sources": [...]}`, `{"type": "thinking", "content": "..."}`, `{"type": "response", "content": "..."}`, `{"type": "done"}`
   - Purpose: Real-time progress feedback

4. **`GET /`**
   - Serves static files from `frontend/`
   - Main file: `frontend/index.html`

**Evidence:** `api/main.py:1-125`

**CORS:** Enabled for all origins (development mode)  
**Model Loading:** On startup event (`@app.on_event("startup")`)  
**First-time latency:** ~60s (model loading)

---

## 2.3 Technology Stack

| Component | Technology | Version/Details |
|-----------|-----------|-----------------|
| Language | Python | 3.8+ (3.10/3.11 recommended) |
| PDF Extraction | PyMuPDF (`fitz`) | - |
| Text Chunking | LangChain Text Splitters | `RecursiveCharacterTextSplitter` |
| Tokenizer | tiktoken | OpenAI's tokenizer |
| Dense Embeddings | sentence-transformers | `BAAI/bge-m3` (1024-dim) |
| Sparse Embeddings | fastembed | `Qdrant/bm25` |
| Reranker | sentence-transformers | `BAAI/bge-reranker-base` (CrossEncoder) |
| Vector Database | Qdrant | Local/persistent mode |
| LLM | Ollama | Qwen3:4b (4B params, local) |
| API Framework | FastAPI | - |
| Frontend | Vanilla HTML/CSS/JS | Single-page app |
| Process Pool | Python concurrent.futures | `ProcessPoolExecutor` |

**Evidence:** Import statements across all scripts, model identifiers in code

---

## 2.4 Data Flow (End-to-End)

### Indexing Time (One-Time)
```
Raw PDFs (data/raw/*.tar)
  → Extraction (PyMuPDF)
  → Cleaning (regex)
  → Chunking (structure-aware, 800 tokens, 100 overlap)
  → Metadata attachment
  → Master JSONL compilation
  → Dense embedding (BGE-M3)
  → Qdrant ingestion
  → Sparse backfill (BM25)
  → Vector DB ready (95,185 chunks)
```

### Query Time (Per Request)
```
User Query
  ↓ [Dense: BGE-M3, ~0.5-1s]
  ↓ [Sparse: BM25, ~0.3-0.5s]
  ↓
Qdrant Hybrid Search (RRF fusion)
  ↓ [Retrieve top-20, ~0.5-1s]
  ↓
Cross-Encoder Reranking (BAAI/bge-reranker-base)
  ↓ [Rerank 20→5, ~10-12s CPU]
  ↓
Top-5 Chunks + Metadata
  ↓
Prompt Construction (truncate to 500 chars/chunk)
  ↓
Qwen3:4b Generation (Ollama API)
  ↓ [Generate, ~3-7s CPU]
  ↓
Structured Answer + Citations
  ↓
JSON Response to Client
```

**Total Time (After Optimization):** 16-20 seconds per query (CPU-only)

**Evidence:** Timing logs in code, performance analysis in `PERFORMANCE_OPTIMIZATION.md`

---

## 2.5 Configuration Parameters

### Chunking
- `chunk_size`: 800 tokens (default)
- `chunk_overlap`: 100 tokens (default)
- Configurable via CLI: `--chunk-size`, `--chunk-overlap`

### Retrieval
- `initial_k`: 20 (hybrid search candidates)
- `final_k`: 5 (API) or 8 (CLI) (reranked results)
- Reranker batch size: 16
- Text truncation for reranking: 512 chars

### Generation
- Model: `qwen3:4b`
- Temperature: 0.1
- Max tokens: 1500
- Context window: 4096
- CPU threads: 8

### Database
- Collection: `legal_documents`
- Distance metric: COSINE
- Dense dimension: 1024
- Sparse: dynamic (BM25)

**Evidence:** Default values in script argument parsers and function definitions

---

## 2.6 Hardware Requirements (Observed)

**Current Deployment (CPU-Only):**
- RAM: ~8GB (for models in memory)
- Storage: ~3-5GB (HuggingFace model cache) + ~2GB (Qdrant DB) + ~1.8GB (raw corpus)
- CPU: Multi-core recommended (8+ threads for generation)
- GPU: None (not utilized, even if available)

**Performance Implications:**
- Model loading: ~60s (one-time)
- Query latency: 16-20s (slower than GPU would be)

**Evidence:** `CLAUDE.md:124`, `PERFORMANCE_OPTIMIZATION.md:220-235`

---

## 2.7 Reproducibility Requirements

### Software Versions
- Python 3.8+
- Dependencies: No `requirements.txt` found in repo (missing)
- Models: Specific versions not pinned (downloads latest from HuggingFace)

### Random Seeds
- **Not found:** No random seed setting in retrieval or generation code
- Qwen3:4b temperature: 0.1 (low, but not deterministic without seed)

### Data Versions
- Corpus: TAR archives dated 2026-01-15 (2020-2024) and 2026-04-11 (2025)
- No version tracking for extracted/processed data

**Reproducibility Status:** **Partial** (models specified, but no version pinning, no random seeds, no requirements.txt)

---

## 2.8 Known Issues and Limitations

### Implementation Gaps
1. **No requirements.txt** in root directory (dependencies not pinned)
2. **Metadata quality issues:** Many chunks have fallback values (year=2023, case_name="Unknown Case")
3. **No GPU utilization:** CPU-only despite performance bottleneck
4. **No query preprocessing:** No spell-check, query expansion, or legal terminology normalization
5. **No result caching:** Every query re-runs full pipeline
6. **No error recovery:** If Ollama crashes mid-query, no fallback

### Performance Bottlenecks
1. **Reranking:** 10-12s for 20 documents (CPU cross-encoder)
2. **Model loading:** 60s at startup (loads 3 models: dense, sparse, reranker)
3. **Generation:** 3-7s (local 4B model, CPU-only)

**Evidence:** `PERFORMANCE_OPTIMIZATION.md`, timing logs in code, manual testing notes in docs

---

## 2.9 Dependencies (Reconstructed from Imports)

**Core:**
- `sentence-transformers` (embeddings, reranker)
- `fastembed` (sparse embeddings)
- `qdrant-client` (vector database)
- `requests` (Ollama API calls)
- `fastapi` (API framework)
- `uvicorn` (ASGI server)
- `pydantic` (request validation)

**Data Processing:**
- `pymupdf` / `fitz` (PDF extraction)
- `langchain-text-splitters` (chunking)
- `tiktoken` (tokenization)
- `python-dotenv` (environment variables)

**Standard Library:**
- `pathlib`, `json`, `time`, `re`, `logging`, `argparse`, `concurrent.futures`, `asyncio`

**Evidence:** Import statements in all Python files

**Note:** No `requirements.txt` file found—this is a limitation for reproducibility.

---

## 2.10 Architecture Decisions (Verified)

### Why BGE-M3?
- Multilingual model (handles Indian English + legal terminology)
- 1024-dim (balance of capacity and speed)
- Open-source, widely used in IR research

### Why Hybrid Retrieval?
- Dense: Handles semantic queries ("What happens if...")
- Sparse: Handles exact matches ("Section 304A")
- RRF Fusion: Combines both without tuning weights

### Why Cross-Encoder Reranking?
- Bi-encoder (BGE-M3) encodes query and document separately (fast, less accurate)
- Cross-encoder scores query-document pairs jointly (slow, more accurate)
- Two-stage: Bi-encoder for recall, cross-encoder for precision

### Why Qwen3:4b?
- Small enough to run on CPU
- Better than 1B models, faster than 7B+ models
- Local deployment (privacy, no API costs)

### Why Qdrant?
- Supports hybrid search natively (dense + sparse)
- Local deployment (no cloud dependencies)
- Python client well-documented

**Evidence:** Design rationale implied by implementation choices, performance trade-offs documented

---

## 2.11 Changes and Migrations

### LLM Migration (Oct 11, 2026)
- **Before:** Google Gemini API (cloud, requires API key)
- **After:** Qwen3:4b via Ollama (local, no API key)
- **Reason:** Privacy, cost, offline capability
- **Trade-off:** Slower generation (3-7s vs 2-3s), possibly lower quality

**Evidence:** `LLM_MIGRATION.md`, `.env` comments

### Performance Optimization (Aug 26, 2026)
- Reduced `initial_k` from 30 → 20
- Added batch processing to reranker
- Truncated text for reranking (512 chars)
- Result: 30-35s → 16-20s per query

**Evidence:** `PERFORMANCE_OPTIMIZATION.md`, git commit dates in docs

---

## 2.12 Architecture Diagram (Verified)

```
┌─────────────────────────────────────────────────────────┐
│  INDEXING PIPELINE (One-Time)                           │
├─────────────────────────────────────────────────────────┤
│  Raw PDFs (1.8GB, 2020-2025)                            │
│    ↓ PyMuPDF extraction                                 │
│  Text Files (4,833 docs)                                │
│    ↓ Regex cleaning                                     │
│  Cleaned Text                                           │
│    ↓ Legal-aware chunking (800 tokens, 100 overlap)    │
│  Chunks (95,185) + Metadata                             │
│    ↓ BGE-M3 embedding + BM25 sparse                     │
│  Qdrant Vector DB (1024-dim dense + sparse)            │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  QUERY PIPELINE (Real-Time)                             │
├─────────────────────────────────────────────────────────┤
│  User Query                                             │
│    ↓                                                    │
│  ┌─────────────┐      ┌─────────────┐                 │
│  │ BGE-M3      │      │ BM25        │                 │
│  │ Dense       │      │ Sparse      │                 │
│  │ (~0.5-1s)   │      │ (~0.3-0.5s) │                 │
│  └─────────────┘      └─────────────┘                 │
│         │                     │                         │
│         └──────────┬──────────┘                         │
│                    ↓                                    │
│  ┌──────────────────────────────────┐                  │
│  │ Qdrant Hybrid Search (RRF)       │                  │
│  │ Retrieve Top-20 (~0.5-1s)        │                  │
│  └──────────────────────────────────┘                  │
│                    ↓                                    │
│  ┌──────────────────────────────────┐                  │
│  │ Cross-Encoder Reranking          │                  │
│  │ (BAAI/bge-reranker-base)         │                  │
│  │ 20 docs → Top-5 (~10-12s CPU)    │                  │
│  └──────────────────────────────────┘                  │
│                    ↓                                    │
│  Top-5 Chunks + Metadata                               │
│                    ↓                                    │
│  ┌──────────────────────────────────┐                  │
│  │ Prompt Construction              │                  │
│  │ (Truncate to 500 chars/chunk)    │                  │
│  └──────────────────────────────────┘                  │
│                    ↓                                    │
│  ┌──────────────────────────────────┐                  │
│  │ Qwen3:4b Generation (Ollama)     │                  │
│  │ (~3-7s CPU)                      │                  │
│  └──────────────────────────────────┘                  │
│                    ↓                                    │
│  Structured Answer + Citations                         │
│                    ↓                                    │
│  FastAPI Response (JSON)                               │
└─────────────────────────────────────────────────────────┘

Total Latency: ~16-20s (CPU-only, after optimization)
```

---

## 2.13 Next Steps for Architecture Analysis

1. **Profile actual memory usage** during query execution
2. **Measure GPU speedup potential** (if hardware available)
3. **Identify caching opportunities** (query cache, embedding cache)
4. **Analyze failure modes** (what breaks the pipeline?)
5. **Document model versions** (create frozen model manifest)
