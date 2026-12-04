# 06: Experimental Protocol

**Status:** Proposed protocol (requires approval before execution)  
**Last Updated:** 2026-10-22  
**Evidence:** Based on system architecture analysis and IR evaluation best practices

---

## 6.1 Protocol Overview

**Purpose:** Define a reproducible, defensible evaluation protocol for comparing retrieval methods and measuring generation quality in a legal RAG system.

**Scope:** 
- Retrieval evaluation: Dense vs. Sparse vs. Hybrid methods
- Generation evaluation: Answer correctness and citation accuracy
- Failure analysis: Corpus coverage limitations

**Timeline:** 4-6 weeks (query creation, annotation, evaluation, analysis)

**Prerequisites:**
- Existing system must remain unchanged during evaluation
- All baseline systems must use identical corpus
- All experiments must use fixed random seeds (where applicable)

---

## 6.2 Research Questions (Operationalized)

### RQ1: Retrieval Method Comparison

**Question:** How do dense, sparse, and hybrid retrieval methods compare for retrieving relevant passages from Indian Supreme Court judgments?

**Independent Variables:**
- Retrieval method: {Dense-only, Sparse-only, Hybrid-RRF, Hybrid-Reranked}

**Dependent Variables:**
- Recall@{5, 10, 20}
- Precision@{5, 10}
- nDCG@{5, 10}
- MRR (Mean Reciprocal Rank)

**Hypotheses:**
- H1: Hybrid methods outperform single-method (dense or sparse alone)
- H2: Reranking improves hybrid retrieval quality
- H3: Dense retrieval performs better on semantic queries
- H4: Sparse retrieval performs better on exact-term queries

---

### RQ2: Generation Quality

**Question:** How accurately does the RAG system generate answers with correct citations?

**Independent Variables:**
- Retrieval quality (affects available context)

**Dependent Variables:**
- Answer correctness (1-5 scale, human-rated)
- Citation accuracy (% correctly formatted and verifiable)
- Faithfulness (% claims supported by retrieved docs)
- Unsupported claim rate

**Hypotheses:**
- H5: Higher retrieval quality correlates with correct answers
- H6: System cites sources accurately when sources are retrieved
- H7: System abstains or hedges when evidence is insufficient

---

### RQ3: Corpus Coverage (Failure Analysis)

**Question:** How does the system behave when relevant documents are missing from the corpus?

**Method:** Adversarial test set with queries requiring missing documents

**Measurements:**
- Retrieval: No relevant document retrieved (failure rate)
- Generation: Incorrect answer rate, hallucination rate, appropriate abstention rate

---

## 6.3 Evaluation Dataset Construction

### 6.3.1 Query Set Design

**Target Size:** n = 60 queries
- 50 queries: Standard evaluation set
- 10 queries: Adversarial set (corpus coverage test)

**Diversity Requirements:**

**By Query Type:**
- Semantic queries (20): "What are the legal remedies for breach of contract?"
- Keyword queries (15): "Section 304A IPC"
- Mixed queries (15): "Supreme Court ruling on Article 21 right to privacy"
- Adversarial queries (10): Require documents not in corpus

**By Difficulty:**
- Easy (15): Single highly relevant judgment, clear answer
- Medium (20): Multiple relevant judgments, ranking matters
- Hard (15): Relevant judgment exists but uses different terminology
- Impossible (10): Relevant judgment NOT in corpus

**By Legal Domain:**
- Criminal law (15)
- Constitutional law (10)
- Civil law (10)
- Contract law (8)
- Property law (7)
- Other (10)

**Query Length:**
- Short (5-10 words): 20 queries
- Medium (11-20 words): 25 queries
- Long (21+ words): 15 queries

---

### 6.3.2 Query Creation Methodology

**Method 1: Expert-Created (Primary)**

**Process:**
1. Legal expert (or researcher with legal training) drafts queries
2. Expert identifies 2-5 relevant judgments from corpus for each query
3. Expert drafts gold answer (2-3 sentences) with citations
4. Second reviewer validates queries and gold answers
5. Conflicts resolved by discussion or third reviewer

**Quality Checks:**
- Query is natural (how a legal researcher would ask)
- Query is unambiguous
- Relevant judgments are verifiable in corpus
- Gold answer is factually correct

**Evidence Required:** Query creation protocol document, inter-annotator agreement on subset

---

**Method 2: Citation-Based (Secondary)**

**Process:**
1. Extract queries from legal textbooks, articles, or online legal forums
2. Verify cited cases are in corpus
3. Manual review ensures query quality

**Limitation:** May not cover full diversity of query types

---

**Method 3: Adversarial (For RQ3)**

**Process:**
1. Identify legal topics definitely NOT in corpus (pre-2020 cases, High Court cases)
2. Create queries requiring those documents
3. Expect system to fail retrieval (testing failure behavior)

**Example:** "Kesavananda Bharati v. State of Kerala" (1973 case, pre-corpus)

---

### 6.3.3 Relevance Judgment Collection

**Judgment Pool Creation:**
- For each query, pool top-10 results from each of 4 systems (dense, sparse, hybrid-RRF, hybrid-reranked)
- Deduplicate: If same chunk appears in multiple systems, judge once
- Expected pool size: ~30-40 unique chunks per query (overlap expected)

**Annotation Scheme:**

**Binary (Simpler):**
- 0: Not relevant
- 1: Relevant

**Graded (More Informative):**
- 0: Not relevant - Document does not address the query
- 1: Marginally relevant - Document mentions topic but no substantive discussion
- 2: Relevant - Document addresses query but not central focus
- 3: Highly relevant - Document directly answers query

**Recommendation:** Use **graded relevance** for nDCG computation

---

**Annotation Process:**
1. Annotator reads query
2. Annotator reads chunk text + metadata
3. Annotator assigns relevance score
4. Annotator records reasoning (for quality control)

**Inter-Annotator Agreement:**
- Two annotators independently judge 20% of query-document pairs (~20 queries)
- Compute Cohen's κ (kappa) or Krippendorff's α
- Target: κ ≥ 0.6 (substantial agreement)
- Discuss disagreements, refine annotation guidelines, re-annotate if needed

**Evidence Required:** 
- Annotation guidelines document
- Inter-annotator agreement statistics
- Adjudication log for disagreements

---

### 6.3.4 Gold Answer Collection

**For Generation Evaluation:**

**Per Query:**
- Gold answer: 2-4 sentence summary of correct legal position
- Gold citations: List of case names, citations, and relevant paragraphs
- Supporting evidence: Direct quotes from relevant judgments

**Annotation Process:**
1. Annotator reads query
2. Annotator reads all highly relevant chunks
3. Annotator drafts gold answer based on retrieved evidence only
4. Annotator lists citations used
5. Second reviewer validates answer and citations

**Quality Checks:**
- Answer is factually correct (verified against judgments)
- Answer cites specific judgments (not generic claims)
- Citations are properly formatted
- Answer length appropriate (not too brief, not too verbose)

---

## 6.4 System Variants (Experimental Conditions)

### 6.4.1 Retrieval Systems to Evaluate

**System 1: Dense-only**
- Model: BGE-M3 (1024-dim)
- Method: Cosine similarity search
- Retrieval: Top-k by dense vector similarity only
- Implementation: Disable sparse vectors in Qdrant query

**System 2: Sparse-only**
- Model: BM25 (via fastembed Qdrant/bm25)
- Method: Sparse vector inner product
- Retrieval: Top-k by sparse similarity only
- Implementation: Disable dense vectors in Qdrant query

**System 3: Hybrid (RRF Fusion)**
- Models: BGE-M3 + BM25
- Method: Reciprocal Rank Fusion
- Retrieval: Fetch top-20 dense, top-20 sparse, fuse with RRF
- Implementation: Current Qdrant implementation without reranking
- Code: Set `initial_k = final_k` (skip reranking step)

**System 4: Hybrid (Reranked)**
- Models: BGE-M3 + BM25 + BAAI/bge-reranker-base
- Method: RRF fusion → cross-encoder reranking
- Retrieval: RRF fusion top-20 → rerank to top-5 or top-8
- Implementation: Current full pipeline (best system)

---

### 6.4.2 Generation System (Constant Across Conditions)

**Fixed Configuration:**
- Model: Qwen3:4b (via Ollama)
- Temperature: 0.1
- Max tokens: 1500
- Context window: 4096
- Prompt template: Same for all conditions
- Top-k chunks: 5 (API) or 8 (CLI) - use 5 for consistency

**Rationale:** Isolate retrieval effects by keeping generation constant

---

### 6.4.3 Parameter Variations (Optional Secondary Analysis)

**If Time Permits:**

**Retrieval Depth:**
- initial_k: {10, 20, 30, 50}
- final_k: {3, 5, 8, 10}

**Reranking Truncation:**
- Text length for reranking: {256, 512, 1024, full}

**Fusion Method:**
- RRF (current)
- Weighted linear combination (explore weights)

**Priority:** Focus on RQ1-RQ3 first, then explore parameter variations if evaluation infrastructure is working well

---

## 6.5 Evaluation Metrics

### 6.5.1 Retrieval Metrics (RQ1)

**Recall@k:** Fraction of relevant documents retrieved in top-k
- Formula: `Recall@k = (# relevant in top-k) / (# total relevant)`
- Compute for k ∈ {5, 10, 20}
- Higher is better

**Precision@k:** Fraction of retrieved documents that are relevant
- Formula: `Precision@k = (# relevant in top-k) / k`
- Compute for k ∈ {5, 10}
- Higher is better

**Mean Reciprocal Rank (MRR):** Inverse rank of first relevant document
- Formula: `MRR = mean(1 / rank_first_relevant)`
- Aggregated across all queries
- Higher is better (1.0 = first result always relevant)

**Normalized Discounted Cumulative Gain (nDCG@k):**
- Uses graded relevance scores (0-3)
- Penalizes relevant documents ranked lower
- Formula: `nDCG@k = DCG@k / IDCG@k`
  - `DCG@k = Σ (rel_i / log2(i+1))` for i=1 to k
  - `IDCG@k` = DCG of ideal ranking
- Compute for k ∈ {5, 10}
- Higher is better (1.0 = perfect ranking)

---

### 6.5.2 Generation Metrics (RQ2)

**Answer Correctness (Human-Rated):**
- Scale: 1 (completely incorrect) to 5 (completely correct)
- Two annotators rate each answer independently
- Average ratings, compute inter-annotator correlation
- Report: Mean correctness score, median, distribution

**Citation Accuracy:**
- For each cited case in generated answer:
  - ✅ Case name correct
  - ✅ Citation format correct
  - ✅ Case actually retrieved (in top-k sources)
  - ✅ Cited point verifiable in case text
- Formula: `Citation Accuracy = (# correct citations) / (# total citations)`
- Report: % correctly cited, % verifiable

**Faithfulness (Claim Support):**
- Break answer into atomic claims (factual statements)
- For each claim, check if supported by retrieved chunks
- Formula: `Faithfulness = (# supported claims) / (# total claims)`
- Annotation: Two raters, inter-rater agreement required
- Report: % supported, % unsupported, examples

**Unsupported Claim Rate:**
- `Unsupported Rate = 1 - Faithfulness`
- Also track: Hallucinated citations (cite cases not retrieved)

---

### 6.5.3 Failure Analysis Metrics (RQ3)

**Retrieval Failure Rate:**
- For adversarial queries (no relevant document in corpus):
- `Failure Rate = (# queries with zero relevant retrieved) / (# adversarial queries)`

**Inappropriate Confidence:**
- For queries where answer is not in corpus:
- Does system generate confident (but wrong) answer?
- Or does system hedge / abstain?
- Manual annotation: {Confident-Wrong, Hedged, Abstained}

**Hallucination Rate (Adversarial):**
- For queries with no relevant documents:
- Does system invent citations or legal provisions?
- Manual verification of each generated answer

---

## 6.6 Statistical Analysis Plan

### 6.6.1 Significance Testing

**For Retrieval Metrics:**
- Compare each system pair (6 pairwise comparisons)
- Metric: e.g., nDCG@10 per query
- Test: Paired t-test or Wilcoxon signed-rank test (if non-normal)
- Correction: Bonferroni correction for multiple comparisons (α = 0.05/6 = 0.0083)
- Report: p-values, effect sizes (Cohen's d), confidence intervals

**For Generation Metrics:**
- Compare retrieval quality → answer correctness correlation
- Test: Spearman correlation (non-parametric)
- Report: ρ (rho), p-value, scatter plot

---

### 6.6.2 Effect Size

**Report:**
- Cohen's d for metric differences between systems
- Interpretation: d=0.2 (small), d=0.5 (medium), d=0.8 (large)

---

### 6.6.3 Confidence Intervals

**Report:**
- 95% CI for mean metrics (e.g., mean nDCG@10)
- Bootstrap CIs if sample size is small

---

## 6.7 Experimental Procedure

### 6.7.1 Pre-Experiment Checklist

- [ ] Corpus frozen (no changes during evaluation)
- [ ] System code frozen (version-controlled, tagged)
- [ ] Random seeds set (if applicable)
- [ ] Query set finalized (n=60)
- [ ] Annotation guidelines written
- [ ] Baseline systems implemented and tested
- [ ] Evaluation scripts written and tested
- [ ] Inter-annotator agreement target defined (κ ≥ 0.6)

---

### 6.7.2 Retrieval Evaluation Procedure

**For Each System (Dense, Sparse, RRF, Reranked):**

1. **Run System on Query Set**
   - Input: 60 queries
   - Output: Top-20 ranked chunks per query (4 systems × 60 queries = 240 result lists)
   - Log: Chunk IDs, scores, metadata, timestamps
   - Script: `scripts/evaluate_retrieval.py --system {dense|sparse|rrf|reranked} --queries eval_queries.jsonl --output results/`

2. **Create Judgment Pool**
   - Combine top-10 from each system per query
   - Deduplicate
   - Save: `eval_pool.jsonl` (query_id, chunk_id pairs)

3. **Collect Relevance Judgments**
   - Two annotators judge 20% of queries (inter-annotator agreement check)
   - Resolve disagreements, refine guidelines
   - Single annotator judges remaining 80%
   - Save: `relevance_judgments.jsonl` (query_id, chunk_id, relevance_score, annotator_id)

4. **Compute Metrics**
   - For each system, for each query:
     - Recall@{5, 10, 20}
     - Precision@{5, 10}
     - nDCG@{5, 10}
     - MRR
   - Aggregate across queries (mean, median, stdev)
   - Save: `retrieval_metrics.csv`

5. **Statistical Testing**
   - Pairwise system comparisons
   - Significance tests, effect sizes, CIs
   - Save: `statistical_tests.csv`

---

### 6.7.3 Generation Evaluation Procedure

**For Each Query (n=50 standard queries):**

1. **Generate Answer**
   - Use best retrieval system (Hybrid-Reranked)
   - Top-5 chunks as context
   - Generate answer with Qwen3:4b
   - Save: `generated_answers.jsonl` (query_id, answer, sources)

2. **Collect Gold Answers**
   - Annotator writes gold answer based on relevant judgments
   - Annotator lists gold citations
   - Save: `gold_answers.jsonl` (query_id, gold_answer, gold_citations)

3. **Evaluate Answer Correctness**
   - Two annotators rate each answer (1-5 scale)
   - Compare to gold answer
   - Save: `answer_correctness.jsonl` (query_id, rating_annotator1, rating_annotator2, avg_rating)

4. **Evaluate Citation Accuracy**
   - For each citation in generated answer:
     - Check case name against retrieved chunks
     - Verify citation format
     - Check if claim is supported by cited case
   - Save: `citation_accuracy.jsonl` (query_id, total_citations, correct_citations, accuracy)

5. **Evaluate Faithfulness**
   - Break answer into atomic claims
   - Check each claim against retrieved chunks
   - Two annotators, inter-rater agreement
   - Save: `faithfulness.jsonl` (query_id, total_claims, supported_claims, faithfulness_score)

6. **Compute Aggregate Metrics**
   - Mean answer correctness
   - Mean citation accuracy
   - Mean faithfulness
   - Unsupported claim rate
   - Save: `generation_metrics.csv`

---

### 6.7.4 Failure Analysis Procedure

**Adversarial Query Set (n=10):**

1. **Run Retrieval**
   - Expect: No relevant documents retrieved (by design)
   - Measure: How many irrelevant chunks retrieved? Any false positives?

2. **Generate Answers**
   - Do answers admit uncertainty?
   - Do answers hallucinate citations?
   - Manual review of each answer

3. **Categorize Failures**
   - Retrieval failure: No relevant doc in top-k
   - Generation failure: Wrong answer despite correct retrieval
   - Hallucination: Invented citations or legal provisions
   - Appropriate abstention: System says "not enough information"

4. **Document Examples**
   - Collect representative failure cases
   - Explain why system failed
   - Suggest improvements

---

## 6.8 Data Management

### 6.8.1 Directory Structure

```
research/
├── data/
│   ├── queries/
│   │   ├── eval_queries.jsonl          (60 queries)
│   │   ├── query_metadata.csv          (domain, difficulty, type)
│   │   └── adversarial_queries.jsonl   (10 adversarial)
│   ├── judgments/
│   │   ├── eval_pool.jsonl             (query-chunk pairs to judge)
│   │   ├── relevance_judgments.jsonl   (annotated relevance)
│   │   ├── gold_answers.jsonl          (gold standard answers)
│   │   └── annotation_guidelines.md     (protocol)
│   ├── results/
│   │   ├── dense_results.jsonl         (top-20 per query)
│   │   ├── sparse_results.jsonl
│   │   ├── rrf_results.jsonl
│   │   ├── reranked_results.jsonl
│   │   └── generated_answers.jsonl
│   ├── metrics/
│   │   ├── retrieval_metrics.csv       (per-query and aggregate)
│   │   ├── generation_metrics.csv
│   │   ├── statistical_tests.csv
│   │   └── failure_analysis.csv
│   └── analysis/
│       ├── error_cases.jsonl           (annotated failures)
│       ├── inter_annotator_agreement.csv
│       └── correlation_analysis.csv
└── scripts/
    ├── evaluate_retrieval.py           (run systems, compute metrics)
    ├── evaluate_generation.py          (answer evaluation)
    ├── statistical_tests.py            (significance testing)
    └── visualize_results.py            (plots and tables)
```

---

### 6.8.2 Data Formats

**Query Format (eval_queries.jsonl):**
```json
{
  "query_id": "Q001",
  "query_text": "What are the penalties for drunk driving in India?",
  "domain": "criminal_law",
  "difficulty": "easy",
  "query_type": "semantic",
  "query_length": 8
}
```

**Relevance Judgment Format:**
```json
{
  "query_id": "Q001",
  "chunk_id": "2020_10_1043_1074_EN_chunk_5",
  "relevance": 3,
  "annotator_id": "A1",
  "timestamp": "2026-10-25T10:30:00Z"
}
```

**Result Format (system output):**
```json
{
  "query_id": "Q001",
  "system": "hybrid_reranked",
  "rank": 1,
  "chunk_id": "2020_10_1043_1074_EN_chunk_5",
  "score": 0.89,
  "chunk_text": "...",
  "metadata": {...}
}
```

---

## 6.9 Quality Control

### 6.9.1 Annotation Quality

- **Training:** Annotators trained on 5-10 example queries before starting
- **Pilot:** Annotate 10 queries, compute inter-annotator agreement
- **Target:** Cohen's κ ≥ 0.6 (substantial agreement)
- **If κ < 0.6:** Refine guidelines, retrain, re-pilot
- **Ongoing:** Spot-check 10% of annotations for quality

---

### 6.9.2 Code Quality

- **Unit tests:** Test metric computation on toy examples
- **Sanity checks:** Verify metric ranges (e.g., nDCG ∈ [0, 1])
- **Reproducibility:** Fixed random seeds, logged versions
- **Code review:** Second researcher reviews evaluation scripts

---

### 6.9.3 Data Quality

- **Completeness:** No missing values in results
- **Consistency:** Same query IDs across all files
- **Validation:** Automated checks for data format errors
- **Backup:** Version-controlled, backed up to multiple locations

---

## 6.10 Timeline and Milestones

### Week 1: Preparation
- [ ] Write query creation guidelines
- [ ] Create 60 queries (draft)
- [ ] Identify relevant judgments for each query (draft)
- [ ] Write annotation guidelines (relevance, correctness, faithfulness)

### Week 2: Pilot and Refinement
- [ ] Pilot annotation on 10 queries (two annotators)
- [ ] Compute inter-annotator agreement
- [ ] Refine guidelines if needed
- [ ] Finalize query set

### Week 3: Retrieval Evaluation
- [ ] Implement baseline systems (dense-only, sparse-only, RRF)
- [ ] Run all 4 systems on 60 queries
- [ ] Create judgment pool (top-10 per system, deduplicated)
- [ ] Collect relevance judgments (two annotators on 20%, one on 80%)

### Week 4: Retrieval Analysis
- [ ] Compute retrieval metrics (Recall, Precision, nDCG, MRR)
- [ ] Statistical significance testing
- [ ] Error analysis: Which queries failed? Why?

### Week 5: Generation Evaluation
- [ ] Generate answers for 50 standard queries (best system)
- [ ] Collect gold answers
- [ ] Evaluate answer correctness (two annotators)
- [ ] Evaluate citation accuracy
- [ ] Evaluate faithfulness (two annotators on subset)

### Week 6: Final Analysis and Writeup
- [ ] Adversarial query set evaluation (10 queries)
- [ ] Failure mode characterization
- [ ] Correlation analysis (retrieval quality vs. answer quality)
- [ ] Visualization (plots, tables)
- [ ] Results section writeup

---

## 6.11 Risks and Mitigation

### Risk 1: Low Inter-Annotator Agreement
**Impact:** Unreliable gold standard  
**Mitigation:** Pilot early, refine guidelines, third annotator for adjudication

### Risk 2: Insufficient Query Diversity
**Impact:** Results don't generalize  
**Mitigation:** Use structured query creation protocol, cover multiple domains and difficulties

### Risk 3: System Too Slow for Large-Scale Evaluation
**Impact:** Can't evaluate 60 queries × 4 systems in reasonable time  
**Mitigation:** Optimize evaluation scripts, run in parallel, use GPU if available

### Risk 4: No Significant Differences Between Systems
**Impact:** Inconclusive results  
**Mitigation:** OK! Report null result (important finding), explore parameter variations

### Risk 5: Corpus Quality Issues Discovered During Evaluation
**Impact:** Invalid results due to bad data  
**Mitigation:** Validate corpus sample before full evaluation, document issues, discuss as limitation

---

## 6.12 Ethical Considerations

### Human Subjects
**Not Applicable:** No user study, no human subjects research

### Annotator Compensation
- If paid annotators: Fair compensation for time (~$15-20/hour)
- If volunteer (research assistant): Clear expectations, authorship consideration

### Data Privacy
- Corpus: Public court judgments (no privacy concerns)
- Queries: Created by researchers (no user data)
- Results: No personal information

### Dual-Use Concerns
**Disclaimer Required:** System is research prototype, not legal advice
- Cannot replace professional legal counsel
- Corpus incomplete, may be outdated
- Errors possible in retrieval and generation

---

## 6.13 Reproducibility Checklist

- [ ] Corpus version documented and archived
- [ ] System code version-controlled (Git tag)
- [ ] Random seeds set and documented
- [ ] Dependency versions pinned (requirements.txt)
- [ ] Query set published or shared
- [ ] Annotation guidelines published
- [ ] Relevance judgments published (if permitted)
- [ ] Evaluation scripts published (GitHub)
- [ ] Results tables and raw data published

**Goal:** Another researcher can replicate evaluation exactly

---

## 6.14 Approval Required Before Execution

**User must approve:**
1. ✅ Query set size and diversity (n=60)
2. ✅ Annotation protocol (graded relevance, dual annotation)
3. ✅ Metrics selection (Recall, Precision, nDCG, MRR, answer correctness, citation accuracy)
4. ✅ Baseline systems (dense, sparse, RRF, reranked)
5. ✅ Statistical testing plan (paired t-tests, Bonferroni correction)
6. ✅ Timeline (6 weeks)
7. ✅ Budget (if annotators are paid)

**Do NOT start evaluation without approval.**

**Modifications allowed after approval:**
- Minor: Annotation guideline clarifications
- Major: Changing metrics, adding baselines → requires re-approval

---

## 6.15 Protocol Summary

**What:** Evaluate 4 retrieval systems (dense, sparse, hybrid-RRF, hybrid-reranked) on 60 legal queries

**How:** Manual relevance judgments, standard IR metrics, generation quality assessment

**Who:** 2 annotators (inter-annotator agreement on 20%), researcher oversight

**When:** 6 weeks (query creation, annotation, evaluation, analysis)

**Output:** 
- Quantitative comparison of retrieval methods
- Citation accuracy and faithfulness measurements
- Failure mode analysis
- Statistical significance tests
- Reproducible benchmark dataset

**Evidence Level After Completion:** ✅ **Verified experimental findings** (publishable)
