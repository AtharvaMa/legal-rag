# 🚀 Legal RAG System - Complete Setup & Run Guide

## 📋 Table of Contents
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Usage Examples](#usage-examples)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8+** (Recommended: Python 3.10 or 3.11)
- **pip** (Python package manager)
- **Git** (for cloning the repository)
- **Google Gemini API Key** (Get it from [Google AI Studio](https://makersuite.google.com/app/apikey))

---

## Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd LEAGL_RAG_SYSTEM/legal-rag
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment

# On Windows (Git Bash):
source .venv/Scripts/activate

# On Windows (PowerShell):
.venv\Scripts\Activate.ps1

# On Linux/Mac:
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Download Required Models (First Time Only)

The following models will download automatically on first run (~3-5 GB):
- **BAAI/bge-m3** (Dense Embeddings)
- **Qdrant/bm25** (Sparse Embeddings)
- **BAAI/bge-reranker-base** (Reranker)

---

## Configuration

### 1. Set Up Environment Variables

Create a `.env` file in the `legal-rag` directory:

```bash
# In legal-rag directory
touch .env
```

Add your Gemini API key:

```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

**How to get Gemini API Key:**
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key and paste it in your `.env` file

### 2. Verify Qdrant Database

Make sure your Qdrant database exists at:
```
legal-rag/data/qdrant_db/
```

If you haven't created the database yet, run the ingestion scripts first (see project setup documentation).

---

## Running the Application

You have **3 ways** to run the Legal RAG System:

### ✅ Option 1: Full-Stack Web Application (Recommended)

This runs the backend API server + frontend web interface together.

#### Step 1: Start the Backend Server

```bash
# Make sure you're in the legal-rag directory
cd legal-rag

# Make sure virtual environment is activated
source .venv/Scripts/activate  # Windows Git Bash
# OR
.venv\Scripts\Activate.ps1      # Windows PowerShell

# Start FastAPI server
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatMonitor
Loading Dense Embedding Model (BAAI/bge-m3)...
Loading Sparse Embedding Model (Qdrant/bm25)...
Loading Cross-Encoder Reranker (BAAI/bge-reranker-base)...
Connecting to Qdrant at data/qdrant_db...
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

⏱️ **First-time startup takes ~60 seconds** (loading AI models)

#### Step 2: Access the Web Interface

Open your browser and go to:
```
http://localhost:8000
```

The frontend will automatically load and connect to the backend API!

---

### ✅ Option 2: Interactive CLI Mode

This runs a command-line interface where you can ask multiple questions without reloading models.

```bash
# Make sure you're in the legal-rag directory
cd legal-rag

# Activate virtual environment
source .venv/Scripts/activate

# Run interactive CLI
python scripts/llm_generator.py
```

**Expected Output:**
```
======================================================================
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

🔍 Ask a legal question:
```

**Now you can ask unlimited questions!** Each subsequent question takes only 2-5 seconds.

**Example Session:**
```
🔍 Ask a legal question: What are the consequences for drink and drive offense in India?

1. Retrieving & Reranking...
Pipeline completed in 2.34 seconds.

2. Generating Answer with Citations...
======================================================================
ANSWER
======================================================================
[Your answer with citations appears here]
======================================================================

🔍 Ask a legal question: What is Section 304A about?
[Answers instantly without reloading models!]

🔍 Ask a legal question: exit
Exiting... Thank you for using Legal RAG System!
Connection closed. Goodbye!
```

---

### ✅ Option 3: Test Retrieval Only (No LLM)

This mode tests only the retrieval pipeline without calling the Gemini API.

```bash
cd legal-rag
source .venv/Scripts/activate
python scripts/retrieval_pipeline.py
```

---

## Usage Examples

### Web Interface Usage

1. **Open the frontend:** `http://localhost:8000`
2. **Click on example questions** (chips at the top) or type your own
3. **Click "Search Legal Corpus"**
4. **View the answer** with cited sources below

### API Usage (cURL)

```bash
# Health check
curl http://localhost:8000/api/health

# Ask a question
curl -X POST http://localhost:8000/api/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the consequences for drink and drive offense in India?"}'
```

### API Usage (Python)

```python
import requests

url = "http://localhost:8000/api/ask"
data = {
    "query": "What are the consequences for drink and drive offense in India?"
}

response = requests.post(url, json=data)
result = response.json()

print("Answer:", result["answer"])
print("Sources:", result["sources"])
```

---

## Project Structure

```
legal-rag/
├── api/
│   └── main.py              # FastAPI backend server
├── scripts/
│   ├── llm_generator.py     # Interactive CLI + LLM generation
│   ├── retrieval_pipeline.py # Retrieval & reranking logic
│   └── ...                  # Other utility scripts
├── frontend/
│   └── index.html           # Web UI (served by FastAPI)
├── data/
│   └── qdrant_db/           # Vector database
├── .env                     # Environment variables (API keys)
├── requirements.txt         # Python dependencies
└── USAGE.md                 # This guide
```

---

## Troubleshooting

### Issue: Models take too long to load
**Solution:** This is normal for the first load (~60 seconds). Once loaded, keep the session running.

### Issue: "GEMINI_API_KEY not found"
**Solution:** 
1. Check that `.env` file exists in `legal-rag/` directory
2. Verify `GEMINI_API_KEY=your_key_here` is set correctly (no spaces around `=`)
3. Restart the server after adding the key

### Issue: "Module not found" errors
**Solution:**
```bash
# Make sure virtual environment is activated
source .venv/Scripts/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Connection refused" on frontend
**Solution:**
- Make sure backend server is running on port 8000
- Check firewall/antivirus isn't blocking port 8000
- Try accessing `http://127.0.0.1:8000` instead of `localhost`

### Issue: Port 8000 already in use
**Solution:**
```bash
# Use a different port
uvicorn api.main:app --reload --host 0.0.0.0 --port 8001

# Then access frontend at http://localhost:8001
```

### Issue: Models not downloading
**Solution:**
- Check your internet connection
- Models download from Hugging Face (~3-5 GB total)
- Cache location: `~/.cache/huggingface/`

### Issue: Out of memory
**Solution:**
- Close other applications
- Ensure you have at least 8 GB RAM
- Consider using a machine with more RAM for production

---

## Performance Metrics

| Stage | Time (First Run) | Time (Subsequent) |
|-------|-----------------|-------------------|
| Model Loading | ~60 seconds | N/A (stays in memory) |
| Retrieval | ~1-2 seconds | ~1-2 seconds |
| Reranking | ~0.5 seconds | ~0.5 seconds |
| LLM Generation | ~1-2 seconds | ~1-2 seconds |
| **Total per question** | **~65 seconds** | **~3-5 seconds** ✓ |

---

## Additional Notes

### Running on a Remote Server

If deploying to a server:

```bash
# Use production server (gunicorn + uvicorn)
gunicorn api.main:app --workers 2 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Or use uvicorn with more workers
uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 2
```

### Environment Variables (Advanced)

```env
# Required
GEMINI_API_KEY=your_key_here

# Optional (defaults shown)
QDRANT_DB_PATH=data/qdrant_db
COLLECTION_NAME=legal_documents
DENSE_MODEL=BAAI/bge-m3
SPARSE_MODEL=Qdrant/bm25
RERANKER_MODEL=BAAI/bge-reranker-base
```

---

## Need Help?

- Check logs in the terminal where the server is running
- Ensure all prerequisites are installed
- Verify `.env` file is configured correctly
- Make sure Qdrant database exists and is populated

---

**Enjoy using the Legal RAG System! ⚖️**
