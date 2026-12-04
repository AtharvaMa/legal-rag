import re
import time
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer, CrossEncoder

# Expansion mapping for standard Indian legal statute abbreviations
LEGAL_ABBREVIATIONS = {
    r"\bBNS\b": "BNS Bharatiya Nyaya Sanhita",
    r"\bBNSS\b": "BNSS Bharatiya Nagarik Suraksha Sanhita",
    r"\bIPC\b": "IPC Indian Penal Code",
    r"\bCrPC\b": "CrPC Code of Criminal Procedure",
    r"\bCPC\b": "CPC Code of Civil Procedure",
    r"\bIEA\b": "IEA Indian Evidence Act",
    r"\bBSA\b": "BSA Bharatiya Sakshya Adhiniyam",
}

def expand_legal_query(query: str) -> str:
    expanded = query
    for pattern, replacement in LEGAL_ABBREVIATIONS.items():
        expanded = re.sub(pattern, replacement, expanded, flags=re.IGNORECASE)
    return expanded

try:
    from fastembed import SparseTextEmbedding
except ImportError:
    print("Please run: pip install fastembed")
    exit(1)

class LegalRetriever:
    def __init__(self, db_path="data/qdrant_db", collection_name="legal_documents"):
        self.collection_name = collection_name
        
        print("Loading Dense Embedding Model (BAAI/bge-m3)...")
        self.dense_model = SentenceTransformer("BAAI/bge-m3")
        
        print("Loading Sparse Embedding Model (Qdrant/bm25)...")
        self.sparse_model = SparseTextEmbedding("Qdrant/bm25")
        
        print("Loading Cross-Encoder Reranker (BAAI/bge-reranker-base)...")
        self.reranker = CrossEncoder("BAAI/bge-reranker-base")
        
        print(f"Connecting to Qdrant at {db_path}...")
        self.client = QdrantClient(path=db_path)

    def retrieve_and_rerank(self, query: str, initial_k: int = 30, final_k: int = 8):
        start_time = time.time()
        search_query = expand_legal_query(query)

        # ---------------------------------------------------------
        # STAGE 1: HYBRID RETRIEVAL (Prefetch 50, Fuse to 30)
        # ---------------------------------------------------------
        print(f"[Timing] Starting dense encoding...")
        dense_start = time.time()
        dense_vector = self.dense_model.encode(
            search_query,
            normalize_embeddings=True,
            batch_size=1,
            show_progress_bar=False
        ).tolist()
        print(f"[Timing] Dense encoding took: {time.time() - dense_start:.2f}s")

        print(f"[Timing] Starting sparse encoding (query_embed)...")
        sparse_start = time.time()
        # Use query-side embedding call (query_embed) for sparse query
        sparse_generator = list(self.sparse_model.query_embed(search_query))[0]
        sparse_vector = models.SparseVector(
            indices=sparse_generator.indices.tolist(),
            values=sparse_generator.values.tolist()
        )
        print(f"[Timing] Sparse encoding took: {time.time() - sparse_start:.2f}s")

        print(f"[Timing] Querying Qdrant (prefetch=50, fusion={initial_k})...")
        qdrant_start = time.time()
        prefetch_limit = max(50, initial_k)
        search_response = self.client.query_points(
            collection_name=self.collection_name,
            prefetch=[
                models.Prefetch(query=dense_vector, using="dense", limit=prefetch_limit),
                models.Prefetch(query=sparse_vector, using="sparse", limit=prefetch_limit)
            ],
            query=models.FusionQuery(fusion=models.Fusion.RRF),
            limit=initial_k,
            with_payload=True
        )
        print(f"[Timing] Qdrant query took: {time.time() - qdrant_start:.2f}s")

        retrieved_points = search_response.points
        if not retrieved_points:
            return []

        # ---------------------------------------------------------
        # STAGE 2: CROSS-ENCODER RERANKING (Evaluate up to 1500 chars)
        # ---------------------------------------------------------
        print(f"[Timing] Starting reranking of {len(retrieved_points)} documents...")
        rerank_start = time.time()
        cross_encoder_inputs = [
            [search_query, point.payload.get("text", "")[:1500]]  # Up to 1500 chars for reranker
            for point in retrieved_points
        ]

        rerank_scores = self.reranker.predict(
            cross_encoder_inputs,
            batch_size=16,
            show_progress_bar=False
        )
        print(f"[Timing] Reranking took: {time.time() - rerank_start:.2f}s")

        q_upper = query.upper()
        is_statute_query = any(k in q_upper for k in ["BNS", "BNSS", "IPC", "CRPC", "SECTION", "SANHITA", "PENAL CODE"])

        reranked_results = []
        for i, point in enumerate(retrieved_points):
            score = float(rerank_scores[i])
            payload = point.payload or {}
            doc_type = payload.get("document_type")
            if is_statute_query and doc_type == "statute":
                score += 0.05

            reranked_results.append({
                "point": point,
                "rerank_score": score
            })
            
        reranked_results.sort(key=lambda x: x["rerank_score"], reverse=True)
        final_results = reranked_results[:final_k]
        
        print(f"\nPipeline completed in {time.time() - start_time:.2f} seconds.")
        return final_results

# ---------------------------------------------------------------------------
# INTERACTIVE TEST MODE
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("LEGAL RETRIEVAL PIPELINE - Interactive Test Mode")
    print("=" * 70)
    print("\nLoading embedding models and reranker...")
    print("Please wait...\n")

    retriever = LegalRetriever()

    print("\n" + "=" * 70)
    print("✓ Models loaded successfully!")
    print("=" * 70)
    print("\nYou can now test retrieval for legal queries.")
    print("Type 'exit', 'quit', or 'q' to exit.\n")

    try:
        while True:
            query = input("\n🔍 Enter search query: ").strip()

            if query.lower() in ["exit", "quit", "q"]:
                print("\nExiting... Goodbye!")
                break

            if not query:
                print("⚠️  Please enter a valid query.")
                continue

            print(f"\nExecuting Pipeline for query: '{query}'")
            final_chunks = retriever.retrieve_and_rerank(query, initial_k=30, final_k=8)

            if not final_chunks:
                print("⚠️  No results found.")
                continue

            print("\n" + "=" * 70)
            print(f"TOP {len(final_chunks)} RESULTS")
            print("=" * 70)
            for i, result in enumerate(final_chunks, 1):
                chunk = result["point"]
                rerank_score = result["rerank_score"]
                payload = chunk.payload

                print(f"\nRANK {i} | Rerank Score: {rerank_score:.4f} | RRF Score: {chunk.score:.4f}")
                print(f"Case / Act: {payload.get('case_name', payload.get('act_name', 'Unknown'))}")
                print(f"Section / Citation: {payload.get('legal_section', payload.get('citation', 'Unknown'))}")
                print(f"Text Snippet: {payload.get('text', '')[:200]}...")
                print("-" * 70)

    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Exiting...")

    finally:
        retriever.client.close()
        print("Connection closed. Goodbye!")
