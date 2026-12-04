# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is a Legal Retrieval-Augmented Generation (RAG) system for querying Indian legal documents (statutes, Supreme Court judgments, and High Court judgments). The system uses a hybrid retrieval approach with accurate citation tracking back to source law and case law.

## Quick Start Commands

### Running the Application

```bash
# Full-stack web application (recommended)
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
# Access at: http://localhost:8000

# Or use startup scripts
./start.sh           # Linux/Mac
start.bat            # Windows

# Interactive CLI mode (no web UI, just terminal Q&A)
python scripts/llm_generator.py

# Test retrieval only (no LLM generation)
python scripts/retrieval_pipeline.py
```

### Prerequisites

1. **Python virtual environment** must be activated: `source .venv/Scripts/activate` (Windows) or `source .venv/bin/activate` (Linux/Mac)
2. **Gemini API key** must be set in `.env` file: `GEMINI_API_KEY=your_key_here`
3. **Qdrant database** must exist at `data/qdrant_db/` (run data ingestion scripts first if missing)

### Testing the API

```bash
# Health check
curl http://localhost:8000/api/health

# Query endpoint
curl -X POST http://localhost:8000/api/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the consequences for drink and drive offense in India?"}'

# Streaming endpoint (shows real-time progress)
curl -X POST http://localhost:8000/api/ask-stream \
  -H "Content-Type: application/json" \
  -d '{"query": "What is Section 304A?"}'
```

## Architecture

```
Corpus (statutes, SC/HC judgments)
  → text extraction (PyMuPDF)
  → cleaning and metadata generation
  → legal-aware chunking (500-800 tokens, 80-120 overlap)
  → dual embedding (BGE-M3 dense + sparse)
  → Qdrant vector store
  → query preprocessing
  → hybrid retrieval (dense + sparse fusion)
  → reranking (BGE cross-encoder)
  → top 5-8 chunks
  → LLM generation (Gemini via API)
  → answer with legal citations
```

### Key Components

- **Backend API**: `api/main.py` - FastAPI server with `/api/ask` and `/api/ask-stream` endpoints
- **Retrieval**: `scripts/retrieval_pipeline.py` - `LegalRetriever` class with hybrid search
- **Generation**: `scripts/llm_generator.py` - LLM answer generation with streaming support
- **Frontend**: `frontend/index.html` - Self-contained web interface
- **Data Pipeline**: Scripts in `scripts/` directory for processing legal documents

## Data Processing Pipeline

Run these scripts sequentially to process legal documents:

```bash
# 1. Extract text from PDFs
python scripts/extract_text.py --input data/raw/pdfs --output data/processed/extracted

# 2. Clean and normalize legal text
python scripts/clean_text.py --input data/processed/extracted --output data/processed/cleaned

# 3. Chunk documents (legal-aware, respects section boundaries)
python scripts/chunk_documents.py \
  --input data/processed/cleaned \
  --output data/processed/chunks \
  --chunk-size 800 \
  --chunk-overlap 120

# 4. Generate/enrich metadata
python scripts/create_metadata.py --input data/processed/chunks --output data/processed/metadata

# 5. Compile master JSONL file
python scripts/compile_master_jsonl.py --input data/processed/metadata --output data/master.jsonl

# 6. Initialize Qdrant database
python scripts/setup_qdrant.py --db-path data/qdrant_db

# 7. Ingest documents into Qdrant (batch size: 32)
python scripts/ingest_qdrant.py \
  --input data/master.jsonl \
  --db-path data/qdrant_db \
  --batch-size 32
```

Each script uses `argparse` for CLI arguments and produces logs to stdout/stderr.

## Core Retrieval Pipeline

The `LegalRetriever` class in `scripts/retrieval_pipeline.py` implements a 2-stage hybrid retrieval:

### Stage 1: Hybrid Retrieval
1. **Dense embedding** (BGE-M3): Semantic search for queries like "can police seize my vehicle"
2. **Sparse embedding** (Qdrant/BM25): Keyword search for exact terms like "Section 185 Motor Vehicles Act"
3. **Fusion**: Reciprocal Rank Fusion (RRF) combines both approaches
4. **Output**: Top 20 candidates from Qdrant

### Stage 2: Reranking
1. **Cross-encoder** (BAAI/bge-reranker-base) scores query-document pairs
2. **Output**: Top 5-8 most relevant chunks sent to LLM

Default parameters: `retrieve_and_rerank(query, initial_k=20, final_k=8)`

## LLM Generation Rules

The system uses **Google Gemini** (via API) with structured output format:

- **Simple Summary**: Plain language explanation
- **Detailed Answer**: Legal analysis
- **Related Laws & Statutes**: Relevant sections/acts
- **Real-Life Cases**: Applicable case law
- **Sources Used**: Document ID, case name, citation, page

### Critical Constraints
1. Answer **only** from retrieved sources (no external knowledge)
2. If evidence insufficient, state this explicitly
3. **Never invent** sections, cases, or citations
4. **Always cite** sources with document ID, case name, citation, page

### LLM Configuration
- Model: Google Gemini (set via `GEMINI_API_KEY` in `.env`)
- Temperature: 0.1 (low, for factual accuracy)
- Max tokens: 1500
- Streaming: Supported via `/api/ask-stream` endpoint

## Chunking Strategy

Legal documents are chunked by **structural boundaries first**, then by token limits:

1. **Legal section detection**: Looks for headers like FACTS, ISSUES, ARGUMENTS, LAW, ANALYSIS, JUDGMENT, ORDER, CONCLUSION
2. **Sub-chunking**: Each section split to max 800 tokens with 100 token overlap (configurable via `--chunk-size` and `--chunk-overlap`)
3. **Token counting**: Uses `tiktoken` for accurate token measurement
4. **Metadata preservation**: All chunks inherit parent document metadata

Output format: JSONL with `{"metadata": {...}, "text": "..."}`

Modify chunking behavior in `scripts/chunk_documents.py` by adjusting `LEGAL_HEADERS` regex or token limits.

## Performance Characteristics

| Stage | First Load | Subsequent |
|-------|-----------|------------|
| Model loading (BGE-M3, reranker) | ~60s | N/A (stays in memory) |
| Dense encoding | ~0.5-1s | ~0.5-1s |
| Sparse encoding | ~0.3-0.5s | ~0.3-0.5s |
| Qdrant query | ~0.5-1s | ~0.5-1s |
| Reranking | ~1-2s | ~1-2s |
| Gemini generation | ~1-2s | ~1-2s |
| **Total per query** | **~65s** | **~3-5s** |

Memory requirements: ~8GB RAM for embedding models

## API Endpoints

- `GET /api/health` - Health check, returns `{"status": "ok", "retriever_loaded": bool}`
- `POST /api/ask` - Query endpoint, expects `{"query": "..."}`, returns complete answer
- `POST /api/ask-stream` - Streaming query endpoint, returns NDJSON stream with thinking/response chunks
- `GET /` - Serves frontend static files from `frontend/`

## Common Issues & Solutions

### 1. Gemini API Key Issues
- **Error**: "GEMINI_API_KEY not found"
- **Solution**: Create `.env` file in `legal-rag/` directory with `GEMINI_API_KEY=your_key_here` (no spaces around `=`)
- **Get API key**: https://makersuite.google.com/app/apikey

### 2. Missing Qdrant Database
- **Error**: Collection not found or database path missing
- **Solution**: Ensure `data/qdrant_db/` exists by running data ingestion scripts (see Data Processing Pipeline above)

### 3. Model Loading Failures
- **Error**: Failed to download embedding models
- **Solution**: Check internet connection and disk space. Models cache at `~/.cache/huggingface/` (~3-5GB total)
- **Models required**: BAAI/bge-m3, Qdrant/bm25, BAAI/bge-reranker-base

### 4. Port Conflicts
- **Error**: Port 8000 already in use
- **Solution**: Use different port: `uvicorn api.main:app --reload --host 0.0.0.0 --port 8001`

### 5. Import Errors
- **Error**: ModuleNotFoundError
- **Solution**: Activate virtual environment and install dependencies:
  ```bash
  source .venv/Scripts/activate  # Windows
  pip install -r requirements.txt
  ```

### 6. Out of Memory
- **Solution**: Close other applications, ensure at least 8GB RAM available

## Modifying the System

### Change Retrieval Logic
- **File**: `scripts/retrieval_pipeline.py`
- **Class**: `LegalRetriever`
- **Methods**: `retrieve_and_rerank()` for main retrieval flow

### Change Chunking Strategy
- **File**: `scripts/chunk_documents.py`
- **Constants**: `LEGAL_HEADERS` regex pattern for section detection
- **Parameters**: `--chunk-size` and `--chunk-overlap` CLI arguments

### Change Generation Prompts
- **File**: `scripts/llm_generator.py`
- **Function**: `generate_legal_answer()` for non-streaming
- **Function**: `generate_legal_answer_stream()` for streaming
- **Variable**: `system_prompt` string

### Add New API Endpoints
- **File**: `api/main.py`
- **Framework**: FastAPI
- **Pattern**: Add new route with `@app.get()` or `@app.post()` decorator

### Modify Frontend
- **File**: `frontend/index.html`
- **Note**: Self-contained HTML/CSS/JS file

## Development Environment

- **Python**: 3.8+ required (3.10/3.11 recommended)
- **Cross-platform**: Uses `pathlib.Path` for file paths
- **Dependencies**: Listed in `requirements.txt`
- **Virtual environment**: `.venv/` directory
- **Database**: Qdrant local storage at `data/qdrant_db/`
- **LLM Provider**: Google Gemini via API (requires `GEMINI_API_KEY`)
- **Embedding models**: Auto-download from Hugging Face on first run

## Metadata Schema

Each chunk carries metadata for citation tracking:

```python
{
    "document_id": str,      # Unique document identifier
    "case_name": str,        # Case name or statute title
    "citation": str,         # Legal citation (e.g., "2023 SCC 123")
    "court": str,            # Court name (e.g., "Supreme Court of India")
    "year": int,             # Year of judgment/statute
    "page": int,             # Page number in original document
    "legal_section": str,    # Section type (FACTS, LAW, JUDGMENT, etc.)
    "chunk_id": int,         # Sequential chunk number
    "text": str,             # Chunk text content
    "document_type": str,    # "statute", "sc_judgment", "hc_judgment"
    "act": str               # Act name (for statutes)
}
```

This metadata propagates through all pipeline stages and enables accurate source citations in generated answers.

## Data Flow Summary

```
Raw PDFs (data/raw/)
  ↓ extract_text.py
Extracted JSON (data/processed/extracted/)
  ↓ clean_text.py
Cleaned text (data/processed/cleaned/)
  ↓ chunk_documents.py
Legal chunks JSONL (data/processed/chunks/)
  ↓ create_metadata.py
Enriched metadata (data/processed/metadata/)
  ↓ compile_master_jsonl.py
Master JSONL (data/master.jsonl)
  ↓ ingest_qdrant.py
Qdrant vector database (data/qdrant_db/)
  ↓ retrieval_pipeline.py (at query time)
Top relevant chunks
  ↓ llm_generator.py
Final answer with citations
```

## Important Notes

- **First-time startup**: Takes ~60 seconds to load embedding models; keep the session running to avoid reloading
- **Streaming support**: Use `/api/ask-stream` endpoint for real-time progress feedback during generation
- **Citation accuracy**: Every claim in generated answers must be traceable to a specific source chunk
- **Parallel processing**: Data ingestion scripts use process pooling for faster batch processing
- **Model caching**: Embedding models cache at `~/.cache/huggingface/`; first download requires internet
