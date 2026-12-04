import uuid
import re
from qdrant_client import QdrantClient

client = QdrantClient(path="data/qdrant_db")

# Let's inspect chunks around key sections:
# BNS Section 103 (murder)
# IPC Section 302 (murder)
# CrPC Section 41 (arrest without warrant)
# BNSS Section 35 (arrest without warrant)

def check_section_snippet(doc_id, count, regex_str):
    for start in range(1, count + 1, 50):
        batch_ids = [str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{doc_id}_chunk_{i}")) for i in range(start, min(start + 50, count + 1))]
        points = client.retrieve("legal_documents", ids=batch_ids)
        for p in points:
            txt = p.payload.get("text", "")
            m = re.search(regex_str, txt)
            if m:
                print(f"[{doc_id}] Match found in chunk:")
                print(repr(txt[max(0, m.start()-50):min(len(txt), m.end()+250)]))
                return

print("--- Testing section formats ---")
check_section_snippet("IPC_1860", 264, r'(?:^|\n)\s*302\.\s*')
check_section_snippet("BNS_2023", 131, r'(?:^|\n)\s*103\.\s*')
check_section_snippet("CrPC_1973", 392, r'(?:^|\n)\s*41\.\s*')
check_section_snippet("BNSS_2023", 272, r'(?:^|\n)\s*35\.\s*')

client.close()
