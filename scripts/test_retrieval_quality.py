"""Test retrieval to understand the actual behavior."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer
from fastembed import SparseTextEmbedding

print("Loading models...")
dense_model = SentenceTransformer("BAAI/bge-m3")
sparse_model = SparseTextEmbedding("Qdrant/bm25")

print("Connecting to Qdrant...")
client = QdrantClient(path="data/qdrant_db")

query = "What is the punishment for murder under BNS?"
print(f"\nQuery: {query}")

# Dense embedding
dense_vec = dense_model.encode(query, normalize_embeddings=True).tolist()

# Sparse embedding
sparse_gen = list(sparse_model.embed([query]))[0]
sparse_vec = models.SparseVector(
    indices=sparse_gen.indices.tolist(),
    values=sparse_gen.values.tolist()
)

# Dense only search
print("\n=== DENSE-ONLY SEARCH (top 10) ===")
dense_results = client.query_points(
    collection_name="legal_documents",
    query=dense_vec,
    using="dense",
    limit=10,
    with_payload=True
)
for i, pt in enumerate(dense_results.points):
    p = pt.payload
    print(f"  {i+1}. score={pt.score:.4f} doc_id={p.get('document_id','N/A')} "
          f"type={p.get('document_type','N/A')} section={p.get('legal_section','N/A')} "
          f"text[:100]={p.get('text','')[:100]}")

# Sparse only search
print("\n=== SPARSE-ONLY SEARCH (top 10) ===")
sparse_results = client.query_points(
    collection_name="legal_documents",
    query=sparse_vec,
    using="sparse",
    limit=10,
    with_payload=True
)
for i, pt in enumerate(sparse_results.points):
    p = pt.payload
    print(f"  {i+1}. score={pt.score:.4f} doc_id={p.get('document_id','N/A')} "
          f"type={p.get('document_type','N/A')} section={p.get('legal_section','N/A')} "
          f"text[:100]={p.get('text','')[:100]}")

# Hybrid RRF
print("\n=== HYBRID RRF SEARCH (top 10) ===")
hybrid_results = client.query_points(
    collection_name="legal_documents",
    prefetch=[
        models.Prefetch(query=dense_vec, using="dense", limit=20),
        models.Prefetch(query=sparse_vec, using="sparse", limit=20)
    ],
    query=models.FusionQuery(fusion=models.Fusion.RRF),
    limit=10,
    with_payload=True
)
for i, pt in enumerate(hybrid_results.points):
    p = pt.payload
    print(f"  {i+1}. score={pt.score:.4f} doc_id={p.get('document_id','N/A')} "
          f"type={p.get('document_type','N/A')} section={p.get('legal_section','N/A')} "
          f"text[:100]={p.get('text','')[:100]}")

# Second query
query2 = "What does Section 103 BNS say?"
print(f"\n\nQuery: {query2}")
dense_vec2 = dense_model.encode(query2, normalize_embeddings=True).tolist()
sparse_gen2 = list(sparse_model.embed([query2]))[0]
sparse_vec2 = models.SparseVector(
    indices=sparse_gen2.indices.tolist(),
    values=sparse_gen2.values.tolist()
)

print("\n=== HYBRID RRF for 'Section 103 BNS' ===")
results2 = client.query_points(
    collection_name="legal_documents",
    prefetch=[
        models.Prefetch(query=dense_vec2, using="dense", limit=20),
        models.Prefetch(query=sparse_vec2, using="sparse", limit=20)
    ],
    query=models.FusionQuery(fusion=models.Fusion.RRF),
    limit=10,
    with_payload=True
)
for i, pt in enumerate(results2.points):
    p = pt.payload
    print(f"  {i+1}. score={pt.score:.4f} doc_id={p.get('document_id','N/A')} "
          f"type={p.get('document_type','N/A')} section={p.get('legal_section','N/A')} "
          f"text[:100]={p.get('text','')[:100]}")

client.close()
print("\nDone.")
