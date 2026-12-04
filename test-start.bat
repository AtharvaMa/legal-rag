@echo off
echo ========================================
echo Testing Legal RAG System
echo ========================================
echo.

echo [1/4] Checking Python...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python not found
    pause
    exit /b 1
)

echo.
echo [2/4] Checking Ollama...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Ollama not running
    echo Please start Ollama first: ollama serve
    pause
    exit /b 1
)
echo Ollama is running

echo.
echo [3/4] Checking imports...
cd /d "%~dp0"
python -c "from api.main import app; from scripts.llm_generator import generate_legal_answer, generate_legal_answer_stream; print('All imports OK')"
if %errorlevel% neq 0 (
    echo ERROR: Import failed
    pause
    exit /b 1
)

echo.
echo [4/4] Starting server...
echo Server will start on http://localhost:8000
echo Press CTRL+C to stop
echo.
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
pause
