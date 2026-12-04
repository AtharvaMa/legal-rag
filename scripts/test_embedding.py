from sentence_transformers import SentenceTransformer

def test_model():
    print("Downloading and loading BAAI/bge-m3... (This may take a few minutes the first time)")
    
    # Load the model
    model = SentenceTransformer("BAAI/bge-m3")

    # Sample legal texts
    texts = [
        "The accused was convicted under Section 304A.",
        "The court considered negligence resulting in death."
    ]

    print("Generating embeddings...")
    embeddings = model.encode(
        texts,
        normalize_embeddings=True
    )

    # Print the shape to verify
    print(f"Success! Embedding shape: {embeddings.shape}")
    print("If you see (2, 1024), the model is working perfectly.")

if __name__ == "__main__":
    test_model()