# Quick Test Guide

## If application is not working, follow these steps:

### 1. Check Ollama is running
```bash
ollama list
```
Should show `qwen3:4b`

If Ollama not running:
```bash
ollama serve
```

### 2. Test imports
```bash
cd E:/LEAGL_RAG_SYSTEM/legal-rag
python -c "from api.main import app; print('OK')"
```

### 3. Check for Qdrant database
```bash
ls data/qdrant_db/
```
Should show database files. If missing, you need to run ingestion scripts first.

### 4. Start server with debug
```bash
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000 --log-level debug
```

### 5. Test health endpoint
Open another terminal:
```bash
curl http://localhost:8000/api/health
```

Should return:
```json
{"status": "ok", "retriever_loaded": true}
```

### 6. Common errors and fixes

**Error: "Retriever is still loading"**
- Wait 60 seconds for models to load
- Check `data/qdrant_db/` exists

**Error: "Ollama not running"**
- Start Ollama: `ollama serve`
- Verify: `curl http://localhost:11434/api/tags`

**Error: Import errors**
- Activate venv: `.venv\Scripts\activate`
- Install deps: `pip install fastapi uvicorn qdrant-client sentence-transformers requests python-dotenv`

**Error: Port 8000 in use**
- Use different port: `uvicorn api.main:app --port 8001`

**Error: Module not found**
- Check you're in legal-rag directory
- Check virtual environment is activated

### 7. Test with test-start.bat
```bash
test-start.bat
```

This will check each component and tell you what's wrong.

### 8. Frontend not loading
- Make sure server is running first
- Open browser: http://localhost:8000
- Check browser console (F12) for errors
- Try: http://localhost:8000/api/health first

### 9. Still not working?

Tell me:
1. What command did you run?
2. What error message did you see?
3. Output of: `python --version`
4. Output of: `ollama list`
5. Does `data/qdrant_db/` folder exist?
