"""
Resumable statute re-ingestion script.
- Reads all statute chunk IDs already in Qdrant
- Skips chunks already uploaded (upsert is safe but we skip for speed)
- Only uploads missing chunks (both dense + sparse vectors)
- Does NOT delete any existing points
- Uses same UUID generation as reingest_statutes.py: uuid5(NAMESPACE_DNS, item["id"])
"""
import sys, io, json, time, uuid
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from qdrant_client import QdrantClient, models

JSONL_PATH = "data/statute_chunks.jsonl"
COLLECTION = "legal_documents"
BATCH_SIZE = 8

print("=== Resumable Statute Ingestion ===")
print(f"Chunks source: {JSONL_PATH}")

# Load all chunks from JSONL
print("\nLoading chunks from JSONL...")
chunks = []
with open(JSONL_PATH, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            chunks.append(json.loads(line))
print(f"Total chunks in JSONL: {len(chunks)}")

# Build mapping: UUID -> chunk_data  (same UUID formula as reingest_statutes.py)
def chunk_to_uuid(item_id: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, item_id))

all_chunks_by_uuid = {}
for c in chunks:
    uid = chunk_to_uuid(c["id"])
    all_chunks_by_uuid[uid] = c

print(f"Unique UUIDs: {len(all_chunks_by_uuid)}")

# Connect to Qdrant and fetch already-uploaded statute point IDs
print("\nConnecting to Qdrant and fetching existing statute point IDs...")
client = QdrantClient(path="data/qdrant_db")

stat_filter = models.Filter(must=[
    models.FieldCondition(key="document_type", match=models.MatchValue(value="statute"))
])

existing_ids = set()
offset = None
while True:
    batch, offset = client.scroll(
        COLLECTION,
        scroll_filter=stat_filter,
        limit=500,
        offset=offset,
        with_payload=False,
        with_vectors=False
    )
    if not batch:
        break
    for p in batch:
        existing_ids.add(str(p.id))
    if offset is None:
        break

print(f"Already uploaded statute points: {len(existing_ids)}")

# Find missing chunks
missing_chunks = []
for uid, data in all_chunks_by_uuid.items():
    if uid not in existing_ids:
        missing_chunks.append((uid, data))

print(f"Chunks to upload: {len(missing_chunks)}")

if not missing_chunks:
    print("\nAll chunks already uploaded! Nothing to do.")
    client.close()
    sys.exit(0)

# Report missing by document_id
from collections import Counter, defaultdict
missing_by_doc = Counter(d["metadata"]["document_id"] for _, d in missing_chunks)
print("\nMissing by document:")
for k, v in sorted(missing_by_doc.items()):
    print(f"  {k}: {v} chunks missing")

# Close Qdrant before loading heavy models (to release lock)
client.close()
print("\nQdrant client closed temporarily while loading models...")

# Load models
print("\nLoading embedding models (CPU, this may take a minute)...")
print("  Loading BAAI/bge-m3 (dense)...")
from sentence_transformers import SentenceTransformer
dense_model = SentenceTransformer("BAAI/bge-m3")
print("  Loading Qdrant/bm25 (sparse)...")
from fastembed import SparseTextEmbedding
sparse_model = SparseTextEmbedding("Qdrant/bm25")
print("Models loaded. Reconnecting to Qdrant...")

client = QdrantClient(path="data/qdrant_db")
print("Reconnected.")

# Optimize SQLite performance for Qdrant Local mode
try:
    local_col = client._client.collections.get(COLLECTION)
    if local_col and hasattr(local_col, "storage") and local_col.storage:
        local_col.storage.storage.execute("PRAGMA synchronous = NORMAL")
        print("  SQLite disk write optimization applied (PRAGMA synchronous = NORMAL).")
except Exception:
    pass

# Upload in batches
print(f"\nUploading {len(missing_chunks)} chunks in batches of {BATCH_SIZE}...")
total_uploaded = 0
start_time = time.time()
errors = 0

for batch_start in range(0, len(missing_chunks), BATCH_SIZE):
    batch = missing_chunks[batch_start:batch_start + BATCH_SIZE]
    uids = [b[0] for b in batch]
    datas = [b[1] for b in batch]
    texts = [d["text"] for d in datas]

    try:
        b_start = time.time()
        # Dense embeddings
        dense_vecs = dense_model.encode(texts, batch_size=BATCH_SIZE, normalize_embeddings=True, show_progress_bar=False)

        # Sparse embeddings
        sparse_out = list(sparse_model.embed(texts))

        # Build points
        points = []
        for i, (uid, data) in enumerate(zip(uids, datas)):
            payload = {"text": data["text"]}
            payload.update(data.get("metadata", {}))
            sv = sparse_out[i]
            points.append(models.PointStruct(
                id=uid,
                vector={
                    "dense": dense_vecs[i].tolist(),
                    "sparse": models.SparseVector(
                        indices=sv.indices.tolist(),
                        values=sv.values.tolist()
                    )
                },
                payload=payload
            ))

        client.upsert(collection_name=COLLECTION, points=points)
        total_uploaded += len(points)
        b_time = time.time() - b_start

        # Print progress every batch so it never looks stuck
        elapsed = time.time() - start_time
        rate = total_uploaded / elapsed if elapsed > 0 else 0
        rem_sec = (len(missing_chunks) - total_uploaded) / rate if rate > 0 else 0
        print(f"  -> Uploaded {total_uploaded}/{len(missing_chunks)} chunks ({b_time:.1f}s/batch) | {rate:.1f} ch/s | ETA: {rem_sec/60:.1f}m")

    except Exception as e:
        errors += 1
        print(f"  ERROR at batch {batch_start}: {e}")
        continue

print(f"\nUpload complete! Uploaded: {total_uploaded}, Errors: {errors}")

# Verify final counts
info = client.get_collection(COLLECTION)
print(f"\nFinal collection total: {info.points_count}")

final_stat = client.count(COLLECTION, count_filter=stat_filter, exact=True)
print(f"Final statute points: {final_stat.count} (expected: {len(all_chunks_by_uuid)})")

# Per-doc final counts
doc_counts = defaultdict(int)
offset = None
while True:
    batch, offset = client.scroll(
        COLLECTION,
        scroll_filter=stat_filter,
        limit=500,
        offset=offset,
        with_payload=True,
        with_vectors=False
    )
    if not batch:
        break
    for p in batch:
        doc_counts[p.payload.get("document_id", "unknown")] += 1
    if offset is None:
        break

print("\nFinal statute counts by document:")
for k, v in sorted(doc_counts.items()):
    print(f"  {k}: {v}")

# Expected counts (from split_statutes output)
expected = {"BNS_2023": 496, "BNSS_2023": 931, "CrPC_1973": 966, "IPC_1860": 778}
print("\nExpected vs actual:")
for doc, exp in sorted(expected.items()):
    actual = doc_counts.get(doc, 0)
    status = "OK" if actual == exp else f"MISMATCH (expected {exp})"
    print(f"  {doc}: {actual} {status}")

client.close()
print("\nAll done. Qdrant client closed.")
