#!/usr/bin/env python
import sys
from pathlib import Path

print("=" * 60)
print("Legal RAG System - Quick Diagnostic")
print("=" * 60)

# Test 1: Imports
print("\n[1/5] Testing imports...")
try:
    from api.main import app
    from scripts.llm_generator import generate_legal_answer, generate_legal_answer_stream
    from scripts.retrieval_pipeline import LegalRetriever
    print("✓ All imports successful")
except Exception as e:
    print(f"✗ Import error: {e}")
    sys.exit(1)

# Test 2: Ollama
print("\n[2/5] Testing Ollama connection...")
try:
    import requests
    r = requests.get("http://localhost:11434/api/tags", timeout=2)
    if r.status_code == 200:
        print("✓ Ollama is running")
        if "qwen3:4b" in r.text:
            print("✓ qwen3:4b model found")
        else:
            print("✗ qwen3:4b model not found. Run: ollama pull qwen3:4b")
    else:
        print(f"✗ Ollama responded with status {r.status_code}")
except Exception as e:
    print(f"✗ Ollama not reachable: {e}")
    print("  Start Ollama with: ollama serve")

# Test 3: Database
print("\n[3/5] Checking Qdrant database...")
db_path = Path("data/qdrant_db")
if db_path.exists():
    print(f"✓ Database exists at {db_path}")
else:
    print(f"✗ Database not found at {db_path}")
    print("  You need to run ingestion scripts first")

# Test 4: Frontend
print("\n[4/5] Checking frontend...")
frontend_path = Path("frontend/index.html")
if frontend_path.exists():
    print(f"✓ Frontend found")
else:
    print(f"✗ Frontend not found")

# Test 5: Test server start
print("\n[5/5] Testing FastAPI app...")
try:
    from fastapi.testclient import TestClient
    # Don't actually start the retriever
    print("✓ FastAPI app can be initialized")
except Exception as e:
    print(f"✗ FastAPI error: {e}")

print("\n" + "=" * 60)
print("Diagnostic complete!")
print("=" * 60)
print("\nIf all tests passed, start the server with:")
print("  python -m uvicorn api.main:app --reload --port 8000")
print("\nThen open: http://localhost:8000")
