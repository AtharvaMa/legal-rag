import uuid
import re
import json
from pathlib import Path
from qdrant_client import QdrantClient

client = QdrantClient(path="data/qdrant_db")

statutes = [
    {"doc_id": "BNS_2023", "count": 131, "title": "Bharatiya Nyaya Sanhita, 2023", "year": 2023, "citation": "Act 45 of 2023"},
    {"doc_id": "BNSS_2023", "count": 272, "title": "Bharatiya Nagarik Suraksha Sanhita, 2023", "year": 2023, "citation": "Act 46 of 2023"},
    {"doc_id": "CrPC_1973", "count": 392, "title": "Code of Criminal Procedure, 1973", "year": 1974, "citation": "Act 2 of 1974"},
    {"doc_id": "IPC_1860", "count": 264, "title": "Indian Penal Code, 1860", "year": 1860, "citation": "Act 45 of 1860"}
]

def reconstruct_continuous_text(chunks):
    if not chunks:
        return ""
    full_text = chunks[0]
    for next_chunk in chunks[1:]:
        # Find overlap: max suffix of full_text that matches prefix of next_chunk
        best_overlap = 0
        # typical overlap is between 50 and 1500 chars
        max_search = min(len(full_text), len(next_chunk), 2000)
        for l in range(max_search, 20, -1):
            if next_chunk.startswith(full_text[-l:]):
                best_overlap = l
                break
        
        if best_overlap > 0:
            full_text += next_chunk[best_overlap:]
        else:
            # If no direct prefix match found, search if prefix of next_chunk is near end of full_text
            added = False
            for test_len in [100, 80, 50, 30]:
                prefix_sample = next_chunk[:test_len]
                pos = full_text.rfind(prefix_sample, max(0, len(full_text) - 3000))
                if pos != -1:
                    full_text = full_text[:pos] + next_chunk
                    added = True
                    break
            if not added:
                full_text += "\n" + next_chunk
    return full_text

Path("data/cleaned").mkdir(parents=True, exist_ok=True)
Path("data/metadata").mkdir(parents=True, exist_ok=True)

for stat in statutes:
    doc_id = stat["doc_id"]
    count = stat["count"]
    print(f"\nReconstructing {doc_id} from {count} chunks...")
    
    chunks = []
    for start in range(1, count + 1, 100):
        batch_ids = [str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{doc_id}_chunk_{i}")) for i in range(start, min(start + 100, count + 1))]
        points = client.retrieve("legal_documents", ids=batch_ids)
        pts_map = {p.id: p for p in points}
        for i in range(start, min(start + 100, count + 1)):
            uid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{doc_id}_chunk_{i}"))
            p = pts_map.get(uid)
            if p:
                chunks.append(p.payload.get("text", ""))
                
    full_text = reconstruct_continuous_text(chunks)
    print(f"  Total characters reconstructed: {len(full_text):,}")
    
    # Save cleaned text file
    txt_path = Path("data/cleaned") / f"{doc_id}.txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(full_text)
    print(f"  Saved to {txt_path}")
    
    # Save metadata sidecar
    meta = {
        "document_id": doc_id,
        "court": "Parliament of India",
        "year": stat["year"],
        "case_name": stat["title"],
        "act_name": stat["title"],
        "judgment_date": str(stat["year"]),
        "citation": stat["citation"],
        "source": "Statute",
        "document_type": "statute"
    }
    meta_path = Path("data/metadata") / f"{doc_id}.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=4, ensure_ascii=False)
    print(f"  Saved metadata to {meta_path}")

client.close()
print("\nAll 4 statutes reconstructed successfully!")
