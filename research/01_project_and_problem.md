# 01: Project and Problem Statement

**Status:** Verified implementation fact  
**Last Updated:** 2026-10-21  
**Evidence:** Source code inspection, documentation review

---

## 1.1 Project Overview

This is a **Retrieval-Augmented Generation (RAG) system for Indian legal judgments** that combines:
- Dense and sparse vector retrieval
- Cross-encoder reranking  
- Local LLM generation (Qwen3:4b via Ollama)

**Primary Goal:** Answer legal questions about Indian law by retrieving relevant passages from Supreme Court judgments and generating grounded, cited answers.

**Evidence:** `README.md`, `CLAUDE.md`, API endpoints in `api/main.py`

---

## 1.2 Problem Statement

### Research Problem
**How effectively can hybrid retrieval (dense + sparse + reranking) retrieve relevant legal judgments for natural language queries about Indian law, and how faithfully does the generation component ground answers in retrieved evidence?**

### Practical Problem
Legal research requires:
1. **Semantic understanding** ("What happens if I drive under the influence?")
2. **Exact terminology matching** ("Section 304A IPC")
3. **Accurate citations** (case name, citation, court, year)
4. **Grounded answers** (no hallucination of legal provisions)

A single retrieval method (dense OR sparse) may fail to handle both semantic and keyword queries effectively.

**Evidence:** System design documented in `CLAUDE.md:9-13`, retrieval pipeline in `scripts/retrieval_pipeline.py:27-105`

---

## 1.3 System Scope

### What This System Is
- A research prototype for legal information retrieval and RAG
- Focused on **Indian Supreme Court judgments** (2020-2025)
- Hybrid retrieval testbed (BGE-M3 dense + sparse, RRF fusion, cross-encoder reranking)
- Local deployment with Qdrant vector database

### What This System Is Not
- **NOT a complete Indian legal database** (missing: High Court judgments beyond corpus, statutes beyond what's indexed, legal commentary, amendments)
- **NOT a substitute for professional legal advice** (disclaimer required in any publication)
- **NOT evaluated on a gold standard** (no held-out test set with ground truth found during audit)
- **NOT production-ready** (research prototype, CPU-only inference, no authentication)

**Evidence:** 
- Corpus: `data/raw/english_2020.tar` through `english_2025.tar` (Supreme Court only)
- Missing evaluation: No files in `evaluation/` directory (empty)
- System warnings in `.env` file comments

---

## 1.4 Intended Use Cases

### Within Scope
1. **Research questions:** "How do Indian courts interpret Section X?"
2. **Case law search:** "Find judgments about drunk driving penalties"
3. **Legal concept exploration:** "What is the doctrine of promissory estoppel?"

### Out of Scope (Without Disclaimer)
1. Legal advice for specific cases
2. Real-time tracking of new judgments (corpus frozen at ingestion time)
3. Cross-jurisdictional queries (only Supreme Court of India)
4. Questions requiring statutes not in the corpus

---

## 1.5 Stakeholders and Context

### Academic Context
- IR research: hybrid retrieval for domain-specific corpora
- NLP research: faithfulness and citation accuracy in RAG
- Legal AI: specialized retrieval for legal text

### Potential Users (Research Setting)
- Legal researchers exploring case law patterns
- IR researchers testing retrieval methods
- Legal tech developers prototyping systems

### Not Intended For
- Lawyers seeking binding legal research (requires professional tools)
- Citizens seeking legal advice (requires professional counsel)
- Production legal search (requires completeness, currency, audit trails)

---

## 1.6 Key Assumptions

1. **Corpus Assumptions**
   - Supreme Court judgments 2020-2025 are representative of contemporary Indian law
   - PDF-to-text extraction (PyMuPDF) preserves sufficient structure
   - Judgments are in English (other languages excluded)

2. **Retrieval Assumptions**
   - BGE-M3 multilingual embeddings generalize to Indian legal English
   - Sparse embeddings (BM25 via fastembed) handle legal keyword matching
   - RRF fusion balances dense and sparse results
   - Cross-encoder reranking improves relevance vs. RRF alone

3. **Generation Assumptions**
   - Qwen3:4b (4B parameters) has sufficient capacity for legal reasoning
   - Prompt engineering enforces citation discipline
   - Top-5 to top-8 retrieved chunks provide sufficient context

**Evidence:** Model choices in `scripts/retrieval_pipeline.py:15-22`, generation config in `scripts/llm_generator.py:47-61`

---

## 1.7 Limitations Acknowledged Upfront

### Corpus Limitations
- **Temporal:** 2020-2025 only (missing historical precedents)
- **Jurisdictional:** Supreme Court only (missing High Courts, tribunals)
- **Coverage:** Unknown completeness (no manifest of "all SC judgments 2020-2025")
- **Metadata quality:** Fallback metadata used (`year: 2023`, `case_name: "Unknown Case"` in many chunks)

### System Limitations
- **No evaluation dataset:** No held-out test queries with gold answers
- **No baseline comparison:** No comparison to BM25-only, dense-only, or commercial systems
- **CPU-only inference:** Slow (16-20s per query after optimization)
- **Local LLM:** Qwen3:4b may produce lower-quality answers than larger models

### Research Limitations
- **No inter-annotator agreement:** Single developer, no annotation protocol
- **No error analysis:** Unknown failure modes (retrieval vs. generation errors)
- **No user study:** Unknown real-world usefulness

**Evidence:** 
- Metadata issues: `data/processed/chunks.jsonl` sample shows `"year": 2023, "case_name": "Unknown Case"` as defaults
- Empty evaluation directory: `ls evaluation/` returns empty
- Performance docs: `PERFORMANCE_OPTIMIZATION.md` confirms CPU bottleneck

---

## 1.8 Research Contribution Claims (To Be Validated)

### Potential Contributions
1. **Empirical comparison** of hybrid retrieval configurations for legal IR
2. **Faithfulness analysis** of RAG generation on legal text
3. **Open dataset/code** for Indian legal IR research (if corpus rights permit)

### Not Novel
- Using BGE-M3 (existing model)
- Hybrid retrieval (well-known technique)
- RAG architecture (standard pattern)
- Qdrant vector database (existing tool)

**This is an application and evaluation study, not a novel algorithm.**

---

## 1.9 Success Criteria (To Be Defined in Protocol)

### Retrieval Success
- Retrieved documents contain the relevant legal principle (Recall@k)
- Top-ranked documents are relevant (Precision@k, nDCG)

### Generation Success
- Answer correctness vs. gold legal principle
- Faithfulness to retrieved documents (no unsupported claims)
- Citation accuracy (correct case name, citation, court)

### System Success
- Latency acceptable for interactive use (<10s per query)
- End-to-end pipeline runs reliably

**Evidence Required:** Evaluation protocol (to be designed in `06_experimental_protocol.md`)

---

## 1.10 Timeline and Development History

**Git History:** Single commit on 2026-08-19 ("Initial commit: project structure and plan")

**Development Milestones (from documentation):**
1. Initial corpus ingestion (Aug 19-20, 2026)
2. Retrieval pipeline implementation (Aug 20, 2026)
3. Performance optimization (Aug 26, 2026 - reduced 30-35s to 16-20s)
4. LLM migration (Oct 11, 2026 - Gemini API → Qwen3:4b via Ollama)

**Status:** Prototype complete, evaluation not started

**Evidence:** 
- Git log: `77808df 2026-08-19 Initial commit`
- Documentation timestamps in `PERFORMANCE_OPTIMIZATION.md`, `LLM_MIGRATION.md`, `IMPLEMENTATION_SUMMARY.md`

---

## 1.11 Open Questions

1. **Corpus Coverage:** What fraction of SC judgments 2020-2025 are in the corpus?
2. **Metadata Quality:** How many chunks have accurate vs. fallback metadata?
3. **Baseline Performance:** How does this system compare to BM25 search on Manupatra/SCC Online?
4. **Failure Modes:** When does retrieval fail? When does generation hallucinate?
5. **User Needs:** What queries do legal researchers actually need to run?

**Next Steps:** Define evaluation protocol before making claims.
