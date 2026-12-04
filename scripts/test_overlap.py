import uuid
from qdrant_client import QdrantClient

client = QdrantClient(path="data/qdrant_db")

# Compare overlap between chunk 1 and chunk 2 for BNS
id1 = str(uuid.uuid5(uuid.NAMESPACE_DNS, "BNS_2023_chunk_1"))
id2 = str(uuid.uuid5(uuid.NAMESPACE_DNS, "BNS_2023_chunk_2"))
pts = client.retrieve("legal_documents", ids=[id1, id2])
t1 = pts[0].payload["text"] if pts[0].id == id1 else pts[1].payload["text"]
t2 = pts[1].payload["text"] if pts[1].id == id2 else pts[0].payload["text"]

# Find overlap
overlap_len = 0
for l in range(100, min(len(t1), len(t2))):
    suffix = t1[-l:]
    if t2.startswith(suffix):
        overlap_len = l

print(f"BNS chunk 1 len: {len(t1)}, chunk 2 len: {len(t2)}")
print(f"Overlap length: {overlap_len}")
if overlap_len > 0:
    print(f"Overlap text: {repr(t1[-overlap_len:])}")
else:
    # check where chunk 2 start appears in chunk 1
    sample = t2[:50]
    idx = t1.find(sample)
    print(f"Sample from start of chunk 2 in chunk 1: {idx}")

client.close()
