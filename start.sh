#!/bin/bash

# Legal RAG System - Quick Start Script
# This script helps you run the project easily

set -e

echo "========================================================================"
echo "  Legal RAG System - Quick Start"
echo "========================================================================"
echo ""

# Check if we're in the correct directory
if [ ! -f "api/main.py" ]; then
    echo "❌ Error: Please run this script from the legal-rag directory"
    echo "   cd legal-rag && ./start.sh"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "⚠️  Virtual environment not found. Creating one..."
    python -m venv .venv
    echo "✓ Virtual environment created"
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source .venv/Scripts/activate || source .venv/bin/activate

# Check if Ollama is running
echo "🔄 Checking Ollama status..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo ""
    echo "❌ Ollama is not running!"
    echo "   Please start Ollama first:"
    echo "   1. Open a new terminal"
    echo "   2. Run: ollama serve"
    echo "   3. Then run this script again"
    echo ""
    echo "   Or if Ollama is running, make sure qwen3:4b is available:"
    echo "      ollama pull qwen3:4b"
    exit 1
fi

# Verify qwen3:4b model is available
echo "🔄 Verifying qwen3:4b model..."
if ! curl -s http://localhost:11434/api/tags | grep -q "qwen3:4b"; then
    echo ""
    echo "❌ qwen3:4b model not found!"
    echo "   Please pull the model first:"
    echo "      ollama pull qwen3:4b"
    exit 1
fi
echo "✓ Ollama and qwen3:4b model ready"

# Check if requirements are installed
echo "🔄 Checking dependencies..."
if ! python -c "import fastapi, qdrant_client, sentence_transformers" 2>/dev/null; then
    echo "⚠️  Dependencies not installed. Installing..."
    pip install -r requirements.txt
    echo "✓ Dependencies installed"
fi

# Check if Qdrant database exists
if [ ! -d "data/qdrant_db" ]; then
    echo ""
    echo "⚠️  Qdrant database not found at data/qdrant_db/"
    echo "   Please run the ingestion scripts first to populate the database."
    echo ""
    read -p "Do you want to continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo ""
echo "========================================================================"
echo "  Starting Legal RAG System"
echo "========================================================================"
echo ""
echo "🚀 Starting FastAPI server..."
echo "   Backend API: http://localhost:8000/api"
echo "   Frontend UI:  http://localhost:8000"
echo ""
echo "⏱️  First-time startup takes ~60 seconds (loading AI models)"
echo ""
echo "Press CTRL+C to stop the server"
echo ""
echo "========================================================================"
echo ""

# Start the server
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
