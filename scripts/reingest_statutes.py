import json
import uuid
import time
from pathlib import Path
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer
from fastembed import SparseTextEmbedding

def reingest():
    jsonl_path = Path("data/statute_chunks.jsonl")
    db_path = "data/qdrant_db"
    collection_name = "legal_documents"
    batch_size = 8

    if not jsonl_path.exists():
        print(f"Error: {jsonl_path} not found.")
        return

    print("Loading models...")
    dense_model = SentenceTransformer("BAAI/bge-m3")
    sparse_model = SparseTextEmbedding("Qdrant/bm25")

    print(f"Connecting to Qdrant at {db_path}...")
    client = QdrantClient(path=db_path)

    # 1. Delete old statute points
    print("\nDeleting old statute points (filter: document_type == 'statute')...")
    del_filter = models.Filter(must=[
        models.FieldCondition(key="document_type", match=models.MatchValue(value="statute"))
    ])
    pre_statute_count = client.count(collection_name, count_filter=del_filter, exact=True).count
    print(f"Found {pre_statute_count} old statute points to delete.")

    client.delete(
        collection_name=collection_name,
        points_selector=models.FilterSelector(filter=del_filter)
    )
    print("Old statute points deleted.")

    # 2. Ingest new chunks in batches of 8
    print(f"\nIngesting new chunks from {jsonl_path} with batch size {batch_size}...")
    start_time = time.time()
    batch = []
    total_uploaded = 0

    def upload_batch(items):
        texts = [x["text"] for x in items]
        dense_vecs = dense_model.encode(texts, normalize_embeddings=True).tolist()
        sparse_gens = list(sparse_model.embed(texts))

        points = []
        for i, item in enumerate(items):
            pid = str(uuid.uuid5(uuid.NAMESPACE_DNS, item["id"]))
            payload = {"text": item["text"]}
            payload.update(item.get("metadata", {}))

            points.append(
                models.PointStruct(
                    id=pid,
                    vector={
                        "dense": dense_vecs[i],
                        "sparse": models.SparseVector(
                            indices=sparse_gens[i].indices.tolist(),
                            values=sparse_gens[i].values.tolist()
                        )
                    },
                    payload=payload
                )
            )
        client.upsert(collection_name=collection_name, points=points)

    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            batch.append(json.loads(line))
            if len(batch) == batch_size:
                upload_batch(batch)
                total_uploaded += len(batch)
                if total_uploaded % 80 == 0 or total_uploaded % 200 == 0:
                    print(f"  Uploaded {total_uploaded} chunks...")
                batch = []

        if batch:
            upload_batch(batch)
            total_uploaded += len(batch)

    elapsed = time.time() - start_time
    print(f"\nIngestion finished in {elapsed:.2f}s ({total_uploaded} chunks).")

    post_statute_count = client.count(collection_name, count_filter=del_filter, exact=True).count
    total_points = client.get_collection(collection_name).points_count
    print(f"New statute points count in Qdrant: {post_statute_count}")
    print(f"Total points in database: {total_points}")

    client.close()
    print("Qdrant client closed.")

if __name__ == "__main__":
    reingest()
