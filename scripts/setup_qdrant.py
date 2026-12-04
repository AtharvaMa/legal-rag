import sys
from pathlib import Path
from qdrant_client import QdrantClient, models
try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    print("SentenceTransformers not found. Please run: pip install sentence-transformers")
    sys.exit(1)

def setup_collection():
    collection_name = "legal_documents"
    db_path = Path("data/qdrant_db")
    
    print("Loading BGE-M3 model to verify dense vector dimension...")
    # Load the model solely to check its dimension mathematically
    model = SentenceTransformer("BAAI/bge-m3")
    dense_dim = model.get_sentence_embedding_dimension()
    print(f"Verified! BGE-M3 outputs vectors with {dense_dim} dimensions.")

    print(f"Connecting to local Qdrant database at {db_path.absolute()}...")
    # This creates a persistent local SQLite/RocksDB backend in your data folder
    client = QdrantClient(path=str(db_path))

    # Check if collection already exists to avoid crashing
    if client.collection_exists(collection_name=collection_name):
        print(f"Collection '{collection_name}' already exists. Skipping creation.")
    else:
        print(f"Creating hybrid collection: '{collection_name}'...")
        
        # Create the collection with both dense and sparse configurations
        client.create_collection(
            collection_name=collection_name,
            
            # Dense vectors (Semantic Search)
            vectors_config={
                "dense": models.VectorParams(
                    size=dense_dim,
                    distance=models.Distance.COSINE
                )
            },
            
            # Sparse vectors (Keyword Search / BM25)
            sparse_vectors_config={
                "sparse": models.SparseVectorParams()
            }
        )
        
        print("Success! Collection created.")
        
    # Verify the final setup
    info = client.get_collection(collection_name=collection_name)
    print("\n--- Collection Status ---")
    print(f"Name: {collection_name}")
    print(f"Dense Vector Config: {info.config.params.vectors['dense']}")
    print(f"Sparse Vector Config: {info.config.params.sparse_vectors['sparse']}")

if __name__ == "__main__":
    setup_collection()