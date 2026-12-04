import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
import json
import asyncio

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from llm_generator import generate_legal_answer, generate_legal_answer_stream
from retrieval_pipeline import LegalRetriever


app = FastAPI(title="Legal RAG API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

retriever = None


class AskRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)


@app.on_event("startup")
def load_retriever():
    global retriever
    retriever = LegalRetriever(db_path=str(ROOT_DIR / "data" / "qdrant_db"))


@app.on_event("shutdown")
def close_retriever():
    if retriever is not None:
        retriever.client.close()


@app.get("/api/health")
def health():
    return {"status": "ok", "retriever_loaded": retriever is not None}


@app.post("/api/ask")
def ask(request: AskRequest):
    if retriever is None:
        raise HTTPException(status_code=503, detail="Retriever is still loading")

    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    try:
        chunks = retriever.retrieve_and_rerank(query, initial_k=20, final_k=5)
        answer = generate_legal_answer(query, chunks)
        sources = [
            {
                "document_id": result["point"].id,
                "case_name": result["point"].payload.get("case_name", "N/A"),
                "citation": result["point"].payload.get("citation", "N/A"),
                "page": result["point"].payload.get("page", "N/A"),
                "score": float(result["rerank_score"]),
            }
            for result in chunks
        ]
        return {"query": query, "answer": answer, "sources": sources}
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


@app.post("/api/ask-stream")
async def ask_stream(request: AskRequest):
    """Streaming endpoint that shows thinking progress in real-time"""
    if retriever is None:
        raise HTTPException(status_code=503, detail="Retriever is still loading")

    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    async def stream_response():
        try:
            # Retrieve chunks
            chunks = retriever.retrieve_and_rerank(query, initial_k=20, final_k=5)

            # Send sources first
            sources = [
                {
                    "document_id": str(result["point"].id),
                    "case_name": result["point"].payload.get("case_name", "N/A"),
                    "citation": result["point"].payload.get("citation", "N/A"),
                    "page": result["point"].payload.get("page", "N/A"),
                    "score": float(result["rerank_score"]),
                }
                for result in chunks
            ]
            yield json.dumps({"type": "sources", "sources": sources}) + "\n"

            # Stream generation
            for chunk in generate_legal_answer_stream(query, chunks):
                yield chunk
                await asyncio.sleep(0)  # Allow other tasks to run

        except Exception as error:
            yield json.dumps({"type": "error", "message": str(error)}) + "\n"

    return StreamingResponse(
        stream_response(),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )


app.mount("/", StaticFiles(directory=str(ROOT_DIR / "frontend"), html=True), name="frontend")