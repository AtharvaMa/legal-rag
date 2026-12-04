import uuid
import re
from qdrant_client import QdrantClient

client = QdrantClient(path="data/qdrant_db")

statute_configs = [
    {"doc_id": "BNS_2023", "count": 131, "act_name": "Bharatiya Nyaya Sanhita, 2023"},
    {"doc_id": "BNSS_2023", "count": 272, "act_name": "Bharatiya Nagarik Suraksha Sanhita, 2023"},
    {"doc_id": "CrPC_1973", "count": 392, "act_name": "Code of Criminal Procedure, 1973"},
    {"doc_id": "IPC_1860", "count": 264, "act_name": "Indian Penal Code, 1860"}
]

for stat in statute_configs:
    doc_id = stat["doc_id"]
    count = stat["count"]
    # Retrieve all chunks in batches
    all_texts = []
    # Using batches of 100
    for start in range(1, count + 1, 100):
        batch_ids = [str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{doc_id}_chunk_{i}")) for i in range(start, min(start + 100, count + 1))]
        points = client.retrieve("legal_documents", ids=batch_ids)
        pts_map = {p.id: p for p in points}
        for i in range(start, min(start + 100, count + 1)):
            uid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{doc_id}_chunk_{i}"))
            p = pts_map.get(uid)
            if p:
                all_texts.append(p.payload.get("text", ""))
    
    print(f"\n==================================================")
    print(f"Statute: {doc_id} (Retrieved {len(all_texts)}/{count} chunks)")
    
    # Check beginning of chunk 1
    if all_texts:
        print("First 300 chars of chunk 1:")
        print(repr(all_texts[0][:300]))
        
        # Check if ARRANGEMENT OF SECTIONS exists
        has_toc = any("ARRANGEMENT OF SECTIONS" in t for t in all_texts[:15])
        print(f"Has 'ARRANGEMENT OF SECTIONS' in first 15 chunks: {has_toc}")
        
        # Check where section 1 or preliminary appears
        for idx, t in enumerate(all_texts[:15]):
            if "ARRANGEMENT OF SECTIONS" in t:
                print(f"  Chunk {idx+1} contains 'ARRANGEMENT OF SECTIONS'")
            if re.search(r'(?:^|\n)\s*1\.\s*Short title', t, re.IGNORECASE) or re.search(r'(?:^|\n)\s*1\.\s*Title and extent', t, re.IGNORECASE):
                print(f"  Chunk {idx+1} contains Section 1 heading!")

client.close()
