import uuid
from qdrant_client import QdrantClient

client = QdrantClient(path="data/qdrant_db")

ids = [str(uuid.uuid5(uuid.NAMESPACE_DNS, f"BNS_2023_chunk_{i}")) for i in range(1, 4)]
points = client.retrieve("legal_documents", ids=ids)
# sort points by chunk index
pts_map = {p.id: p for p in points}

for i in range(1, 4):
    uid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"BNS_2023_chunk_{i}"))
    p = pts_map.get(uid)
    if p:
        print(f"=== BNS_2023_chunk_{i} (len {len(p.payload['text'])}) ===")
        print("Start:", repr(p.payload["text"][:100]))
        print("End:  ", repr(p.payload["text"][-100:]))

client.close()
