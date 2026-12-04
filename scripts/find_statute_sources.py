from pathlib import Path

# Search in data directory for files containing "ARRANGEMENT OF SECTIONS" or "Bharatiya Nyaya"
found = []
for p in Path("data").rglob("*.*"):
    if p.is_file() and p.suffix in [".txt", ".json", ".jsonl"]:
        if "qdrant_db" in str(p) or "backup" in str(p):
            continue
        try:
            with open(p, "r", encoding="utf-8", errors="ignore") as f:
                header = f.read(2048)
                if "ARRANGEMENT OF SECTIONS" in header or "Bharatiya Nyaya" in header or "THE INDIAN PENAL CODE" in header:
                    found.append((str(p), p.stat().st_size))
        except Exception:
            pass

print("Found statute source files:")
for path, size in found:
    print(f"  {path} ({size} bytes)")
