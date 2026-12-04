from qdrant_client import QdrantClient, models
from fastembed import SparseTextEmbedding

COL = "legal_documents"
c = QdrantClient(path="data/qdrant_db")
sparse = SparseTextEmbedding("Qdrant/bm25")
st = models.Filter(must=[models.FieldCondition(key="document_type", match=models.MatchValue(value="statute"))])

offset, done = None, 0
while True:
    pts, offset = c.scroll(COL, scroll_filter=st, limit=64, with_vectors=False, offset=offset)
    if not pts:
        break
    embs = list(sparse.embed([p.payload["text"] for p in pts]))
    c.update_vectors(COL, points=[
        models.PointVectors(
            id=p.id,
            vector={"sparse": models.SparseVector(indices=e.indices.tolist(), values=e.values.tolist())},
        )
        for p, e in zip(pts, embs)
    ])
    done += len(pts)
    print(done)
    if offset is None:
        break
c.close()
print("finished, total updated:", done)