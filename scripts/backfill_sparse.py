import time
from qdrant_client import QdrantClient, models

try:
    from fastembed import SparseTextEmbedding
except ImportError:
    print("Please run: pip install fastembed")
    exit(1)

def backfill_sparse_vectors():
    db_path = "data/qdrant_db"
    collection_name = "legal_documents"
    batch_size = 200  # FastEmbed is CPU-optimized and handles small batches very quickly

    print("Loading Sparse Model (Qdrant/bm25)...")
    # This downloads the lightweight BM25 model (CPU only, no GPU needed)
    sparse_model = SparseTextEmbedding("Qdrant/bm25")
    
    print(f"Connecting to Qdrant at {db_path}...")
    client = QdrantClient(path=db_path)
    
    total_points = client.get_collection(collection_name).points_count
    print(f"Total points in database: {total_points}")
    print("Starting sparse vector backfill...\n")

    offset = None
    processed = 0
    start_time = time.time()

    # Loop through the database using Qdrant's Scroll API
    while True:
        # 1. Fetch a batch of points (IDs and Payloads only to save memory)
        records, offset = client.scroll(
            collection_name=collection_name,
            limit=batch_size,
            offset=offset,
            with_payload=True,
            with_vectors=False 
        )

        if not records:
            break

        # 2. Extract texts and generate sparse vectors
        texts = [record.payload.get("text", "") for record in records]
        sparse_embeddings = list(sparse_model.embed(texts))
        
        # 3. Prepare the vector updates
        points_to_update = []
        for record, sparse_embedding in zip(records, sparse_embeddings):
            points_to_update.append(
                models.PointVectors(
                    id=record.id,
                    vector={
                        "sparse": models.SparseVector(
                            indices=sparse_embedding.indices.tolist(),
                            values=sparse_embedding.values.tolist()
                        )
                    }
                )
            )
        
        # 4. Inject the new sparse vectors without touching the existing dense ones
        client.update_vectors(
            collection_name=collection_name,
            points=points_to_update
        )
        
        processed += len(records)
        if processed % 2000 == 0 or processed == total_points:
            print(f"Progress: Backfilled {processed}/{total_points} chunks...")

        # If offset is None, we have reached the end of the database
        if offset is None:
            break
            
    print(f"\nBackfill Complete! Time taken: {time.time() - start_time:.2f} seconds")

if __name__ == "__main__":
    backfill_sparse_vectors()