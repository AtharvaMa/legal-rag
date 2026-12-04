"""Extract sample statute text from Qdrant for analysis of section structure."""
from qdrant_client import QdrantClient, models

c = QdrantClient(path="data/qdrant_db")

# Get a few BNS chunks that likely contain section 103 (murder)
bns_filter = models.Filter(
    must=[
        models.FieldCondition(key="document_id", match=models.MatchValue(value="BNS_2023")),
    ]
)

# Get all BNS chunks and look for the ones mentioning Section 103
offset = None
section_103_chunks = []
all_bns_texts = []
while True:
    pts, offset = c.scroll("legal_documents", scroll_filter=bns_filter, limit=50, offset=offset,
                           with_payload=["text", "legal_section"], with_vectors=False)
    for pt in pts:
        text = pt.payload.get("text", "")
        all_bns_texts.append((pt.id, pt.payload.get("legal_section", ""), text))
        if "103." in text or "murder" in text.lower():
            section_103_chunks.append((pt.id, pt.payload.get("legal_section", ""), text))
    if offset is None:
        break

print(f"Total BNS chunks: {len(all_bns_texts)}")
print(f"BNS chunks mentioning '103.' or 'murder': {len(section_103_chunks)}")

# Show the first 2 matching chunks in full to understand structure
for i, (pid, section, text) in enumerate(section_103_chunks[:3]):
    print(f"\n{'='*60}")
    print(f"Chunk {i+1}: ID={pid}, legal_section={section}")
    print(f"Text length: {len(text)}")
    print(text[:1000])
    print("...")

# Also show the first BNS chunk (likely table of contents)
print(f"\n\n{'='*60}")
print("FIRST BNS CHUNK (likely intro/TOC):")
first = all_bns_texts[0]
print(f"ID={first[0]}, section={first[1]}")
print(first[2][:1500])

c.close()
print("\nDone.")
