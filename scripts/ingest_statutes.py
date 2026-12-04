import json
import uuid
import time
from pathlib import Path
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer
from fastembed import SparseTextEmbedding

def ingest_statutes_and_index():
    jsonl_path = "data/statutes.jsonl"
    db_path = "data/qdrant_db"
    collection_name = "legal_documents"
    batch_size = 64

    if not Path(jsonl_path).exists():
        print(f"Error: Could not find {jsonl_path}. Make sure scripts/fetch_statutes.py ran successfully.")
        return

    print("Loading Dense Embedding Model (BAAI/bge-m3)...")
    dense_model = SentenceTransformer("BAAI/bge-m3")

    print("Loading Sparse Embedding Model (Qdrant/bm25)...")
    sparse_model = SparseTextEmbedding("Qdrant/bm25")

    print(f"Connecting to Qdrant at {db_path}...")
    client = QdrantClient(path=db_path)

    # 1. Ingest Chunks in Batches
    print(f"\nReading {jsonl_path} and upserting into '{collection_name}'...")
    start_time = time.time()
    batch = []
    total_uploaded = 0

    def process_and_upload(batch_items):
        texts = [item["text"] for item in batch_items]
        
        # Dense embeddings
        dense_vectors = dense_model.encode(texts, normalize_embeddings=True).tolist()
        
        # Sparse embeddings
        sparse_generators = list(sparse_model.embed(texts))
        
        points = []
        for i, item in enumerate(batch_items):
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, item.get("id", str(uuid.uuid4()))))
            payload = {"text": item["text"]}
            payload.update(item.get("metadata", {}))
            
            points.append(
                models.PointStruct(
                    id=point_id,
                    vector={
                        "dense": dense_vectors[i],
                        "sparse": models.SparseVector(
                            indices=sparse_generators[i].indices.tolist(),
                            values=sparse_generators[i].values.tolist()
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
            item = json.loads(line)
            if "metadata" not in item:
                item["metadata"] = {}
            item["metadata"]["document_type"] = "statute"
            
            batch.append(item)
            if len(batch) == batch_size:
                process_and_upload(batch)
                total_uploaded += len(batch)
                print(f"Uploaded {total_uploaded} statutory sections...")
                batch = []

        if batch:
            process_and_upload(batch)
            total_uploaded += len(batch)

    print(f"\nFinished Ingestion! Total statutory points added: {total_uploaded} ({time.time() - start_time:.2f}s)")

    # 2. Create Payload Index for document_type
    print("Ensuring payload index for 'document_type' exists...")
    try:
        client.create_payload_index(
            collection_name=collection_name,
            field_name="document_type",
            field_schema=models.PayloadSchemaType.KEYWORD
        )
        print("Payload index created successfully.")
    except Exception as e:
        print(f"Payload index status: {e}")

    # Clean disconnect
    client.close()

if __name__ == "__main__":
    ingest_statutes_and_index()