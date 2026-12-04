from qdrant_client import QdrantClient, models
from fastembed import SparseTextEmbedding

client = QdrantClient(path="data/qdrant_db")
model = SparseTextEmbedding("Qdrant/bm25")

# Fetch one judgment point with vector
non_statute = models.Filter(must_not=[models.FieldCondition(key="document_type", match=models.MatchValue(value="statute"))])
records, _ = client.scroll("legal_documents", scroll_filter=non_statute, limit=1, with_payload=True, with_vectors=True)
point = records[0]

text = point.payload.get("text", "")
stored_indices = point.vector["sparse"].indices
stored_values = point.vector["sparse"].values

# Fresh embedding of the text
fresh_sparse = list(model.embed([text]))[0]
fresh_indices = fresh_sparse.indices.tolist()
fresh_values = fresh_sparse.values.tolist()

# Compare
indices_match = (stored_indices == fresh_indices)
print(f"Point ID: {point.id}")
print(f"Stored sparse indices count: {len(stored_indices)}")
print(f"Fresh sparse indices count: {len(fresh_indices)}")
print(f"Indices match exactly: {indices_match}")

# Check value similarity
if indices_match:
    diffs = [abs(s - f) for s, f in zip(stored_values, fresh_values)]
    max_diff = max(diffs)
    print(f"Max value difference: {max_diff:.8f}")

client.close()
