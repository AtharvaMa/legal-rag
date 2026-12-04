import time
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer

try:
    from fastembed import SparseTextEmbedding
except ImportError:
    print("Please run: pip install fastembed")
    exit(1)

def test_hybrid_retrieval():
    # A query specifically designed to test both semantic meaning and exact keyword retrieval
    query_text = "What is negligence under Section 304A?"
    collection_name = "legal_documents"
    db_path = "data/qdrant_db"

    print("Loading Dense Model (BAAI/bge-m3)...")
    dense_model = SentenceTransformer("BAAI/bge-m3")
    
    print("Loading Sparse Model (Qdrant/bm25)...")
    sparse_model = SparseTextEmbedding("Qdrant/bm25")

    client = QdrantClient(path=db_path)

    # 1. Generate Both Vectors
    dense_vector = dense_model.encode(query_text, normalize_embeddings=True).tolist()
    
    # Fastembed generates an object containing the specific token indices and their calculated weights
    sparse_generator = list(sparse_model.embed([query_text]))[0]
    sparse_vector = models.SparseVector(
        indices=sparse_generator.indices.tolist(),
        values=sparse_generator.values.tolist()
    )

    print(f"\nExecuting Hybrid Search for: '{query_text}'")
    start_time = time.time()

    # 2. Concurrent Search & RRF Fusion
    search_response = client.query_points(
        collection_name=collection_name,
        prefetch=[
            # Semantic Search
            models.Prefetch(
                query=dense_vector,
                using="dense",
                limit=20
            ),
            # Lexical / Exact Keyword Search
            models.Prefetch(
                query=sparse_vector,
                using="sparse",
                limit=20
            )
        ],
        query=models.FusionQuery(fusion=models.Fusion.RRF),
        limit=10,
        with_payload=True
    )

    # 3. Display Results
    points = search_response.points
    print(f"Found {len(points)} fused results in {time.time() - start_time:.2f} seconds.\n")
    print("=" * 60)
    
    for i, point in enumerate(points, 1):
        payload = point.payload
        case_name = payload.get("case_name", "Unknown Case")
        
        # The score here is now the normalized RRF score, not cosine distance
        print(f"RANK {i} | Fused Score: {point.score:.4f}")
        print(f"Case: {case_name}")
        print(f"Text Snippet: {payload.get('text', '')[:250]}...")
        print("-" * 60)

if __name__ == "__main__":
    test_hybrid_retrieval()