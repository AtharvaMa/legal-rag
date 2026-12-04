from qdrant_client import QdrantClient, models
c = QdrantClient(path="data/qdrant_db")
st = models.Filter(must=[models.FieldCondition(key="document_type", match=models.MatchValue(value="statute"))])
non = models.Filter(must_not=[models.FieldCondition(key="document_type", match=models.MatchValue(value="statute"))])
p, _ = c.scroll("legal_documents", scroll_filter=st, limit=1, with_vectors=True)
print("statute vectors:", list(p[0].vector.keys()))
p, _ = c.scroll("legal_documents", scroll_filter=non, limit=1, with_vectors=True)
print("judgment vectors:", list(p[0].vector.keys()))
c.close()