# Legal RAG System - Usage Guide

## Overview
The Legal RAG System provides two ways to interact with the legal question-answering system:
1. **Interactive CLI Mode** (recommended for testing and asking multiple questions)
2. **FastAPI Web Service** (for production and web applications)

---

## 🚀 Interactive CLI Mode

### Running the Interactive CLI

```bash
cd legal-rag
python scripts/llm_generator.py
```

### What happens:
1. **First-time load** (~60 seconds):
   - Loads Dense Embedding Model (BAAI/bge-m3)
   - Loads Sparse Embedding Model (Qdrant/bm25)
   - Loads Cross-Encoder Reranker (BAAI/bge-reranker-base)

2. **After models are loaded**:
   - You can ask unlimited questions without reloading models
   - Each question takes only ~2-5 seconds (retrieval + generation)
   - Models stay in memory until you exit

### Example Session:

```
LEGAL RAG SYSTEM - Interactive Mode
======================================================================

Loading embedding models and reranker (this takes ~60 seconds)...
Please wait...

Loading Dense Embedding Model (BAAI/bge-m3)...
Loading Sparse Embedding Model (Qdrant/bm25)...
Loading Cross-Encoder Reranker (BAAI/bge-reranker-base)...
Connecting to Qdrant at data/qdrant_db...

======================================================================
✓ Models loaded successfully!
======================================================================

You can now ask legal questions.
Type 'exit', 'quit', or 'q' to exit.

🔍 Ask a legal question: What are the consequences for drink and drive offense in India?

1. Retrieving & Reranking...
Pipeline completed in 2.34 seconds.

2. Generating Answer with Citations...
Sending structured context to Gemini API...

======================================================================
ANSWER
======================================================================
[Answer with citations will appear here]
======================================================================

🔍 Ask a legal question: What is Section 304A about?

[Process repeats - models are already loaded, so this is fast!]

🔍 Ask a legal question: exit

Exiting... Thank you for using Legal RAG System!
Connection closed. Goodbye!
```

### Commands:
- `exit` - Exit the program
- `quit` - Exit the program
- `q` - Exit the program
- `Ctrl+C` - Force exit

---

## 🌐 FastAPI Web Service

### Running the API Server

```bash
cd legal-rag
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

### Features:
- Models load once at startup
- Serves multiple requests without reloading
- RESTful API endpoints

### Endpoints:

#### Health Check
```bash
GET /api/health
```

#### Ask a Question
```bash
POST /api/ask
Content-Type: application/json

{
  "query": "What are the consequences for drink and drive offense in India?"
}
```

---

## 🧪 Testing Retrieval Pipeline Only

If you want to test just the retrieval (without LLM generation):

```bash
cd legal-rag
python scripts/retrieval_pipeline.py
```

This will:
- Load the same models once
- Let you test search queries interactively
- Show the top 8 retrieved chunks with scores

---

## ⚙️ Environment Setup

Make sure your `.env` file contains:

```
GEMINI_API_KEY=your_api_key_here
```

---

## 📊 Performance Comparison

| Method | First Question | Subsequent Questions |
|--------|---------------|---------------------|
| **Old** (run script each time) | ~60 seconds | ~60 seconds (reloads!) |
| **New** (interactive mode) | ~60 seconds | ~2-5 seconds ✓ |
| **FastAPI** (web service) | ~60 seconds (startup) | ~2-5 seconds ✓ |

---

## 💡 Tips

1. **For development/testing**: Use interactive CLI mode
2. **For production**: Use FastAPI web service
3. **For debugging retrieval**: Use `retrieval_pipeline.py` interactive mode
4. Keep the interactive session running to avoid reloading models

---

## 🐛 Troubleshooting

**Q: Models take too long to load**
- This is normal for the first load (~60 seconds)
- Once loaded, keep the session running to avoid reloading

**Q: Getting errors about missing models**
- Check internet connection (models download on first run)
- Models are cached in `~/.cache/huggingface/`

**Q: Out of memory**
- Close other applications
- Consider using smaller models (requires code changes)

**Q: GEMINI_API_KEY error**
- Make sure `.env` file exists in `legal-rag/` directory
- Check that `GEMINI_API_KEY` is set correctly
