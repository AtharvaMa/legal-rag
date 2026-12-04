"""Check the current state of the Qdrant database."""
from qdrant_client import QdrantClient, models

c = QdrantClient(path="data/qdrant_db")
info = c.get_collection("legal_documents")
print("Total points:", info.points_count)
print("Dense config:", info.config.params.vectors)
print("Sparse config:", info.config.params.sparse_vectors)

# Check statute counts by document_id prefix
for prefix in ["BNS", "BNSS", "CrPC", "IPC"]:
    filt = models.Filter(must=[
        models.FieldCondition(key="document_id", match=models.MatchText(text=prefix))
    ])
    count = c.count("legal_documents", count_filter=filt, exact=True)
    print(f"\n{prefix}: {count.count} points")
    pts, _ = c.scroll("legal_documents", scroll_filter=filt, limit=1, with_payload=True, with_vectors=False)
    if pts:
        p = pts[0]
        print(f"  payload keys: {list(p.payload.keys())}")
        dt = p.payload.get("document_type", "N/A")
        ct = p.payload.get("court", "N/A")
        an = p.payload.get("act_name", "N/A")
        print(f"  document_type={dt}, court={ct}, act_name={an}")
        print(f"  text[:150]: {p.payload.get('text', '')[:150]}")

# Check statute vs judgment vector keys
st = models.Filter(must=[
    models.FieldCondition(key="document_type", match=models.MatchValue(value="statute"))
])
non = models.Filter(must_not=[
    models.FieldCondition(key="document_type", match=models.MatchValue(value="statute"))
])

statute_count = c.count("legal_documents", count_filter=st, exact=True)
judgment_count = c.count("legal_documents", count_filter=non, exact=True)
print(f"\n=== VECTOR KEY CHECK ===")
print(f"Total statute points: {statute_count.count}")
print(f"Total non-statute points: {judgment_count.count}")

# Statute sample with vectors
p, _ = c.scroll("legal_documents", scroll_filter=st, limit=3, with_vectors=True)
for pt in p:
    vkeys = list(pt.vector.keys())
    print(f"Statute {pt.id} vector keys: {vkeys}")
    if "sparse" in vkeys:
        sv = pt.vector["sparse"]
        print(f"  sparse indices count: {len(sv.indices)}")

# Judgment sample with vectors
p2, _ = c.scroll("legal_documents", scroll_filter=non, limit=3, with_vectors=True)
for pt in p2:
    vkeys = list(pt.vector.keys())
    print(f"Judgment {pt.id} vector keys: {vkeys}")
    if "sparse" in vkeys:
        sv = pt.vector["sparse"]
        print(f"  sparse indices count: {len(sv.indices)}")

c.close()
print("\nDone. Client closed.")
