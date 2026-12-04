"""Export the full BNS text by concatenating all chunks in order."""
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from qdrant_client import QdrantClient, models

c = QdrantClient(path="data/qdrant_db")

# Get all BNS chunks
bns_filter = models.Filter(must=[
    models.FieldCondition(key="document_id", match=models.MatchValue(value="BNS_2023")),
])

all_texts = []
offset = None
while True:
    pts, offset = c.scroll("legal_documents", scroll_filter=bns_filter, limit=50, offset=offset,
                           with_payload=["text"], with_vectors=False)
    for pt in pts:
        all_texts.append(pt.payload.get("text", ""))
    if offset is None:
        break

# Reconstruct full text
full_text = "\n".join(all_texts)
print(f"Total BNS chunks: {len(all_texts)}")
print(f"Total text length: {len(full_text)} chars")

# Save to file for analysis
with open("data/bns_full_text_reconstructed.txt", "w", encoding="utf-8") as f:
    f.write(full_text)
print("Saved to data/bns_full_text_reconstructed.txt")

# Look for section number patterns
import re
# Pattern: "103." at start of line or "103. Punishment for murder"
section_pattern = re.compile(r'^(\d+)\.\s*([A-Z].*?)(?:\.\u2014|\.\s*\u2014|\.[\s\u2014]|\.\u2014)', re.MULTILINE)
matches = list(section_pattern.finditer(full_text[:50000]))
print(f"\nSection heading matches (first 50k chars): {len(matches)}")
for m in matches[:15]:
    print(f"  Section {m.group(1)}: {m.group(2)[:60]}...")

# Try alternative patterns
section_pattern2 = re.compile(r'(\d+)\.\s*(\S.*?)[\.\u2014]', re.MULTILINE)
# Look for "103." specifically
idx = full_text.find("103.")
if idx > 0:
    print(f"\nContext around '103.' (at pos {idx}):")
    print(full_text[max(0,idx-100):idx+300])

# Look for section heading patterns in the actual text
print("\n\n=== ANALYZING SECTION HEADING PATTERNS ===")
# Try: number followed by period at start-ish
for pattern_name, pattern in [
    ("Num.Title.em-dash", r'(?:^|\n)\s*(\d+)\s*\.\s*([^\n]{5,80})\s*[\.\u2014]'),
    ("Num.Title.dash",   r'(?:^|\n)\s*(\d+)\s*\.\s*([^\n]{5,80})\s*[-\u2013\u2014]'),
    ("Num. at line start", r'\n\s*(\d+)\s*\.\s*([A-Z][^\n]{3,80})'),
]:
    rx = re.compile(pattern)
    found = rx.findall(full_text[:50000])
    print(f"\n{pattern_name}: {len(found)} matches")
    for f_item in found[:8]:
        print(f"  Section {f_item[0]}: {f_item[1][:60]}")

c.close()
