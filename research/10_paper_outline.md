# 10: Paper Outline and Structure

**Status:** Draft outline (to be filled after evaluation)  
**Last Updated:** 2026-10-22  
**Purpose:** Guide paper writing after experiments are complete

---

## 10.1 Target Venues

### Primary Targets

**Option 1: SIGIR (ACM SIGIR Conference on Research and Development in Information Retrieval)**
- Focus: Information retrieval research
- Relevance: Hybrid retrieval comparison, domain-specific IR
- Deadline: Typically February for July conference
- Format: Full paper (8-10 pages + references)

**Option 2: CIKM (ACM International Conference on Information and Knowledge Management)**
- Focus: Information systems, IR, knowledge management
- Relevance: Applied IR, RAG systems
- Deadline: Typically May for October conference
- Format: Full paper (10 pages + references)

**Option 3: COLIEE Workshop (Competition on Legal Information Extraction/Entailment)**
- Focus: Legal information processing
- Relevance: Legal IR, case law retrieval
- Co-located with: ICAIL or JURIX
- Format: Workshop paper (6-8 pages)

### Alternative Targets

**Option 4: ICAIL (International Conference on AI and Law)**
- Focus: AI applications in law
- Relevance: Legal RAG, AI for legal research
- Biennial conference
- Format: Full paper (10 pages)

**Option 5: arXiv Preprint**
- For rapid dissemination
- Can be submitted to conference later
- No page limit

---

## 10.2 Paper Structure (Full Paper Format)

### Estimated Page Budget (10 pages)

- Abstract: 0.5 pages
- Introduction: 1.5 pages
- Related Work: 1.5 pages
- System and Corpus: 1.5 pages
- Experimental Design: 1.5 pages
- Results: 2 pages
- Discussion: 1 page
- Limitations and Conclusion: 0.5 pages
- References: ~2 pages (not counted in page limit typically)

---

## 10.3 Detailed Outline

### Abstract (250 words)

**Structure:**
1. **Context** (2 sentences): Legal information retrieval challenges, importance of grounding in case law
2. **Problem** (2 sentences): Need for effective retrieval methods for legal judgments, citation accuracy critical
3. **Method** (3 sentences): Compare dense, sparse, hybrid retrieval on Indian SC judgments 2020-2025; evaluate with n=60 queries; measure retrieval quality and citation accuracy
4. **Results** (2 sentences): [To be filled after experiments] Hybrid+reranking achieves X% Recall@10, Y% citation accuracy
5. **Conclusion** (1 sentence): Findings inform retrieval method choice for legal IR systems

---

### 1. Introduction (1.5 pages)

**1.1 Motivation (3-4 paragraphs)**

Para 1: Legal research importance and challenges
- Legal research requires finding relevant precedents
- Manual search in large case law databases is time-consuming
- Need for effective IR systems to support legal professionals

Para 2: RAG for legal domain
- Retrieval-augmented generation (RAG) combines IR + LLM generation
- Critical for legal domain: answers must be grounded in authoritative sources
- Citation accuracy paramount (hallucinated citations are unacceptable)

Para 3: Hybrid retrieval methods
- Dense retrieval (embeddings) handles semantic queries
- Sparse retrieval (BM25) handles exact-term queries
- Hybrid methods combine both, reranking refines
- Empirical comparison needed for legal domain

Para 4: Indian legal context
- Indian legal system relatively unexplored in IR research
- Supreme Court of India judgments available as open data
- Unique characteristics: Indian English, citation conventions, legal structure

**1.2 Contributions (1 paragraph)**

This paper contributes:
1. Empirical comparison of dense, sparse, and hybrid retrieval for Indian Supreme Court judgments
2. Evaluation of citation accuracy and faithfulness in legal RAG
3. Reproducible evaluation dataset with n=60 queries and relevance judgments
4. Open-source implementation and benchmark
5. Failure mode analysis for corpus coverage limitations

**1.3 Paper Organization (1 paragraph)**

---

### 2. Related Work (1.5 pages)

**2.1 Hybrid Retrieval Methods (0.5 pages)**

- Dense retrieval (BERT, ColBERT, embeddings)
- Sparse retrieval (BM25, SPLADE)
- Fusion methods (RRF, weighted combination)
- Reranking (cross-encoders, MonoT5)
- [Cite key papers found in literature review]

**Gap:** Limited evaluation on legal documents

**2.2 Legal Information Retrieval (0.5 pages)**

- Challenges of legal IR (terminology, precedent structure, citation graphs)
- Prior work: COLIEE shared tasks, case law retrieval, statute retrieval
- Legal IR benchmarks
- [Cite legal IR papers]

**Gap:** Few systematic comparisons of retrieval methods for Indian legal text

**2.3 RAG and Faithfulness (0.5 pages)**

- RAG architecture (Lewis et al., 2020)
- Faithfulness evaluation (FactScore, etc.)
- Hallucination detection
- Citation accuracy in generation
- [Cite RAG and faithfulness papers]

**Gap:** Limited work on citation accuracy for legal RAG

**Our Position:** We provide empirical comparison of retrieval methods on Indian legal corpus with focus on citation accuracy.

---

### 3. System and Corpus (1.5 pages)

**3.1 Corpus (0.7 pages)**

- Source: Indian Supreme Court judgments 2020-2025
- Statistics: 4,833 documents, 95,185 chunks
- Preprocessing: PDF extraction → cleaning → legal-aware chunking
- Chunking strategy: 800 tokens, 100 overlap, section-boundary aware
- Metadata: document_id, court, case_name, citation (quality limitations noted)

[Table: Corpus Statistics]

**3.2 System Architecture (0.8 pages)**

- **Retrieval components:**
  - Dense: BGE-M3 (1024-dim)
  - Sparse: BM25 (via fastembed)
  - Hybrid: RRF fusion in Qdrant
  - Reranking: BAAI/bge-reranker-base
  
- **Generation component:**
  - Model: Qwen3:4b (local via Ollama)
  - Prompt: Enforces citation discipline
  - Context: Top-5 chunks

[Figure: System Architecture Diagram]

**3.3 Implementation Details**
- Vector database: Qdrant (local)
- Distance metric: Cosine (dense), inner product (sparse)
- Parameters: initial_k=20, final_k=5

---

### 4. Experimental Design (1.5 pages)

**4.1 Research Questions (0.2 pages)**

RQ1: How do dense, sparse, and hybrid retrieval compare for Indian legal judgments?  
RQ2: How accurate are citations in generated answers?  
RQ3: How does the system behave when relevant documents are missing?

**4.2 Evaluation Dataset (0.5 pages)**

- Query set: n=60 (50 standard + 10 adversarial)
- Query diversity: semantic, keyword, mixed; criminal, civil, constitutional
- Query creation: Expert-created with gold answers
- Relevance judgments: Graded (0-3), dual annotation for 20%
- Inter-annotator agreement: κ=[report value]

[Table: Query Set Characteristics]

**4.3 System Variants (0.3 pages)**

1. Dense-only: BGE-M3 alone
2. Sparse-only: BM25 alone
3. Hybrid (RRF): Fusion without reranking
4. Hybrid (Reranked): Full pipeline (best system)

**4.4 Evaluation Metrics (0.5 pages)**

**Retrieval:**
- Recall@{5,10,20}, Precision@{5,10}, nDCG@{5,10}, MRR

**Generation:**
- Answer correctness (1-5 scale, human-rated)
- Citation accuracy (% correct citations)
- Faithfulness (% claims supported)

**Statistical Testing:**
- Paired t-tests, Bonferroni correction (α=0.05/6)
- Effect sizes (Cohen's d)

---

### 5. Results (2 pages)

**5.1 Retrieval Evaluation (RQ1) (1 page)**

[Table: Retrieval Metrics for All Systems]
- Rows: Dense-only, Sparse-only, Hybrid-RRF, Hybrid-Reranked
- Columns: Recall@10, Precision@10, nDCG@10, MRR
- Significance markers: * p<0.05, ** p<0.01

**Key Findings:**
- [To be filled] Hybrid-Reranked achieves highest metrics
- [To be filled] Reranking improves nDCG by X% over RRF alone
- [To be filled] Dense outperforms sparse on semantic queries
- [To be filled] Sparse outperforms dense on keyword queries

[Figure: Box plots of nDCG@10 across systems]

[Figure: Recall@k vs. k for each system]

**5.2 Generation Evaluation (RQ2) (0.5 pages)**

[Table: Generation Quality Metrics]
- Answer correctness: Mean=X.X ± Y.Y (scale 1-5)
- Citation accuracy: Z% citations correct
- Faithfulness: W% claims supported

**Key Findings:**
- [To be filled] X% of answers rated ≥4 (mostly/completely correct)
- [To be filled] Citation accuracy varies by retrieval quality (correlation)
- [To be filled] Y% of answers contain unsupported claims

**5.3 Failure Analysis (RQ3) (0.5 pages)**

**Adversarial Queries (n=10):**
- Retrieval failure rate: X/10 queries
- Generation behavior: [Characterize how system responds]
- Hallucination rate: Y% invent citations

**Error Categorization:**
- Corpus gap: No relevant document exists
- Retrieval error: Relevant document exists but not retrieved
- Generation error: Retrieved correctly but wrong answer

[Table: Failure Mode Distribution]

---

### 6. Discussion (1 page)

**6.1 Key Insights (0.4 pages)**

- Hybrid retrieval outperforms single-method (confirms prior work, extends to legal domain)
- Reranking provides measurable benefit despite computational cost
- Citation accuracy depends on retrieval quality (correlation observed)
- System failure graceful when corpus incomplete (or: system hallucinates, requires mitigation)

**6.2 Implications for Legal IR (0.3 pages)**

- Practitioner guidance: Recommend hybrid+reranking for legal IR
- Trade-offs: Latency vs. accuracy (reranking adds 10s but improves nDCG by X%)
- Corpus requirements: Coverage gaps significantly impact answer quality

**6.3 Comparison to Prior Work (0.3 pages)**

- How our results compare to COLIEE baselines (if applicable)
- How our citation accuracy compares to other legal generation systems (if found in literature)
- Novel aspects: First systematic comparison for Indian legal corpus

---

### 7. Limitations and Future Work (0.5 pages)

**7.1 Limitations**

- Corpus: 2020-2025 only, Supreme Court only, metadata quality issues
- Evaluation: Small sample (n=60), researcher-created queries
- System: CPU-only, 4B model, no comparison to commercial systems
- Generalization: Indian legal domain only

**7.2 Future Work**

- Expand corpus: High Courts, pre-2020 cases, statutes
- Larger evaluation: Real user queries, user study
- System improvements: GPU acceleration, larger LLMs, query preprocessing
- Cross-domain evaluation: Other legal systems, other languages

---

### 8. Conclusion (0.25 pages)

**Para 1: Summary**
- Compared retrieval methods for Indian SC judgments
- Found hybrid+reranking superior (quantitative results)
- Evaluated citation accuracy and faithfulness

**Para 2: Contributions**
- Reproducible benchmark, open-source code
- Empirical evidence for method selection
- Characterization of failure modes

**Para 3: Impact**
- Informs legal IR system design
- Highlights importance of corpus coverage
- Provides foundation for future legal RAG research

---

## 10.4 Figures and Tables (Tentative)

### Figures (5-6 total)

1. **System Architecture Diagram** (Section 3.2)
   - Shows: PDF → Chunks → Embeddings → Hybrid Search → Reranking → Generation
   
2. **Retrieval Method Comparison (Box Plots)** (Section 5.1)
   - Y-axis: nDCG@10, X-axis: System variant
   - Shows distribution across queries
   
3. **Recall Curves** (Section 5.1)
   - Y-axis: Recall, X-axis: k (5, 10, 20)
   - Lines: Each system variant
   
4. **Retrieval Quality vs. Answer Correctness (Scatter Plot)** (Section 5.2)
   - X-axis: nDCG@10, Y-axis: Answer correctness rating
   - Shows correlation
   
5. **Failure Mode Analysis (Stacked Bar Chart)** (Section 5.3)
   - Categories: Corpus gap, Retrieval error, Generation error
   - Shows distribution
   
6. **Query Difficulty Distribution (Histogram)** (Section 4.2)
   - Categories: Easy, Medium, Hard
   - Across legal domains

### Tables (4-5 total)

1. **Corpus Statistics** (Section 3.1)
   - Documents, Chunks, Years, Size, etc.
   
2. **Query Set Characteristics** (Section 4.2)
   - Query type, Domain, Difficulty distributions
   
3. **Retrieval Metrics Comparison** (Section 5.1)
   - Main results table: All systems, all metrics
   
4. **Generation Quality Metrics** (Section 5.2)
   - Answer correctness, Citation accuracy, Faithfulness
   
5. **Statistical Significance Matrix** (Section 5.1 or Appendix)
   - Pairwise p-values for all system comparisons

---

## 10.5 Writing Guidelines

### Style

- **Active voice preferred:** "We evaluated four systems" not "Four systems were evaluated"
- **Precise claims:** "Hybrid-Reranked achieved 0.82 nDCG@10" not "performed well"
- **Acknowledge limitations:** Transparent about scope and validity threats
- **Cite evidence:** Every claim backed by results table/figure or citation

### Common Pitfalls to Avoid

❌ "Our novel algorithm..." → ✅ "We compare existing methods on a new corpus"  
❌ "State-of-the-art results" → ✅ "Hybrid-Reranked achieved X% Recall@10"  
❌ "Significantly better" → ✅ "Significantly better (p<0.01, d=0.8)"  
❌ "Complete legal coverage" → ✅ "4,833 SC judgments from 2020-2025"  
❌ "Our system is ready for production" → ✅ "Research prototype demonstrates feasibility"

---

## 10.6 Supplementary Materials

**To Include (GitHub Repo / Appendix):**

1. **Code:**
   - Evaluation scripts
   - Metric computation
   - Statistical tests
   
2. **Data (if shareable):**
   - Query set (60 queries)
   - Relevance judgments
   - Gold answers
   - System outputs
   
3. **Extended Results:**
   - Per-query metrics
   - Additional ablations
   - Qualitative examples (failure cases)
   
4. **Reproducibility:**
   - requirements.txt (pinned versions)
   - Model versions
   - Random seeds
   - Full experimental protocol

---

## 10.7 Review Criteria (Anticipated)

**Reviewers will assess:**

1. **Novelty:** Is this a new contribution? (Empirical evaluation on new corpus = yes)
2. **Rigor:** Is methodology sound? (Controlled evaluation, statistical testing = yes)
3. **Reproducibility:** Can others replicate? (Code, data, protocol shared = yes)
4. **Significance:** Does it matter? (Legal IR important, results inform practice = yes)
5. **Clarity:** Is paper well-written? (Follow outline, clear claims = aim for yes)

**Potential Reviewer Concerns:**
- "Small evaluation set (n=60)" → Acknowledge, justify with deep analysis
- "No comparison to commercial systems" → Acknowledge as limitation
- "Limited to Indian law" → State scope clearly, recommend broader evaluation
- "Using existing models (BGE-M3)" → Emphasize empirical contribution, not algorithmic novelty

**Rebuttals (if needed):**
- Focus on reproducibility and benchmark creation as contributions
- Emphasize legal domain specificity (unique challenges)
- Highlight citation accuracy evaluation (novel for legal RAG)

---

## 10.8 Writing Timeline

**After experiments complete:**

- Week 1: Draft Results and Discussion sections
- Week 2: Draft Introduction, Related Work, System sections
- Week 3: Draft Experimental Design, Limitations, Conclusion
- Week 4: Revise, create figures/tables, polish writing
- Week 5: Internal review, address feedback
- Week 6: Finalize, format for venue, submit

**Total:** 6 weeks from experiments complete to submission

---

## 10.9 Checklist Before Submission

### Content
- [ ] All research questions answered
- [ ] All results reported with statistical tests
- [ ] Limitations section included and transparent
- [ ] Related work comprehensive (literature review complete)
- [ ] Contributions clearly stated
- [ ] Reproducibility materials prepared

### Technical
- [ ] All figures high-quality (vector graphics preferred)
- [ ] All tables formatted consistently
- [ ] Citations complete and correct (BibTeX)
- [ ] Equations numbered and referenced
- [ ] Page limit met
- [ ] Formatting matches venue template

### Ethics and Quality
- [ ] Disclaimer about not being legal advice
- [ ] Limitations acknowledged transparently
- [ ] No overclaiming (novelty, generalizability, completeness)
- [ ] All co-authors approved
- [ ] Conflicts of interest declared (if any)
- [ ] Data licensing verified
- [ ] Code license specified (e.g., MIT)

---

## 10.10 Post-Submission Plan

**If Accepted:**
- [ ] Prepare camera-ready version
- [ ] Finalize supplementary materials
- [ ] Create project website (optional)
- [ ] Release code and data on GitHub
- [ ] Announce on social media / research forums
- [ ] Present at conference

**If Rejected:**
- [ ] Read reviews carefully
- [ ] Address technical concerns
- [ ] Revise and resubmit to alternative venue
- [ ] Consider posting to arXiv regardless

**Long-term:**
- [ ] Maintain codebase (bug fixes, updates)
- [ ] Consider journal extension (more experiments, analysis)
- [ ] Build on work (expand corpus, add features)
- [ ] Engage with community (respond to issues, questions)

---

## 10.11 Summary

**Paper Type:** Empirical evaluation study  
**Primary Venue:** SIGIR, CIKM, or COLIEE  
**Target Length:** 8-10 pages  
**Key Contribution:** Reproducible comparison of retrieval methods for legal IR with citation accuracy evaluation  

**Status:** Outline ready, awaiting experimental results to fill in [To be filled] sections

**DO NOT WRITE PAPER UNTIL:**
1. ✅ Literature review complete
2. ✅ Experiments run
3. ✅ Results analyzed
4. ✅ Statistical tests performed
5. ✅ All claims backed by evidence
