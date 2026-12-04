# 04: Research Questions and Novelty

**Status:** Hypothesis (requires validation)  
**Last Updated:** 2026-10-21  
**Evidence:** Architecture analysis, literature context (to be verified)

---

## 4.1 Candidate Research Questions

### Candidate A: Hybrid Retrieval Comparison for Legal IR

**Question:** How do dense retrieval, sparse retrieval, and hybrid retrieval (dense + sparse + reranking) compare for retrieving relevant Indian legal judgments in response to natural language queries?

**Testable:** ✅ Yes  
**Feasible:** ✅ Yes (system implements all three methods)  
**Novel:** ⚠️ Requires literature review (hybrid retrieval is established, but legal domain application may be underexplored)

**System Support:**
- Dense-only: Use BGE-M3 without sparse vectors
- Sparse-only: Use BM25 without dense vectors
- Hybrid (RRF): Current implementation
- Hybrid (Reranked): Current implementation with cross-encoder

**Evidence:** `scripts/retrieval_pipeline.py` implements all components

**Evaluation Requirements:**
- Gold standard: Manual relevance judgments for n≥50 legal queries
- Metrics: Recall@k, Precision@k, nDCG@k, MRR
- Baselines: Dense-only, Sparse-only, Hybrid (RRF), Hybrid (Reranked)
- Ablations: Effect of initial_k, final_k, reranking model

**Feasibility:** **HIGH** (system already implements, needs evaluation dataset)

---

### Candidate B: Chunking Strategy Impact

**Question:** How do chunking strategies (fixed-size vs. legal-structure-aware) and retrieval parameters (initial_k, final_k) affect retrieval relevance, context quality, and answer faithfulness for legal RAG?

**Testable:** ⚠️ Partially (requires re-chunking corpus)  
**Feasible:** ⚠️ Moderate (expensive to re-index)  
**Novel:** ✅ Likely (legal chunking strategies underexplored)

**System Support:**
- Current: Legal-structure-aware (800 tokens, 100 overlap)
- Alternatives: Fixed 500, Fixed 1000, Sentence-based, Paragraph-based

**Evidence:** `scripts/chunk_documents.py:20-98`

**Evaluation Requirements:**
- Re-chunk corpus with each strategy
- Re-embed and re-index for each strategy (expensive)
- Test same queries against each index
- Measure: Retrieval metrics + answer quality + citation accuracy

**Feasibility:** **MODERATE** (requires significant compute for re-indexing)

---

### Candidate C: Corpus Coverage and Failure Analysis

**Question:** How do retrieval quality and answer faithfulness change when the relevant legal authority is missing, outdated, or outside the indexed corpus?

**Testable:** ✅ Yes  
**Feasible:** ✅ Yes (requires adversarial test set)  
**Novel:** ✅ Yes (failure mode analysis for legal RAG is important)

**System Support:**
- Current corpus: Supreme Court 2020-2025
- Test queries about: High Court cases, pre-2020 cases, statutes not in corpus, BNS provisions

**Evidence:** Corpus gaps documented in `03_corpus_and_legal_coverage.md`

**Evaluation Requirements:**
- Adversarial test set: Queries known to require missing documents
- Metrics: Abstention rate, incorrect answer rate, hallucination rate
- Qualitative analysis: How does system fail? (wrong retrieval, hallucinated citation, etc.)

**Feasibility:** **HIGH** (interesting failure analysis, no re-indexing needed)

---

### Candidate D: Citation Accuracy and Faithfulness

**Question:** How does retrieval and reranking configuration affect answer correctness, citation support, and unsupported legal claims in generated answers?

**Testable:** ✅ Yes  
**Feasible:** ⚠️ Moderate (requires extensive manual validation)  
**Novel:** ✅ Yes (citation accuracy for legal RAG is critical)

**System Support:**
- Current: Qwen3:4b with citation prompt
- Variables: Retrieval quality (affects context), prompt engineering (affects faithfulness)

**Evidence:** `scripts/llm_generator.py:135-142` (prompt enforces citations)

**Evaluation Requirements:**
- Gold answers with verified citations
- Manual fact-checking of generated answers
- Metrics: Citation precision, citation recall, unsupported claim rate, faithfulness score
- Human evaluation: Legal experts verify correctness

**Feasibility:** **MODERATE** (requires expert legal annotation)

---

## 4.2 Recommended Primary Research Question

### **Selected: Candidate A (Hybrid Retrieval Comparison)**

**Why:**
1. **Testable with existing system** - No re-chunking or re-indexing needed
2. **Clear experimental design** - Controlled ablation study
3. **Reproducible** - Can compare against reported baselines
4. **Practical impact** - Informs retrieval method choice for legal IR practitioners
5. **Feasible evaluation** - Relevance judgments are standard IR task

**Reframed Research Question:**

> **"How do dense, sparse, and hybrid retrieval methods compare for retrieving relevant passages from Indian Supreme Court judgments in response to natural language legal queries, and how does cross-encoder reranking affect retrieval quality?"**

---

## 4.3 Recommended Secondary Research Questions

### **Secondary A: Citation Accuracy (Candidate D - subset)**

**Focus:** "How accurately does the RAG system cite retrieved sources, and what is the rate of unsupported claims in generated answers?"

**Why:**
- Critical for legal domain credibility
- Measures generation faithfulness (not just retrieval)
- Complements retrieval evaluation

**Scope:** Evaluate on 50-100 queries with manual fact-checking

---

### **Secondary B: Corpus Coverage Failure Analysis (Candidate C - qualitative)**

**Focus:** "Under what conditions does the system fail to retrieve relevant legal authority, and how does it behave when the answer is not in the corpus?"

**Why:**
- Identifies system limitations
- Informs future corpus expansion
- Characterizes failure modes for users

**Scope:** Adversarial test set (n=20-30 queries), qualitative analysis

---

## 4.4 Novelty Assessment (Preliminary)

### What This Work Is

**An empirical evaluation study** comparing retrieval methods for legal IR, with a focus on:
- Indian legal domain (underexplored vs. US/EU legal IR)
- Hybrid retrieval (dense + sparse + reranking)
- RAG faithfulness for legal text

### What This Work Is Not

**NOT a novel algorithm** - Uses existing models (BGE-M3, BM25, cross-encoder, Qwen3)  
**NOT a novel architecture** - RAG is a standard pattern  
**NOT a novel dataset** (if corpus is publicly available) - Supreme Court judgments may be already published

### Potential Contributions

1. **Empirical Comparison**
   - First (or among first?) systematic comparison of dense/sparse/hybrid retrieval for **Indian** legal judgments
   - Quantitative results on retrieval quality for legal queries

2. **Legal RAG Evaluation**
   - Citation accuracy metrics for legal RAG
   - Failure mode analysis for corpus coverage issues

3. **Reproducible Benchmark** (if corpus can be shared)
   - Open-source code + corpus + evaluation queries
   - Enables future method comparisons

4. **Practical Guidance**
   - Retrieval method recommendations for legal IR practitioners
   - Chunking and indexing strategies for legal text

### Novelty Status: ⚠️ **REQUIRES LITERATURE REVIEW**

**Must Verify:**
- Has hybrid retrieval been evaluated on Indian legal text before?
- Are there existing benchmarks for Indian legal IR?
- What retrieval methods do commercial legal databases use?
- Has anyone published citation accuracy metrics for legal RAG?

**Evidence Required:** Systematic literature search (ACM, IEEE, arXiv, legal IR workshops, legal NLP conferences)

---

## 4.5 Related Work (To Be Searched)

### Search Strategy

**Databases:**
- ACM Digital Library
- IEEE Xplore
- arXiv (cs.IR, cs.CL)
- Google Scholar
- Legal IR workshops (COLIEE, JURIX, ICAIL)

**Keywords:**
- "legal information retrieval"
- "legal document retrieval"
- "case law retrieval"
- "hybrid retrieval" + "legal"
- "dense retrieval" + "legal"
- "RAG" + "legal"
- "Indian legal IR" / "Indian case law retrieval"
- "citation accuracy" + "legal AI"
- "faithfulness" + "legal text generation"

**Time Range:** 2018-2026 (transformer era)

---

### Expected Prior Work Categories

1. **General Hybrid Retrieval**
   - ColBERT, SPLADE, E5, BGE families
   - RRF, reciprocal rank fusion
   - Cross-encoder reranking (MonoT5, etc.)

2. **Legal Information Retrieval**
   - COLIEE shared tasks (case law retrieval, legal Q&A)
   - Statute retrieval
   - Precedent retrieval
   - Legal summarization

3. **RAG and Faithfulness**
   - Retrieval-augmented generation surveys
   - Faithfulness metrics (FactScore, etc.)
   - Citation evaluation
   - Hallucination detection

4. **Indian Legal NLP**
   - Any prior work on Indian legal text processing
   - Indian legal datasets

**Action Required:** Conduct systematic literature review BEFORE claiming novelty

---

## 4.6 Baseline Comparisons

### Internal Baselines (Feasible)

1. **Dense-only (BGE-M3)**
   - Disable sparse vectors in Qdrant query
   - Use only dense similarity search

2. **Sparse-only (BM25)**
   - Disable dense vectors in Qdrant query
   - Use only sparse retrieval

3. **Hybrid (RRF Fusion)**
   - Current implementation without reranking
   - `initial_k = final_k` (skip reranking step)

4. **Hybrid + Reranking**
   - Current full pipeline (best system)

### External Baselines (Requires Implementation)

5. **BM25 (Elasticsearch baseline)**
   - Traditional keyword search
   - Gold standard for comparison

6. **Dense retrieval (DPR-style)**
   - Alternative dense model (e.g., all-MiniLM, E5)

7. **SPLADE (learned sparse)**
   - State-of-art learned sparse model

**Feasibility:**
- Internal baselines: **HIGH** (just disable components)
- External baselines: **MODERATE** (requires re-indexing)

---

## 4.7 Experimental Design (Preliminary)

### Independent Variables

1. **Retrieval Method** (4 levels)
   - Dense-only
   - Sparse-only
   - Hybrid (RRF)
   - Hybrid + Reranking

2. **Retrieval Parameters** (if studied)
   - initial_k: {10, 20, 30, 50}
   - final_k: {3, 5, 8, 10}

### Dependent Variables

**Retrieval Metrics:**
- Recall@{5, 10, 20}
- Precision@{5, 10}
- nDCG@{5, 10}
- MRR (Mean Reciprocal Rank)

**Generation Metrics:**
- Answer correctness (human-rated, 1-5 scale)
- Faithfulness (% claims supported by retrieved docs)
- Citation accuracy (% correct citations)
- Unsupported claim rate

**Efficiency Metrics:**
- Latency (seconds per query)
- Throughput (queries per second)

### Control Variables

- Same corpus for all conditions
- Same queries for all conditions
- Same generation model (Qwen3:4b)
- Same prompt template
- Same chunk size (800 tokens)
- Same hardware (for fair latency comparison)

### Sample Size

- **Queries:** n ≥ 50 (minimum for statistical power)
- **Relevance judgments:** 3 per query (pooling top-10 from each system)
- **Generation evaluation:** Subset of 50 queries

---

## 4.8 Evaluation Dataset Requirements

### Query Set Characteristics

**Diversity:**
- Semantic queries: "What are the penalties for drunk driving?"
- Keyword queries: "Section 304A IPC"
- Mixed queries: "Supreme Court ruling on right to privacy Article 21"
- Complex queries: "Can a contract be void due to coercion under Indian Contract Act?"

**Difficulty Levels:**
- Easy: Single relevant judgment exists in corpus
- Medium: Multiple relevant judgments, need ranking
- Hard: Relevant judgment exists but uses different terminology
- Impossible: Relevant judgment NOT in corpus (adversarial)

**Legal Domains:**
- Criminal law
- Civil law
- Constitutional law
- Contract law
- Property law
- Family law

**Evidence Required:** Manually curated query set with known relevant judgments

---

### Gold Standard Creation

**Method 1: Manual Annotation (Preferred)**
- Legal expert (or researcher with legal training) creates queries
- Expert identifies relevant judgments for each query
- Expert rates relevance: {Not Relevant, Partially Relevant, Highly Relevant}
- Inter-annotator agreement on subset (if multiple annotators)

**Method 2: Citation-Based (Alternative)**
- Extract queries from legal textbooks or articles
- Use cited cases as gold relevant judgments
- Verify those cases are in corpus

**Method 3: Synthetic (Last Resort)**
- Generate queries from judgment summaries
- Use originating judgment as relevant
- **Problem:** May favor retrieval that matches summary style

**Recommendation:** Method 1 (manual, expert-created queries)

---

## 4.9 Novelty Threats

### Threat 1: Hybrid Retrieval Already Well-Studied

**Risk:** Dense + sparse + reranking is a standard pipeline (ColBERT-v2, many commercial systems)

**Mitigation:**
- Focus on **legal domain specificity** (Indian law)
- Quantify benefit for **this corpus and query distribution**
- Compare against legal IR baselines (BM25 on Manupatra, etc.)

### Threat 2: Indian Legal IR Already Explored

**Risk:** Prior work on Indian legal retrieval exists but not found yet

**Mitigation:**
- Conduct thorough literature review
- Contact Indian legal NLP researchers
- Check FIRE (Forum for Information Retrieval Evaluation) - Indian IR shared tasks

### Threat 3: Corpus Already Published

**Risk:** Supreme Court judgments 2020-2025 are public domain, no novel dataset

**Mitigation:**
- Contribution is **evaluation and benchmark**, not corpus itself
- Provide clean, chunked, indexed version with query set
- Reproducible evaluation protocol

---

## 4.10 Research Positioning

### If Novel

**Positioning:** "First systematic comparison of dense, sparse, and hybrid retrieval for Indian Supreme Court judgments, with evaluation of citation accuracy in legal RAG."

**Venues:**
- SIGIR (Information Retrieval)
- CIKM (Information & Knowledge Management)
- COLIEE (Competition on Legal Information Extraction/Entailment)
- ICAIL (International Conference on AI and Law)
- arXiv preprint

### If Not Novel (Prior Work Exists)

**Positioning:** "Reproducible benchmark and empirical validation of hybrid retrieval for Indian legal IR, extending prior work with citation accuracy analysis."

**Contribution:**
- Reproducible evaluation protocol
- Open-source implementation
- New evaluation metrics (citation accuracy)
- Failure mode analysis

**Venues:**
- Workshops (Legal NLP, Domain-Specific IR)
- Reproducibility tracks
- arXiv preprint + code release

---

## 4.11 Claims to Avoid (Without Evidence)

❌ "Novel retrieval algorithm" - Using existing models  
❌ "State-of-the-art performance" - No comparison to commercial systems  
❌ "Complete legal coverage" - Corpus is subset  
❌ "Production-ready system" - Research prototype  
❌ "Replaces legal research" - Requires disclaimer  
❌ "Novel chunking method" - Structure-aware chunking exists  
❌ "First legal RAG system" - Many legal RAG systems exist  
❌ "First Indian legal IR" - Must verify with literature  

---

## 4.12 Acceptable Claims (With Proper Evaluation)

✅ "Empirical comparison of retrieval methods for Indian legal judgments"  
✅ "Evaluation of citation accuracy in legal RAG"  
✅ "Reproducible benchmark for legal information retrieval"  
✅ "Failure mode analysis for corpus coverage limitations"  
✅ "Open-source implementation of hybrid legal retrieval"  
✅ "Quantitative results on retrieval quality for legal queries"  

---

## 4.13 Research Gap Hypothesis (To Be Verified)

**Hypothesis:** While hybrid retrieval is well-established in general IR, its application to **Indian legal text** specifically may be underexplored.

**Why Indian Legal Text May Be Different:**
1. **Legal English with Indian terminology** (laches, suo moto, etc.)
2. **Code-switching** (English + Hindi legal terms)
3. **Citation conventions** (AIR, SCC, unique formats)
4. **Structural patterns** (Indian judgment format)
5. **Dense corpus** (highly technical, domain-specific)

**Verification Required:**
- Literature search for "Indian legal IR"
- Check FIRE shared tasks (Indian IR)
- Contact Indian legal informatics researchers
- Review ICAIL, JURIX proceedings for Indian law papers

---

## 4.14 Next Steps for Novelty Assessment

1. **Conduct Literature Review** (estimated 1-2 weeks)
   - Search databases listed in 4.5
   - Identify closest prior work
   - Map gap in research space

2. **Contact Domain Experts**
   - Indian legal informatics researchers
   - COLIEE organizers
   - Legal NLP workshop organizers

3. **Revise Research Questions** based on literature findings

4. **Position Paper Appropriately**
   - If novel: Emphasize new findings
   - If not novel: Emphasize reproducibility and extension

5. **Document Related Work** in Section 08

---

## 4.15 Approval Checkpoint

**Before Proceeding to Full Evaluation:**

User must approve:
- ✅ Primary research question (Hybrid retrieval comparison)
- ✅ Secondary questions (Citation accuracy, failure analysis)
- ✅ Evaluation scope (n≥50 queries, manual relevance judgments)
- ✅ Baseline selection (internal baselines: dense, sparse, RRF, reranked)
- ✅ Metrics (Recall@k, Precision@k, nDCG, citation accuracy)

**Do NOT proceed with:**
- Creating gold annotations (without protocol approval)
- Running experiments (without evaluation design approval)
- Writing paper (without literature review and novelty verification)

**Evidence Status:** All claims in this document are **hypotheses** pending literature review and evaluation.
