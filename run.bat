@echo off
echo Starting Legal RAG System...
echo.
echo Make sure Ollama is running in another terminal!
echo.
echo Server will be available at:
echo   http://localhost:8000
echo.
echo Press CTRL+C to stop
echo.
cd /d "%~dp0"
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
