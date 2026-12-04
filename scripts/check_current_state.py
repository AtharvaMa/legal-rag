import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from qdrant_client import QdrantClient, models

c = QdrantClient(path="data/qdrant_db")
info = c.get_collection("legal_documents")
print("Total points:", info.points_count)

st_filter = models.Filter(must=[
    models.FieldCondition(key="document_type", match=models.MatchValue(value="statute"))
])
stat_count = c.count("legal_documents", count_filter=st_filter, exact=True)
print("Statute points (document_type==statute):", stat_count.count)

# Check new-style chunks (with section_number) by scrolling a sample
pts, _ = c.scroll("legal_documents", scroll_filter=st_filter, limit=5, with_payload=True, with_vectors=True)
has_section_number = 0
no_section_number = 0
for p in pts:
    vec_keys = list(p.vector.keys()) if p.vector else []
    sn = p.payload.get("section_number")
    doc_id = p.payload.get("document_id", "")
    text_preview = p.payload.get("text", "")[:100]
    print(f"\nSample: {p.id}")
    print(f"  document_id: {doc_id}")
    print(f"  vectors: {vec_keys}")
    print(f"  section_number: {sn}")
    print(f"  text[:100]: {text_preview}")
    if sn is not None:
        has_section_number += 1
    else:
        no_section_number += 1

print(f"\nIn sample: {has_section_number} with section_number, {no_section_number} without")

# Try to find new-style statute points by looking for section_number field
# Use has_id workaround: scroll through and count
new_style_count = 0
old_style_count = 0
offset = None
while True:
    batch, offset = c.scroll(
        "legal_documents",
        scroll_filter=st_filter,
        limit=100,
        offset=offset,
        with_payload=True,
        with_vectors=False
    )
    if not batch:
        break
    for p in batch:
        if p.payload.get("section_number") is not None:
            new_style_count += 1
        else:
            old_style_count += 1
    if offset is None:
        break

print(f"\nAll statute points - new-style (section_number present): {new_style_count}")
print(f"All statute points - old-style (no section_number): {old_style_count}")

# Count by document_id prefix
from collections import Counter
doc_id_counts = Counter()
offset = None
while True:
    batch, offset = c.scroll(
        "legal_documents",
        scroll_filter=st_filter,
        limit=100,
        offset=offset,
        with_payload=True,
        with_vectors=False
    )
    if not batch:
        break
    for p in batch:
        doc_id = p.payload.get("document_id", "unknown")
        doc_id_counts[doc_id] += 1
    if offset is None:
        break

print("\nStatute point counts by document_id:")
for k, v in sorted(doc_id_counts.items()):
    print(f"  {k}: {v}")

c.close()
print("\nDONE")
