from qdrant_client import QdrantClient, models

client = QdrantClient(path="data/qdrant_db")
st_filter = models.Filter(must=[
    models.FieldCondition(key="document_id", match=models.MatchValue(value="BNS_2023"))
])

records, _ = client.scroll("legal_documents", scroll_filter=st_filter, limit=10, with_payload=True, with_vectors=False)
for r in records:
    print("ID:", r.id)
    print("Keys in payload:", list(r.payload.keys()))
    print("Document ID:", r.payload.get("document_id"))
    print("Text snippet:", r.payload.get("text", "")[:100].replace("\n", " "))
    print("-" * 50)

client.close()
