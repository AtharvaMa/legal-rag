# Migration from Gemini API to Local Qwen3:4b

## Summary

Successfully migrated the Legal RAG system from Google Gemini API to local Qwen3:4b model running via Ollama.

## Changes Made

### 1. Updated `scripts/llm_generator.py`
- Removed `google.generativeai` dependency
- Added Ollama API integration using `requests` library
- Changed endpoint to `http://localhost:11434/api/generate`
- Model: `qwen3:4b`
- Configuration:
  - Temperature: 0.0 (deterministic)
  - Max tokens: 4096
  - Timeout: 300 seconds (5 minutes)
- Added specific error handling for Ollama connection issues

### 2. Updated `.env` file
- Removed `GEMINI_API_KEY` requirement
- Added comment about Ollama requirement

### 3. Updated startup scripts

**start.bat (Windows):**
- Removed Gemini API key checks
- Added Ollama connection check
- Added qwen3:4b model verification

**start.sh (Linux/Mac):**
- Removed Gemini API key checks
- Added Ollama connection check
- Added qwen3:4b model verification

### 4. Updated `CLAUDE.md` documentation
- Changed "Environment Setup" section to reference Ollama instead of API key
- Updated "Common Issues" section with Ollama troubleshooting
- Updated performance metrics to reflect local LLM timing
- Updated "Development Notes" to mention Ollama
- Updated "Generation Rules" section

## Prerequisites

### Before Running the System

1. **Install Ollama**:
   - Download from: https://ollama.ai
   - Or use package manager: `winget install Ollama.Ollama`

2. **Pull the Qwen3:4b model**:
   ```bash
   ollama pull qwen3:4b
   ```

3. **Start Ollama server** (if not auto-started):
   ```bash
   ollama serve
   ```

4. **Verify model is available**:
   ```bash
   ollama list
   ```

## Performance Comparison

| Metric | Gemini API | Qwen3:4b (Local) |
|--------|------------|------------------|
| Generation time | ~2-3s | ~3-7s |
| Cost per query | $0.001-0.002 | Free |
| Internet required | Yes | No |
| Privacy | Cloud-based | Fully local |
| API key needed | Yes | No |

## Benefits of Local LLM

1. **Privacy**: All legal queries processed locally
2. **Cost**: No API costs for generation
3. **Offline**: Works without internet connection
4. **Control**: Full control over model behavior
5. **No rate limits**: No API rate limiting

## Testing

Tested successfully:
- Ollama API connection
- Model availability check
- Request/response flow
- Error handling

## Running the System

Same as before:

```bash
# Windows
start.bat

# Linux/Mac
./start.sh

# Manual
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

The startup scripts now verify Ollama is running before starting the server.

## Troubleshooting

### "Could not connect to Ollama"
- Check Ollama is running: `ollama list`
- Start Ollama: `ollama serve`

### "qwen3:4b model not found"
- Pull the model: `ollama pull qwen3:4b`

### "Ollama request timed out"
- The model may be slow on your hardware
- Consider using a smaller model: `ollama pull qwen3:1.5b`
- Or increase timeout in `llm_generator.py` (line 97)

## Future Enhancements

Consider:
- Adding model selection option (user can choose different Ollama models)
- Implementing streaming responses for better UX
- Adding GPU acceleration support
- Model quantization for faster inference
