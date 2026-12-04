@echo off
title Legal RAG System - Startup Script

echo ========================================================================
echo   Legal RAG System - Quick Start (Windows)
echo ========================================================================
echo.

rem Check if we are in legal-rag directory
if not exist "api\main.py" (
    echo Error: Please run this script from the legal-rag directory
    echo Example: cd legal-rag ^& start.bat
    pause
    exit /b 1
)

rem Check virtual environment
if not exist ".venv" (      
    echo Virtual environment not found. Creating one...
    python -m venv .venv
    echo Virtual environment created.
)

rem Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate.bat

rem Check if Ollama is running
echo Checking Ollama status...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo Warning: Ollama is not running!
    echo Please start Ollama first:
    echo 1. Open a new terminal
    echo 2. Run: ollama serve
    echo 3. Then run this script again
    echo.
    echo Or if Ollama is running, make sure qwen3:4b is available:
    echo    ollama pull qwen3:4b
    pause
    exit /b 1
)

rem Verify qwen3:4b model is available
echo Verifying qwen3:4b model...
curl -s http://localhost:11434/api/tags | findstr /C:"qwen3:4b" >nul
if %errorlevel% neq 0 (
    echo.
    echo Warning: qwen3:4b model not found!
    echo Please pull the model first:
    echo    ollama pull qwen3:4b
    pause
    exit /b 1
)

echo.
echo ========================================================================
echo   Starting Legal RAG System Server
echo ========================================================================
echo.
echo Starting FastAPI server...
echo - Backend API: http://localhost:8000/api
echo - Frontend UI:  http://localhost:8000
echo.
echo First-time startup takes ~60 seconds (loading AI models)
echo.
echo Press CTRL+C to stop the server
echo.
echo ========================================================================
echo.

uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
pause
