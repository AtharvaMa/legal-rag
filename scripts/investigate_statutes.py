"""Deep investigation of statute data quality and retrieval issues."""
import json
from qdrant_client import QdrantClient, models

c = QdrantClient(path="data/qdrant_db")

# 1. Reconcile the count discrepancy: document_id matching vs document_type
st_filter = models.Filter(must=[
    models.FieldCondition(key="document_type", match=models.MatchValue(value="statute"))
])
statute_count = c.count("legal_documents", count_filter=st_filter, exact=True)
print(f"Points with document_type='statute': {statute_count.count}")

# Count by document_id prefixes
for prefix in ["BNS", "BNSS", "CrPC", "IPC"]:
    filt = models.Filter(must=[
        models.FieldCondition(key="document_id", match=models.MatchText(text=prefix))
    ])
    ct = c.count("legal_documents", count_filter=filt, exact=True)
    print(f"  document_id contains '{prefix}': {ct.count}")

# Check: BNS match also catches BNSS. Let's be precise
bns_only = models.Filter(
    must=[
        models.FieldCondition(key="document_id", match=models.MatchText(text="BNS")),
        models.FieldCondition(key="document_type", match=models.MatchValue(value="statute")),
    ],
    must_not=[
        models.FieldCondition(key="document_id", match=models.MatchText(text="BNSS")),
    ]
)
bns_count = c.count("legal_documents", count_filter=bns_only, exact=True)
print(f"\n  BNS-only (excluding BNSS): {bns_count.count}")

# 2. Check sample BNS chunks - what do they look like?
print("\n=== SAMPLE BNS CHUNKS ===")
pts, _ = c.scroll("legal_documents", scroll_filter=bns_only, limit=5, with_payload=True, with_vectors=False)
for pt in pts:
    p = pt.payload
    print(f"\nID: {pt.id}")
    print(f"  document_id: {p.get('document_id', 'N/A')}")
    print(f"  legal_section: {p.get('legal_section', 'N/A')}")
    print(f"  case_name: {p.get('case_name', 'N/A')}")
    print(f"  section_number: {p.get('section_number', 'N/A')}")
    print(f"  act_name: {p.get('act_name', 'N/A')}")
    text = p.get('text', '')
    print(f"  text_len: {len(text)}")
    print(f"  text[:300]: {text[:300]}")

# 3. Check the CriminalLaw_* type entries from ingest_statutes.py
cl_filter = models.Filter(must=[
    models.FieldCondition(key="document_id", match=models.MatchText(text="CriminalLaw"))
])
cl_count = c.count("legal_documents", count_filter=cl_filter, exact=True)
print(f"\n\n=== CRIMINAL LAW (from fetch_statutes.py) ===")
print(f"document_id contains 'CriminalLaw': {cl_count.count}")
pts2, _ = c.scroll("legal_documents", scroll_filter=cl_filter, limit=3, with_payload=True, with_vectors=False)
for pt in pts2:
    p = pt.payload
    print(f"\nID: {pt.id}")
    print(f"  document_id: {p.get('document_id', 'N/A')}")
    print(f"  act_name: {p.get('act_name', 'N/A')}")
    print(f"  text[:300]: {p.get('text', '')[:300]}")

# 4. Collect all unique document_id values for statutes
print("\n\n=== ALL UNIQUE DOCUMENT_IDs (statutes, sample) ===")
all_ids = set()
offset = None
while True:
    pts, offset = c.scroll("legal_documents", scroll_filter=st_filter, limit=200, offset=offset,
                           with_payload=["document_id"], with_vectors=False)
    for pt in pts:
        did = pt.payload.get("document_id", "")
        # Just get prefix
        prefix = did.split("_chunk_")[0] if "_chunk_" in did else did[:30]
        all_ids.add(prefix)
    if offset is None:
        break
unique_sorted = sorted(all_ids)
print(f"Unique document_id prefixes: {len(unique_sorted)}")
for uid in unique_sorted[:30]:
    print(f"  {uid}")
if len(unique_sorted) > 30:
    print(f"  ... and {len(unique_sorted)-30} more")

# 5. Check chunk text quality - average length and legal_section distribution
print("\n\n=== CHUNK QUALITY STATS ===")
sections = {}
lengths = []
offset = None
while True:
    pts, offset = c.scroll("legal_documents", scroll_filter=st_filter, limit=200, offset=offset,
                           with_payload=["text", "legal_section", "document_id"], with_vectors=False)
    for pt in pts:
        ls = pt.payload.get("legal_section", "UNKNOWN")
        sections[ls] = sections.get(ls, 0) + 1
        lengths.append(len(pt.payload.get("text", "")))
    if offset is None:
        break

print(f"Total statute chunks: {len(lengths)}")
print(f"Average text length: {sum(lengths)/len(lengths):.0f} chars")
print(f"Min: {min(lengths)}, Max: {max(lengths)}")
print(f"Legal sections distribution:")
for s, ct in sorted(sections.items(), key=lambda x: -x[1]):
    print(f"  {s}: {ct}")

c.close()
print("\nDone.")
