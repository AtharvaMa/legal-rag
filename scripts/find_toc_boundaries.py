import uuid
import re
from qdrant_client import QdrantClient

client = QdrantClient(path="data/qdrant_db")

# Examine IPC and CrPC beginning chunks
for doc_id, max_chunks in [("IPC_1860", 20), ("CrPC_1973", 25), ("BNSS_2023", 10), ("BNS_2023", 5)]:
    batch_ids = [str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{doc_id}_chunk_{i}")) for i in range(1, max_chunks + 1)]
    points = client.retrieve("legal_documents", ids=batch_ids)
    pts_map = {p.id: p for p in points}
    
    print(f"\n======================================")
    print(f"Doc: {doc_id}")
    for i in range(1, max_chunks + 1):
        uid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{doc_id}_chunk_{i}"))
        p = pts_map.get(uid)
        if not p: continue
        txt = p.payload.get("text", "")
        # Look for Section 1 or enacted formulas
        s1_matches = list(re.finditer(r'(?:^|\n)\s*1\.\s*([A-Za-z].*?)(?:[\.\u2014\n]|$)', txt))
        if s1_matches:
            print(f"  Chunk {i}: len={len(txt)} - S1 candidates: {[m.group(0).strip()[:60] for m in s1_matches]}")
        # Look for "ARRANGEMENT OF SECTIONS"
        if "ARRANGEMENT OF SECTIONS" in txt:
            print(f"  Chunk {i}: contains ARRANGEMENT OF SECTIONS")

client.close()
