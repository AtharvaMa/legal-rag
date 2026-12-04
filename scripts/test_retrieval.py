import time
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

def test_retrieval():
    query_text = "What is negligence under Indian law?"
    collection_name = "legal_documents"
    db_path = "data/qdrant_db"

    print("Loading embedding model (BAAI/bge-m3)...")
    model = SentenceTransformer("BAAI/bge-m3")

    print(f"Connecting to Qdrant database at {db_path}...")
    client = QdrantClient(path=db_path)

    print(f"\nSearching for: '{query_text}'")
    start_time = time.time()
    
    # 1. Embed the query
    query_vector = model.encode(query_text, normalize_embeddings=True).tolist()

    # 2. Search Qdrant using the modern 'query_points' API
    search_response = client.query_points(
        collection_name=collection_name,
        query=query_vector,
        using="dense",       # Explicitly telling Qdrant to search against our dense vectors
        limit=10,
        with_payload=True    # Ensures we get our text and metadata back
    )

    # query_points returns a response object, so we extract the '.points' list
    points = search_response.points

    # 3. Display the results
    print(f"Found {len(points)} results in {time.time() - start_time:.2f} seconds.\n")
    print("=" * 60)
    
    for i, point in enumerate(points, 1):
        payload = point.payload
        case_name = payload.get("case_name", "Unknown Case")
        citation = payload.get("citation", "Unknown Citation")
        text = payload.get("text", "No text available.")
        
        # Format the text slightly so it doesn't flood your console
        preview_text = text[:300] + "..." if len(text) > 300 else text
        
        print(f"RANK {i} | Score: {point.score:.4f}")
        print(f"Case: {case_name}")
        print(f"Citation: {citation}")
        print(f"Text Snippet: {preview_text}")
        print("-" * 60)

if __name__ == "__main__":
    test_retrieval()