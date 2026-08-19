# Legal RAG System

A hybrid Retrieval-Augmented Generation (RAG) system for querying Indian legal
documents — statutes, Supreme Court judgments, and High Court judgments —
with accurate citation tracking back to source law and case law.

## Problem

Legal research requires precise retrieval of relevant statutes and case law,
with answers grounded in verifiable sources. A naive RAG pipeline (PDF ->
embeddings -> LLM) is not sufficient for legal text, where exact terminology
(e.g. "Section 304A", "Article 21") matters as much as semantic meaning, and
every claim needs to be traceable to a specific document, section, and page.

## Architecture

Corpus (statutes, SC judgments, HC judgments) -> text extraction -> cleaning
and metadata generation -> legal-aware chunking -> dual embedding (BGE-M3
dense + sparse) -> Qdrant vector store -> query preprocessing -> hybrid
retrieval (dense + sparse fusion) -> reranking -> top chunks -> LLM ->
answer with legal citations.

## Dataset

- **Statutes / Acts** — BNS, BNSS, BSA, Motor Vehicles Act, IT Act, Companies
  Act, Contract Act, Constitution, Consumer Protection Act, etc. Answers
  "what does the law say" questions.
- **Supreme Court judgments** — from the Indian Supreme Court Judgments
  open dataset. Provides judicial interpretation.
- **High Court judgments** — from the Indian High Court Judgments open
  dataset. Broader case-law coverage.

Each chunk carries metadata: document_id, document_type, court, case_name,
date, citation, section, act, page, chunk_id, source, language. This is
what allows the system to answer with real citations instead of unsourced
text.

## Chunking strategy

Legal documents are chunked by structure, not fixed token windows — facts,
issues, arguments, applicable law, analysis, judgment/ratio, conclusion —
then sub-chunked within each section. Starting configuration: 500-800 token
chunks with 80-120 token overlap, tuned empirically (tested at 500/100,
700/100, 800/120).

## Retrieval

- **Dense retrieval** (BGE-M3 embeddings) — handles semantic queries like
  "can police seize my vehicle if I violate traffic rules" even without
  exact keyword overlap.
- **Sparse retrieval** (BGE-M3 sparse / BM25) — handles exact-term queries
  like "Section 185 Motor Vehicles Act."
- **Fusion** — dense and sparse results combined via reciprocal rank fusion
  or weighted fusion, producing a top 20-50 candidate set.
- **Reranking** — a cross-encoder/reranker narrows the top 20-50 down to
  the top 5-10 chunks actually sent to the LLM.
- **Query routing** — statutory questions prioritize Acts/statutes;
  case-law questions prioritize judgments; general questions search both.

## Generation rules

1. Answer only from retrieved legal sources.
2. If evidence isn't found, say so explicitly rather than guessing.
3. Never invent sections or citations.
4. Always cite sources (document, section, case name, page).

## Evaluation

- **Retrieval**: Recall@5, Recall@10, Precision@5, MRR, nDCG
- **Generation**: faithfulness, answer relevance, context relevance,
  citation accuracy (via RAGAS)

A held-out set of (question, expected answer, expected source, expected
section) pairs is used to measure these against real legal questions.

## Tech stack

| Component        | Technology                    |
|-------------------|-------------------------------|
| Language          | Python                        |
| PDF extraction    | PyMuPDF                       |
| Chunking          | Custom legal-aware chunker    |
| Embeddings        | BGE-M3                        |
| Vector DB         | Qdrant                        |
| Sparse retrieval  | BGE-M3 / BM25                 |
| Reranker          | BGE reranker / cross-encoder  |
| Backend           | FastAPI                       |
| LLM               | Llama / Qwen / Gemini (TBD)   |
| Evaluation        | RAGAS                         |
| Frontend          | React                         |
| Deployment        | Docker                        |

## Project structure

legal-rag/
├── data/
│ ├── raw/
│ ├── processed/
│ └── metadata/
├── ingestion/
│ ├── pdf_loader.py
│ ├── text_cleaner.py
│ ├── metadata_extractor.py
│ └── chunker.py
├── embeddings/
│ └── bge_m3.py
├── vectorstore/
│ └── qdrant.py
├── retrieval/
│ ├── dense.py
│ ├── sparse.py
│ ├── hybrid.py
│ └── reranker.py
├── generation/
│ ├── prompt.py
│ └── llm.py
├── evaluation/
│ ├── dataset.py
│ ├── retrieval_metrics.py
│ └── ragas_eval.py
├── api/
│ └── main.py
└── frontend/
└── ...


## Development phases

1. **Dataset** (1-2 days) — download corpus, extract text, clean, generate metadata
2. **Ingestion** (2-3 days) — legal chunking, BGE-M3 embeddings, Qdrant upload
3. **Basic RAG** (1-2 days) — question -> Qdrant -> top chunks -> LLM -> answer
4. **Hybrid RAG** (2-3 days) — dense + sparse + fusion + filtering
5. **Reranking + citations** (2-3 days)
6. **Evaluation** (2-4 days) — RAGAS metrics, held-out question set
7. **UI + deployment** (2-4 days) — React frontend, Docker

## Scaling approach

Start with 1,000-2,000 documents to validate the retrieval and chunking
strategy against ~50-100 real legal questions. Only after retrieval quality
is confirmed good should the remaining corpus be ingested — avoids wasted
compute on a pipeline that later turns out to need rework.