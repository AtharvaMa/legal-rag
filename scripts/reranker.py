from typing import List, Dict, Any
from sentence_transformers import CrossEncoder

class LegalReranker:
    def __init__(self, model_name: str = "BAAI/bge-reranker-base"):
        print(f"Loading Cross-Encoder Reranker: {model_name}...")
        self.reranker = CrossEncoder(model_name)

    def rerank(self, query: str, candidate_points: List[Any], top_k: int = 8) -> List[Dict[str, Any]]:
        """
        Takes Qdrant ScoredPoint objects, scores (query, text) pairs via CrossEncoder,
        and returns the top_k candidates sorted by cross-encoder relevance score.
        """
        if not candidate_points:
            return []

        # Extract text snippets from payloads
        texts = [point.payload.get("text", "") for point in candidate_points]
        
        # Build [query, document] pairs
        pairs = [[query, text] for text in texts]
        
        # Compute cross-encoder relevance scores
        scores = self.reranker.predict(pairs)

        # Structure ranked items with metadata fallback safety
        ranked_candidates = []
        for i, point in enumerate(candidate_points):
            payload = point.payload or {}
            
            # Map potential schema keys
            case_title = (
                payload.get("case_name") or 
                payload.get("title") or 
                payload.get("case_title") or 
                payload.get("doc_id") or 
                "Unknown Case"
            )
            citation = (
                payload.get("citation") or 
                payload.get("source") or 
                payload.get("file_name") or 
                "Unknown Citation"
            )

            ranked_candidates.append({
                "point_id": point.id,
                "case_name": case_title,
                "citation": citation,
                "text": payload.get("text", ""),
                "metadata": payload,
                "initial_rrf_score": float(point.score),
                "rerank_score": float(scores[i])
            })

        # Sort descending by cross-encoder score
        ranked_candidates.sort(key=lambda x: x["rerank_score"], reverse=True)

        return ranked_candidates[:top_k]