# 🚀 HOW TO START THE LEGAL RAG SYSTEM

## ⚠️ IMPORTANT: The server MUST be running for the frontend to work!

### Quick Start (Recommended):

```bash
python start_server.py
```

This will:
1. Check Ollama is running
2. Check qwen3:4b model exists
3. Check database exists
4. Start the server automatically

### Or use these alternatives:

**Option 1: Original script**
```bash
start.bat
```

**Option 2: Simple script**
```bash
run.bat
```

**Option 3: Manual**
```bash
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

---

## ✅ When Server is Running You'll See:

```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

**Then open your browser to:** http://localhost:8000

---

## 🐛 If Nothing Happens on Frontend:

### 1. **Make sure server is ACTUALLY running**
Look for the message above in your terminal. If you don't see it, the server isn't running!

### 2. **Check browser console (F12)**
- Open Developer Tools (press F12)
- Go to Console tab
- Look for errors (red text)
- Common errors:
  - `Failed to fetch` → Server not running
  - `ERR_CONNECTION_REFUSED` → Server not running
  - `404 Not Found` → Wrong URL

### 3. **Test the server manually**
Open a new terminal and run:
```bash
curl http://localhost:8000/api/health
```

Should return:
```json
{"status":"ok","retriever_loaded":true}
```

If you get "Connection refused", the server is NOT running!

### 4. **Check the port**
Make sure nothing else is using port 8000:
```bash
netstat -ano | findstr :8000
```

If port is in use, use a different port:
```bash
python -m uvicorn api.main:app --port 8001
```
Then open: http://localhost:8001

---

## 📋 Complete Checklist:

- [ ] Ollama is running (`ollama list` shows qwen3:4b)
- [ ] Server is running (you see "Uvicorn running" message)
- [ ] You opened http://localhost:8000 (not just the HTML file!)
- [ ] Browser console shows no errors (F12 → Console)

---

## ⚡ Testing the System:

1. **Start server**: `python start_server.py`
2. **Wait 60 seconds** for models to load
3. **Open browser**: http://localhost:8000
4. **Click example question** or type your own
5. **Click "Ask Question"** button
6. **Watch the thinking process** appear in real-time!

---

## 🔴 Common Mistakes:

❌ **Opening the HTML file directly** (file:///E:/...)
   ✅ Must open through server (http://localhost:8000)

❌ **Server not running** (forgot to start it)
   ✅ Always start server first!

❌ **Ollama not running** (forgot ollama serve)
   ✅ Start Ollama in another terminal

❌ **Wrong port** (server on 8000, browser on 8001)
   ✅ Use same port for both

---

## 📊 Expected Timeline:

1. Start server → 10 seconds
2. Models loading → 60 seconds  
3. Ready to use → ✅
4. First query → 30-90 seconds
5. Subsequent queries → 30-90 seconds each

---

## 🆘 Still Not Working?

Run diagnostic:
```bash
python quick-test.py
```

Or tell me:
1. What command did you run to start server?
2. Do you see "Uvicorn running" in terminal?
3. What URL are you opening in browser?
4. What does browser console (F12) show?
5. What does `curl http://localhost:8000/api/health` return?
