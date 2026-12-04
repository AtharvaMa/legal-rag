import json
import uuid
import time
import argparse
from pathlib import Path
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer
from fastembed import SparseTextEmbedding

def batch_generator(file_path: Path, batch_size: int):
    """Yields batches of JSON lines to keep memory usage strictly bounded."""
    batch = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            batch.append(json.loads(line))
            if len(batch) == batch_size:
                yield batch
                batch = []  # Clears memory for the next batch
        
        # Yield the final partial batch if any
        if batch:
            yield batch

def main():
    parser = argparse.ArgumentParser(description="Batch upload chunks and embeddings to Qdrant.")
    parser.add_argument("--batch-size", type=int, default=32, help="Number of chunks per batch")
    args = parser.parse_args()

    jsonl_path = Path("data/processed/chunks.jsonl")
    db_path = Path("data/qdrant_db")
    collection_name = "legal_documents"

    if not jsonl_path.exists():
        print(f"Error: {jsonl_path} not found.")
        return

    print("Loading SentenceTransformer model (BAAI/bge-m3)...")
    dense_model = SentenceTransformer("BAAI/bge-m3")

    print("Loading SparseTextEmbedding model (Qdrant/bm25)...")
    sparse_model = SparseTextEmbedding("Qdrant/bm25")

    client = QdrantClient(path=str(db_path))

    print(f"Starting ingestion with batch size: {args.batch_size}")
    start_time = time.time()
    total_uploaded = 0

    # Stream the dataset
    for batch in batch_generator(jsonl_path, args.batch_size):
        texts = [item["text"] for item in batch]
        
        # 1. Generate Embeddings (Dense + Sparse)
        # Normalization is highly recommended for cosine similarity
        dense_embeddings = dense_model.encode(texts, normalize_embeddings=True)
        sparse_embeddings = list(sparse_model.embed(texts))

        points = []
        for i, item in enumerate(batch):
            # 2. Hash custom string ID into a valid Qdrant UUID
            # Using NAMESPACE_DNS ensures the same string always yields the same UUID
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, item["id"]))
            
            # 3. Construct Payload
            payload = {"text": item["text"]}
            payload.update(item.get("metadata", {}))

            # 4. Create PointStruct with both dense and sparse vectors
            point = models.PointStruct(
                id=point_id,
                vector={
                    "dense": dense_embeddings[i].tolist(),
                    "sparse": models.SparseVector(
                        indices=sparse_embeddings[i].indices.tolist(),
                        values=sparse_embeddings[i].values.tolist()
                    )
                },
                payload=payload
            )
            points.append(point)

        # 5. Upload to Qdrant
        client.upsert(
            collection_name=collection_name,
            points=points
        )
        
        total_uploaded += len(batch)
        print(f"Uploaded {total_uploaded} chunks...")

    elapsed_time = time.time() - start_time
    print("\n--- Ingestion Complete ---")
    print(f"Total chunks uploaded: {total_uploaded}")
    print(f"Time taken: {elapsed_time:.2f} seconds")
    client.close()

if __name__ == "__main__":
    main()
