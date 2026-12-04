#!/usr/bin/env python3
"""
Quick start script for Legal RAG System
Checks all dependencies and starts the server
"""
import sys
import subprocess
from pathlib import Path

def check_ollama():
    """Check if Ollama is running"""
    try:
        import requests
        r = requests.get("http://localhost:11434/api/tags", timeout=2)
        if r.status_code == 200 and "qwen3:4b" in r.text:
            print("[OK] Ollama and qwen3:4b ready")
            return True
        else:
            print("[ERROR] qwen3:4b not found. Run: ollama pull qwen3:4b")
            return False
    except:
        print("[ERROR] Ollama not running. Start with: ollama serve")
        return False

def check_database():
    """Check if Qdrant database exists"""
    db_path = Path("data/qdrant_db")
    if db_path.exists():
        print("[OK] Qdrant database found")
        return True
    else:
        print("[ERROR] Database not found. Run ingestion scripts first.")
        return False

def main():
    print("=" * 60)
    print("Legal RAG System - Startup Check")
    print("=" * 60)
    print()

    # Check dependencies
    all_ok = True
    all_ok &= check_ollama()
    all_ok &= check_database()

    print()

    if not all_ok:
        print("Fix the issues above before starting the server.")
        return 1

    print("All checks passed! Starting server...")
    print()
    print("Server will be available at: http://localhost:8000")
    print("Press CTRL+C to stop")
    print()

    # Start server
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "api.main:app",
            "--reload",
            "--host", "0.0.0.0",
            "--port", "8000"
        ])
    except KeyboardInterrupt:
        print("\nServer stopped.")
        return 0

if __name__ == "__main__":
    sys.exit(main())
