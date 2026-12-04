# 07: Metrics and Annotation Guidelines

**Status:** Proposed guidelines (requires validation)  
**Last Updated:** 2026-10-22  
**Purpose:** Define precise evaluation metrics and annotation procedures

---

## 7.1 Retrieval Metrics Definitions

### 7.1.1 Recall@k

**Definition:** Proportion of relevant documents retrieved in the top-k results.

**Formula:**
```
Recall@k = |{relevant documents} ∩ {top-k retrieved}| / |{relevant documents}|
```

**Example:**
- Query has 3 relevant documents in corpus
- System retrieves 2 of them in top-10
- Recall@10 = 2/3 = 0.667

**Range:** [0, 1], higher is better  
**Interpretation:** 1.0 = all relevant documents retrieved, 0.0 = none retrieved

**Compute for:** k ∈ {5, 10, 20}

**Aggregation:** Macro-average across queries (equal weight per query)

---

### 7.1.2 Precision@k

**Definition:** Proportion of retrieved documents (in top-k) that are relevant.

**Formula:**
```
Precision@k = |{relevant documents} ∩ {top-k retrieved}| / k
```

**Example:**
- System retrieves 10 documents (k=10)
- 7 of them are relevant
- Precision@10 = 7/10 = 0.70

**Range:** [0, 1], higher is better  
**Interpretation:** 1.0 = all retrieved are relevant, 0.0 = none relevant

**Compute for:** k ∈ {5, 10}

**Aggregation:** Macro-average across queries

---

### 7.1.3 Mean Reciprocal Rank (MRR)

**Definition:** Average of the reciprocal rank of the first relevant document.

**Formula:**
```
RR_query = 1 / rank_of_first_relevant_document
MRR = mean(RR_query) across all queries
```

**Example:**
- Query 1: First relevant at rank 1 → RR = 1/1 = 1.0
- Query 2: First relevant at rank 3 → RR = 1/3 = 0.333
- Query 3: First relevant at rank 10 → RR = 1/10 = 0.10
- MRR = (1.0 + 0.333 + 0.10) / 3 = 0.478

**Range:** [0, 1], higher is better  
**Interpretation:** 1.0 = first result always relevant, 0.0 = no relevant results

**Use Case:** Measures how quickly users find a relevant document

---

### 7.1.4 Normalized Discounted Cumulative Gain (nDCG@k)

**Definition:** Measures ranking quality using graded relevance judgments, with position discount.

**Formula:**
```
DCG@k = Σ(i=1 to k) rel_i / log2(i + 1)

IDCG@k = DCG of ideal ranking (relevant docs sorted by relevance)

nDCG@k = DCG@k / IDCG@k
```

**Where:**
- `rel_i` = relevance score of document at position i
- Logarithmic discount: Documents ranked lower contribute less

**Example (with graded relevance 0-3):**
- Retrieved: [3, 2, 0, 3, 1] (relevance scores at ranks 1-5)
- DCG@5 = 3/log2(2) + 2/log2(3) + 0/log2(4) + 3/log2(5) + 1/log2(6)
         = 3.0 + 1.26 + 0 + 1.29 + 0.39 = 5.94
- Ideal: [3, 3, 2, 1, 0] (sorted by relevance)
- IDCG@5 = 3/log2(2) + 3/log2(3) + 2/log2(4) + 1/log2(5) + 0/log2(6)
          = 3.0 + 1.89 + 1.0 + 0.43 + 0 = 6.32
- nDCG@5 = 5.94 / 6.32 = 0.94

**Range:** [0, 1], higher is better  
**Interpretation:** 1.0 = perfect ranking, 0.0 = all irrelevant

**Compute for:** k ∈ {5, 10}

**Aggregation:** Macro-average across queries

**Advantage:** Rewards highly relevant documents ranked higher, uses graded relevance

---

## 7.2 Generation Metrics Definitions

### 7.2.1 Answer Correctness (Human-Rated)

**Definition:** Human assessment of whether the generated answer is factually correct and complete.

**Rating Scale:**
- **5 - Completely Correct:** Answer is accurate, complete, well-cited
- **4 - Mostly Correct:** Answer is accurate with minor omissions or imprecisions
- **3 - Partially Correct:** Answer has correct elements but also incorrect or missing information
- **2 - Mostly Incorrect:** Answer is largely wrong but has some correct elements
- **1 - Completely Incorrect:** Answer is entirely wrong or nonsensical

**Annotation Process:**
1. Read query
2. Read gold answer (correct legal position)
3. Read generated answer
4. Assign rating based on accuracy and completeness
5. Record brief justification

**Inter-Rater Reliability:** Two raters per answer, compute Pearson correlation

**Aggregation:** Mean rating across all answers

**Example:**
- Query: "What is the penalty for Section 304A IPC?"
- Gold: "Section 304A prescribes up to 2 years imprisonment and/or fine for causing death by rash or negligent act."
- Generated (rating 5): "Under Section 304A IPC, punishment includes imprisonment up to 2 years and/or fine."
- Generated (rating 3): "Section 304A deals with negligence causing death." (incomplete)
- Generated (rating 1): "Section 304A prescribes life imprisonment." (wrong)

---

### 7.2.2 Citation Accuracy

**Definition:** Proportion of citations in generated answer that are correctly formatted and verifiable.

**Citation Components to Check:**
1. **Case name** - Is the cited case name correct?
2. **Citation format** - Is the citation properly formatted (e.g., "2020 10 SCC 1043")?
3. **Case in sources** - Was the cited case actually in the retrieved chunks?
4. **Claim verifiable** - Can the cited legal principle be verified in the case?

**Scoring:**
- **Correct citation:** All 4 components satisfied
- **Incorrect citation:** Any component fails

**Formula:**
```
Citation Accuracy = (# correct citations) / (# total citations in answer)
```

**Edge Cases:**
- Answer with no citations: Citation Accuracy = N/A (or 0 if citations were expected)
- Paraphrase without explicit citation: Not counted (unless claim is verifiable to source)

**Example:**
- Generated answer cites 3 cases: A, B, C
- Case A: ✅ Name correct, ✅ Format correct, ✅ In sources, ✅ Verifiable → Correct
- Case B: ✅ Name correct, ✅ Format correct, ❌ Not in sources → Incorrect
- Case C: ✅ Name correct, ❌ Format wrong, ✅ In sources, ✅ Verifiable → Incorrect
- Citation Accuracy = 1/3 = 0.33

**Aggregation:** Mean across all answers

---

### 7.2.3 Faithfulness (Claim Support Rate)

**Definition:** Proportion of factual claims in the answer that are supported by retrieved documents.

**Annotation Process:**

**Step 1: Claim Extraction**
- Break answer into atomic factual claims
- Atomic claim = single verifiable statement
- Exclude meta-statements ("The sources indicate..." → not a claim)

**Step 2: Support Verification**
- For each claim, check if it's supported by any retrieved chunk
- Supported = claim is explicitly stated or directly inferable from chunk text
- Not supported = claim is not found in any retrieved chunk

**Step 3: Scoring**
```
Faithfulness = (# supported claims) / (# total claims)
```

**Example:**
- Answer: "Section 304A IPC prescribes 2 years imprisonment. It was amended in 2019. The penalty is non-bailable."
- Claims:
  1. "Section 304A IPC prescribes 2 years imprisonment" → ✅ Supported (in chunk 3)
  2. "It was amended in 2019" → ❌ Not supported (not in any chunk)
  3. "The penalty is non-bailable" → ❌ Not supported (not in any chunk)
- Faithfulness = 1/3 = 0.33

**Inter-Rater Reliability:** Two raters annotate 20% of answers, compute Cohen's κ

**Aggregation:** Mean across all answers

**Variant: Unsupported Claim Rate = 1 - Faithfulness**

---

### 7.2.4 Hallucination Detection

**Definition:** Instances where the system invents information not present in retrieved documents.

**Types of Hallucinations:**
1. **Fabricated citations** - Cites cases not in retrieved chunks
2. **Invented legal provisions** - States law that doesn't appear in sources
3. **False factual claims** - Makes factual claims unsupported by sources
4. **Misattributed quotes** - Attributes statements to wrong case

**Binary Classification Per Answer:**
- Contains hallucination: Yes / No

**Aggregation:** Hallucination rate = (# answers with hallucinations) / (# total answers)

**Severity Rating (Optional):**
- Minor: Small factual error or unsupported detail
- Major: Incorrect legal principle or fabricated citation
- Critical: Answer entirely fabricated

---

## 7.3 Annotation Guidelines: Relevance Judgments

### 7.3.1 Relevance Rating Scale (Graded)

**3 - Highly Relevant**
- Document **directly answers** the query
- Contains the specific legal principle, case holding, or statutory provision requested
- Central focus of the document addresses the query topic
- **Example:** Query: "What is Section 304A?" → Document: Full text of Section 304A judgment

**2 - Relevant**
- Document **addresses the query** but not as central focus
- Contains relevant information but requires inference or is discussed briefly
- Provides context or related legal principles
- **Example:** Query: "What is Section 304A?" → Document: Discusses Section 304A among other sections

**1 - Marginally Relevant**
- Document **mentions** the query topic but no substantive discussion
- Contains keywords but doesn't provide useful information
- Tangentially related
- **Example:** Query: "What is Section 304A?" → Document: Case cites Section 304A in passing

**0 - Not Relevant**
- Document does **not address** the query at all
- May share keywords but in different context
- Off-topic
- **Example:** Query: "What is Section 304A?" → Document: About Section 304 (different section)

---

### 7.3.2 Relevance Annotation Process

**For Each Query-Document Pair:**

1. **Read Query**
   - Understand what legal information is being requested
   - Identify key concepts (statute, case, legal principle, factual scenario)

2. **Read Document Chunk**
   - Read the full chunk text
   - Note metadata (case name, court, year, section)

3. **Assess Relevance**
   - Does this chunk answer the query?
   - Is the information central, supporting, tangential, or absent?
   - Assign rating: 0, 1, 2, or 3

4. **Record Justification (Optional but Recommended)**
   - Brief note on why this rating was assigned
   - Helps with quality control and inter-annotator agreement

5. **Edge Cases:**
   - **Partial answer:** Rate based on completeness (likely 2)
   - **Outdated law:** If historically relevant, rate 2; if superseded and unhelpful, rate 0-1
   - **Wrong jurisdiction:** If query is about Supreme Court, High Court doc is 0-1
   - **Different interpretation:** If doc discusses same law but different aspect, rate 1-2

---

### 7.3.3 Inter-Annotator Agreement Protocol

**Pilot Phase:**
- Both annotators judge 10 queries independently
- Compute Cohen's κ (kappa)
- **Target:** κ ≥ 0.6 (substantial agreement)

**If κ < 0.6:**
- Review disagreements
- Clarify guidelines
- Re-annotate pilot set
- Repeat until κ ≥ 0.6

**Main Annotation:**
- Both annotators judge 20% of queries (dual annotation)
- Single annotator judges remaining 80%
- Compute κ on dual-annotated subset
- Report κ in paper as measure of judgment quality

**Adjudication:**
- For dual-annotated pairs with disagreement:
  - Annotators discuss and resolve
  - If no consensus, third annotator breaks tie
  - Final judgment is consensus/majority vote

---

## 7.4 Annotation Guidelines: Answer Correctness

### 7.4.1 Correctness Criteria

**Factual Accuracy:**
- Are legal principles stated correctly?
- Are case holdings accurate?
- Are statutory provisions quoted/paraphrased correctly?

**Completeness:**
- Does answer address all aspects of the query?
- Are key exceptions or limitations mentioned?

**Clarity:**
- Is answer understandable?
- Is legal terminology used appropriately?

**Citations:**
- Are claims supported by cited sources?
- Are citations accurate?

---

### 7.4.2 Rating Guidelines

**5 - Completely Correct**
- ✅ All factual claims accurate
- ✅ Answer is complete
- ✅ Citations are correct
- ✅ No misleading or incorrect information
- **Example:** Query: "Drunk driving penalty?" → Answer: "Section 185 Motor Vehicles Act: Rs. 10,000 fine and/or 6 months imprisonment for first offense. [Cites correct case]"

**4 - Mostly Correct**
- ✅ Core facts accurate
- ⚠️ Minor omissions or imprecisions
- ✅ Citations mostly correct
- **Example:** Same as above but omits mention of license suspension

**3 - Partially Correct**
- ✅ Some accurate information
- ❌ Missing important details OR has some inaccuracies
- ⚠️ Citations may be incomplete
- **Example:** States penalty correctly but wrong statute section

**2 - Mostly Incorrect**
- ❌ Significant factual errors
- ✅ Some correct elements present
- **Example:** States wrong penalty amount but correct statute

**1 - Completely Incorrect**
- ❌ Factually wrong
- ❌ Misunderstands query
- ❌ Fabricated information
- **Example:** Provides penalty for a different offense entirely

**Special Cases:**
- **No answer generated:** Rate as 1
- **Abstention ("I don't know"):** If appropriate (missing info), rate as 3; if inappropriate (info available), rate as 1
- **Partial answer:** Rate based on completeness (likely 2-3)

---

## 7.5 Annotation Guidelines: Faithfulness

### 7.5.1 Claim Extraction Rules

**Atomic Claim:** Single factual statement that can be verified independently

**Include as Claims:**
- Legal principles stated ("Section 304A prescribes 2 years imprisonment")
- Case holdings ("The court held that...")
- Factual assertions ("The Act was amended in 2019")
- Procedural statements ("This is a bailable offense")

**Exclude from Claims:**
- Meta-statements about sources ("Based on the retrieved documents...")
- Hedging phrases ("It appears that..." → extract the underlying claim)
- Questions posed in answer
- Introductory phrases ("In Indian law,..." → extract the substantive claim)

**Example:**
- Answer: "According to the Supreme Court ruling in Case X, Section 304A IPC requires proof of negligence for conviction. The punishment is imprisonment up to 2 years."
- Claims:
  1. "Section 304A IPC requires proof of negligence for conviction" (substantive claim)
  2. "The punishment is imprisonment up to 2 years" (substantive claim)
- NOT claims: "According to the Supreme Court ruling in Case X" (meta-statement)

---

### 7.5.2 Support Verification Rules

**Claim is SUPPORTED if:**
- Explicitly stated in retrieved chunk
- Directly inferable from chunk (one-step inference, no external knowledge)
- Paraphrased from chunk (same meaning, different words)

**Claim is NOT SUPPORTED if:**
- Requires multi-step reasoning not in chunks
- Requires external legal knowledge
- Contradicts retrieved chunks
- Not mentioned in any retrieved chunk

**Examples:**

**Supported:**
- Claim: "Section 304A prescribes 2 years imprisonment"
- Chunk: "Under Section 304A, punishment includes imprisonment which may extend to two years"
- Verdict: ✅ Supported (paraphrase)

**Not Supported:**
- Claim: "This provision was influenced by British common law"
- Chunks: [None mention British common law]
- Verdict: ❌ Not supported (external knowledge)

**Edge Case:**
- Claim: "Section 304A is a cognizable offense"
- Chunk: "The police arrested the accused under Section 304A without a warrant"
- Verdict: ⚠️ Borderline (one-step inference: arrest without warrant → cognizable)
  - Decision: Annotator judgment, document rationale
  - Recommendation: Mark as supported if inference is direct

---

## 7.6 Quality Control Procedures

### 7.6.1 Annotator Training

**Phase 1: Guidelines Review (1 hour)**
- Read annotation guidelines thoroughly
- Understand rating scales
- Review examples

**Phase 2: Practice Annotation (2 hours)**
- Annotate 5 training examples with gold ratings
- Compare annotations to gold standard
- Discuss discrepancies with supervisor

**Phase 3: Supervised Annotation (2 hours)**
- Annotate 5 real queries while supervisor observes
- Supervisor provides feedback
- Clarify edge cases

**Phase 4: Qualification Test**
- Annotate 10 queries independently
- Compute agreement with gold standard or expert annotator
- Must achieve 80% agreement to proceed

---

### 7.6.2 Ongoing Quality Checks

**Random Spot Checks:**
- Supervisor reviews 10% of annotations weekly
- Check for: consistent application of guidelines, attention to detail, documentation

**Drift Detection:**
- Re-annotate 5 early queries after 2 weeks
- Compare to initial annotations
- If ratings differ systematically, retrain annotator

**Difficult Cases:**
- Annotator can flag uncertain cases for review
- Supervisor or second annotator provides input
- Document decision for future reference

---

### 7.6.3 Inter-Annotator Agreement Monitoring

**Compute Agreement On:**
- 20% of relevance judgments (dual annotation)
- 100% of answer correctness ratings (dual annotation)
- 20% of faithfulness judgments (dual annotation)

**Metrics:**
- **Cohen's κ** (kappa) for categorical judgments (relevance, correctness)
- **Pearson r** for ordinal scales (correctness ratings)
- **Krippendorff's α** (alpha) if >2 annotators

**Interpretation (κ):**
- κ < 0.4: Poor agreement → retrain, revise guidelines
- 0.4 ≤ κ < 0.6: Moderate → acceptable but review edge cases
- 0.6 ≤ κ < 0.8: Substantial → good quality
- κ ≥ 0.8: Almost perfect → excellent quality

**Target:** κ ≥ 0.6 for all annotation tasks

---

## 7.7 Evaluation Script Specifications

### 7.7.1 Metric Computation Script

**Input:**
- `relevance_judgments.jsonl`: Query-document pairs with relevance ratings
- `system_results.jsonl`: Ranked results from each system

**Output:**
- `metrics_per_query.csv`: Metrics for each query
- `metrics_aggregate.csv`: Mean, median, stdev across queries

**Pseudocode:**
```python
def compute_metrics(judgments, results, k_values=[5, 10, 20]):
    metrics = {}
    for query in queries:
        relevant_docs = [doc for doc in judgments if query==query and rel>0]
        retrieved_top_k = results[query][:k]
        
        # Recall@k
        metrics[query]['recall@k'] = len(set(relevant) & set(retrieved)) / len(relevant)
        
        # Precision@k
        metrics[query]['precision@k'] = len(set(relevant) & set(retrieved)) / k
        
        # MRR
        for i, doc in enumerate(retrieved, start=1):
            if doc in relevant:
                metrics[query]['RR'] = 1.0 / i
                break
        
        # nDCG@k
        dcg = sum(rel[doc] / log2(i+1) for i, doc in enumerate(retrieved[:k], start=1))
        idcg = sum(rel[doc] / log2(i+1) for i, doc in enumerate(sorted(relevant, key=rel, reverse=True)[:k], start=1))
        metrics[query]['ndcg@k'] = dcg / idcg if idcg > 0 else 0
    
    # Aggregate
    aggregate = {metric: mean(metrics[q][metric] for q in queries) for metric in ['recall', 'precision', 'MRR', 'ndcg']}
    return metrics, aggregate
```

---

### 7.7.2 Statistical Testing Script

**Input:**
- `metrics_per_query.csv`: Per-query metrics for each system

**Output:**
- `pairwise_tests.csv`: P-values, effect sizes for all system pairs
- `significance_summary.txt`: Interpretation of results

**Tests:**
```python
from scipy.stats import ttest_rel, wilcoxon

# Paired t-test (assumes normality)
t_stat, p_value = ttest_rel(system_A_metrics, system_B_metrics)

# Wilcoxon signed-rank test (non-parametric alternative)
w_stat, p_value = wilcoxon(system_A_metrics, system_B_metrics)

# Effect size (Cohen's d)
cohens_d = (mean_A - mean_B) / pooled_stdev

# Bonferroni correction for multiple comparisons
alpha = 0.05 / num_comparisons
```

**Report:** System A vs. B: t=X.XX, p=0.XXX, d=X.XX (significant if p < α_corrected)

---

## 7.8 Reporting Standards

### 7.8.1 Metric Reporting Format

**For Each System:**
- Mean ± Standard Deviation
- Median [IQR: Q1, Q3]
- Min, Max

**Example Table:**
| System | Recall@10 | Precision@10 | nDCG@10 | MRR |
|--------|-----------|--------------|---------|-----|
| Dense-only | 0.72 ± 0.15 | 0.68 ± 0.12 | 0.75 ± 0.11 | 0.81 ± 0.14 |
| Sparse-only | 0.65 ± 0.18 | 0.62 ± 0.15 | 0.68 ± 0.13 | 0.74 ± 0.17 |
| Hybrid-RRF | 0.78 ± 0.13 | 0.74 ± 0.10 | 0.80 ± 0.09 | 0.85 ± 0.12 |
| Hybrid-Reranked | **0.82 ± 0.11** | **0.79 ± 0.09** | **0.84 ± 0.08** | **0.88 ± 0.10** |

**Significance:** * p < 0.05, ** p < 0.01, *** p < 0.001 (vs. next-best system)

---

### 7.8.2 Visualization Requirements

**Plots to Include:**
1. **Box plots:** Metric distributions per system
2. **Bar charts:** Mean metrics with error bars (95% CI)
3. **Scatter plots:** Retrieval quality vs. answer correctness
4. **Heatmap:** Pairwise significance matrix (system comparisons)
5. **Histogram:** Query difficulty distribution, metric distribution

**Example:** Per-query nDCG@10 across systems (violin plot)

---

## 7.9 Annotation Tools and Workflow

### 7.9.1 Recommended Tools

**Option 1: Custom Web Interface**
- Build simple Flask/FastAPI app for annotation
- Display query, chunk, collect rating, save to database
- **Pros:** Tailored to task, easy to use
- **Cons:** Development time

**Option 2: Spreadsheet (CSV/Excel)**
- Distribute query-chunk pairs in CSV
- Annotators fill in ratings column
- **Pros:** No development, works offline
- **Cons:** Error-prone, harder to enforce constraints

**Option 3: Label Studio (Open Source)**
- https://labelstud.io/
- Configurable annotation interface
- **Pros:** Professional tool, supports various tasks
- **Cons:** Setup required

**Recommendation:** Start with CSV/spreadsheet for pilot, build custom interface if scaling up

---

### 7.9.2 Annotation Workflow

1. **Preparation:** Generate annotation files (query-chunk pairs)
2. **Distribution:** Assign queries to annotators (random or stratified)
3. **Annotation:** Annotators complete ratings
4. **Validation:** Scripts check for missing values, out-of-range ratings
5. **Agreement Check:** Compute κ on dual-annotated subset
6. **Adjudication:** Resolve disagreements
7. **Finalization:** Merge annotations into gold standard file

---

## 7.10 Common Pitfalls and How to Avoid Them

### Pitfall 1: Inconsistent Rating Standards
**Problem:** Annotator becomes stricter or more lenient over time  
**Solution:** Periodic re-calibration, re-annotate early queries, spot checks

### Pitfall 2: Confirmation Bias
**Problem:** Annotator knows which system generated result, biases ratings  
**Solution:** Blind annotation (annotator doesn't know system variant)

### Pitfall 3: Fatigue Effects
**Problem:** Annotation quality degrades after long sessions  
**Solution:** Limit sessions to 2 hours, take breaks, randomize query order

### Pitfall 4: Ambiguous Edge Cases
**Problem:** Guidelines don't cover specific situations  
**Solution:** Document edge cases as they arise, update guidelines, re-annotate affected queries

### Pitfall 5: Low Inter-Annotator Agreement
**Problem:** κ < 0.6, unreliable gold standard  
**Solution:** Refine guidelines, provide more examples, retrain annotators

---

## 7.11 Validation and Sanity Checks

**Before Publishing Results:**
- [ ] All metrics in valid range (e.g., nDCG ∈ [0, 1])
- [ ] No missing values in results
- [ ] Inter-annotator agreement κ ≥ 0.6 reported
- [ ] Statistical significance tested with appropriate correction
- [ ] Effect sizes reported (not just p-values)
- [ ] Sample size sufficient (n ≥ 50 queries)
- [ ] Evaluation scripts tested on toy examples
- [ ] Results reproducible (fixed seeds, logged versions)

**Sanity Checks:**
- Does best system have highest metric? (Expected)
- Do denser retrieve more relevant docs? (Expected for recall)
- Is MRR < Precision@1? (Should be equal or very close)
- Is nDCG@5 > nDCG@10? (No, should be lower or equal)
  - If violated, check DCG normalization

---

## 7.12 Summary: Metrics Checklist

**Retrieval (RQ1):**
- [x] Recall@{5, 10, 20}
- [x] Precision@{5, 10}
- [x] nDCG@{5, 10}
- [x] MRR

**Generation (RQ2):**
- [x] Answer Correctness (1-5 scale, human-rated)
- [x] Citation Accuracy (% correct citations)
- [x] Faithfulness (% claims supported)
- [x] Hallucination Rate

**Statistical:**
- [x] Paired t-tests or Wilcoxon tests
- [x] Cohen's d effect sizes
- [x] Bonferroni correction
- [x] 95% confidence intervals

**Agreement:**
- [x] Cohen's κ ≥ 0.6 for relevance judgments
- [x] Pearson r for answer correctness ratings
- [x] κ for faithfulness judgments

**All metrics precisely defined, computable, and defensible.**
