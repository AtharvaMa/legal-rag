import json
from qdrant_client import QdrantClient, models

client = QdrantClient(path="data/qdrant_db")
st_filter = models.Filter(must=[models.FieldCondition(key="document_type", match=models.MatchValue(value="statute"))])

points, _ = client.scroll("legal_documents", scroll_filter=st_filter, limit=10, with_payload=True, with_vectors=False)
for p in points:
    print("ID:", p.id)
    print("Payload:", json.dumps(p.payload, indent=2))
    break

# Count distinct document_id values
doc_ids = set()
offset = None
while True:
    records, offset = client.scroll("legal_documents", scroll_filter=st_filter, limit=100, offset=offset, with_payload=["document_id"])
    for r in records:
        doc_ids.add(r.payload.get("document_id"))
    if offset is None:
        break

print("All distinct document_ids for statute points:", doc_ids)
client.close()
