from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer
from fastembed import SparseTextEmbedding
from reranker import LegalReranker

def run_step19_pipeline():
    query_text = "What is the standard of proof for criminal negligence under Section 304A?"
    collection_name = "legal_documents"
    db_path = "data/qdrant_db"

    # 1. Initialize Clients & Models
    client = QdrantClient(path=db_path)
    dense_model = SentenceTransformer("BAAI/bge-m3")
    sparse_model = SparseTextEmbedding("Qdrant/bm25")
    reranker = LegalReranker()

    # 2. Retrieve Top 30 via Hybrid Search
    dense_vec = dense_model.encode(query_text, normalize_embeddings=True).tolist()
    sparse_gen = list(sparse_model.embed([query_text]))[0]
    sparse_vec = models.SparseVector(
        indices=sparse_gen.indices.tolist(),
        values=sparse_gen.values.tolist()
    )

    print("\nFetching Top 30 candidates from Qdrant Hybrid Search...")
    search_response = client.query_points(
        collection_name=collection_name,
        prefetch=[
            models.Prefetch(query=dense_vec, using="dense", limit=30),
            models.Prefetch(query=sparse_vec, using="sparse", limit=30)
        ],
        query=models.FusionQuery(fusion=models.Fusion.RRF),
        limit=30,
        with_payload=True
    )

    top_30_candidates = search_response.points
    print(f"Retrieved {len(top_30_candidates)} candidates.")

    # 3. Rerank down to Top 8
    print("Reranking 30 candidates to Top 8...")
    top_8 = reranker.rerank(query_text, top_30_candidates, top_k=8)

    # 4. Display Results
    print("\n" + "=" * 75)
    print("TOP 8 RERANKED CHUNKS FOR LLM CONTEXT")
    print("=" * 75)
    for i, item in enumerate(top_8, 1):
        print(f"RANK {i} | Cross-Encoder Score: {item['rerank_score']:.4f} | Initial RRF: {item['initial_rrf_score']:.4f}")
        print(f"Case: {item['case_name']}")
        print(f"Citation: {item['citation']}")
        print(f"Snippet: {item['text'][:250].strip()}...")
        print("-" * 75)

    client.close()

if __name__ == "__main__":
    run_step19_pipeline()