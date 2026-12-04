# 08: Literature Review (To Be Completed)

**Status:** Template with search strategy  
**Last Updated:** 2026-10-22  
**Action Required:** Systematic literature search before claiming novelty

---

## 8.1 Literature Review Status

**Current State:** ❌ **NOT COMPLETED**

**Required Before:** Paper submission, novelty claims, positioning statements

**Estimated Time:** 1-2 weeks (search, read, synthesize)

---

## 8.2 Search Strategy

### 8.2.1 Databases to Search

1. **ACM Digital Library** (https://dl.acm.org/)
   - Focus: SIGIR, CIKM, RecSys conferences
   - Keywords: Legal IR, hybrid retrieval, RAG

2. **IEEE Xplore** (https://ieeexplore.ieee.org/)
   - Focus: AI, NLP, information systems
   
3. **arXiv** (https://arxiv.org/)
   - Categories: cs.IR, cs.CL, cs.AI
   - Search preprints for recent work

4. **Google Scholar** (https://scholar.google.com/)
   - Broad search, citation tracking

5. **Semantic Scholar** (https://www.semanticscholar.org/)
   - AI-powered search, citation graphs

6. **Legal AI Venues:**
   - ICAIL (International Conference on AI and Law)
   - JURIX (International Conference on Legal Knowledge and Information Systems)
   - COLIEE Workshop (Competition on Legal Information Extraction/Entailment)
   - NLLP Workshop (Natural Legal Language Processing)

7. **Indian IR/NLP:**
   - FIRE (Forum for Information Retrieval Evaluation) - Indian focus

---

### 8.2.2 Search Queries

**Query 1: Hybrid Retrieval**
```
("hybrid retrieval" OR "dense retrieval" OR "sparse retrieval" OR "fusion") 
AND ("BM25" OR "embeddings" OR "neural retrieval")
AND ("reranking" OR "cross-encoder")
```

**Query 2: Legal Information Retrieval**
```
("legal information retrieval" OR "case law retrieval" OR "legal search" OR "legal IR")
AND ("judgments" OR "precedents" OR "statutes")
```

**Query 3: Legal RAG**
```
("retrieval-augmented generation" OR "RAG") 
AND ("legal" OR "law" OR "judicial")
```

**Query 4: Indian Legal NLP**
```
("Indian law" OR "Indian legal" OR "Supreme Court of India")
AND ("NLP" OR "information retrieval" OR "text mining")
```

**Query 5: Citation and Faithfulness**
```
("citation accuracy" OR "faithfulness" OR "hallucination") 
AND ("generation" OR "LLM" OR "language model")
AND ("legal" OR "retrieval")
```

---

### 8.2.3 Inclusion Criteria

**Include if:**
- Published 2018-2026 (transformer era)
- Relevant to: legal IR, hybrid retrieval, RAG, or citation/faithfulness
- Empirical evaluation (not just system description)
- Peer-reviewed or high-quality preprint

**Exclude if:**
- Before 2018 (pre-transformer, different paradigm)
- Not related to IR, legal domain, or RAG
- Opinion pieces without evaluation
- Non-English (unless significant)

---

### 8.2.4 Snowball Strategy

1. **Forward citation:** Find papers citing key papers
2. **Backward citation:** Check references of key papers
3. **Author tracking:** Follow prolific authors in legal AI
4. **Venue tracking:** Check recent COLIEE, ICAIL, JURIX proceedings

---

## 8.3 Key Topics to Cover

### 8.3.1 Hybrid Retrieval Methods

**Core Questions:**
- What hybrid retrieval methods exist? (ColBERT, SPLADE, RRF, etc.)
- How do they compare empirically?
- Has reranking been evaluated systematically?
- What fusion methods work best?

**Expected Key Papers:**
- ColBERT papers (Khattab et al.)
- SPLADE papers (formal et al.)
- RRF (Cormack et al.)
- Cross-encoder reranking papers (Nogueira et al.)

**Findings to Document:**
- [To be filled after literature search]

---

### 8.3.2 Legal Information Retrieval

**Core Questions:**
- What are the challenges of legal IR vs. general IR?
- What datasets/benchmarks exist for legal IR?
- What methods work well for case law retrieval?
- Has hybrid retrieval been evaluated on legal text?

**Expected Key Papers:**
- COLIEE shared task papers
- Legal IR surveys
- Precedent retrieval papers
- Statute retrieval papers

**Findings to Document:**
- [To be filled]

---

### 8.3.3 Retrieval-Augmented Generation

**Core Questions:**
- What RAG architectures exist?
- How is RAG evaluated? (faithfulness metrics)
- What are failure modes of RAG?
- Has RAG been applied to legal domain?

**Expected Key Papers:**
- RAG paper (Lewis et al., 2020)
- RAG surveys (recent)
- Faithfulness evaluation papers (FactScore, etc.)
- Legal RAG systems (if any)

**Findings to Document:**
- [To be filled]

---

### 8.3.4 Indian Legal NLP

**Core Questions:**
- What prior work exists on Indian legal text processing?
- Are there Indian legal IR benchmarks?
- What are unique challenges of Indian legal text?
- Has anyone built similar systems?

**Expected Key Papers:**
- FIRE shared tasks (if legal track exists)
- Indian legal NLP papers
- Indian case law datasets

**Findings to Document:**
- [To be filled]

---

### 8.3.5 Citation Accuracy and Faithfulness

**Core Questions:**
- How is citation accuracy measured in NLP?
- What faithfulness metrics exist?
- How do you detect hallucinations?
- Has anyone evaluated citation accuracy in legal generation?

**Expected Key Papers:**
- FactScore (Min et al.)
- Hallucination detection surveys
- Citation generation papers
- Legal text generation papers

**Findings to Document:**
- [To be filled]

---

## 8.4 Literature Organization

### 8.4.1 Citation Management

**Tool:** Zotero, Mendeley, or BibTeX

**Organization:**
- Folder: Hybrid Retrieval
- Folder: Legal IR
- Folder: RAG and Faithfulness
- Folder: Indian Legal NLP
- Folder: Evaluation Methodology

**Export:** BibTeX for LaTeX paper

---

### 8.4.2 Note-Taking Template

**For Each Paper:**
```markdown
## [Paper Title]

**Authors:** [Names]  
**Venue:** [Conference/Journal, Year]  
**DOI/URL:** [Link]

**Summary:** [1-2 sentences]

**Key Contributions:**
- 

**Methods:**
- Dataset:
- Approach:
- Baselines:
- Metrics:

**Results:**
- Main findings:

**Relevance to Our Work:**
- How does this relate?
- What do we cite it for?
- Does it support or contradict our approach?

**Limitations:**
- What are the paper's weaknesses?

**Follow-up:**
- Papers to read from references
```

---

## 8.5 Gap Analysis Template

**After Literature Review, Fill This:**

### What Has Been Done

1. **Hybrid Retrieval:**
   - [Summary of existing work]
   - [Key findings]

2. **Legal IR:**
   - [Summary]
   - [Gaps]

3. **RAG for Legal:**
   - [Summary]
   - [Gaps]

4. **Indian Legal NLP:**
   - [Summary]
   - [Gaps]

---

### What Has NOT Been Done (Potential Gaps)

1. **Gap 1:** [If found, describe]
   - Why gap exists
   - Why it matters

2. **Gap 2:** [If found, describe]

---

### How Our Work Fits

**Contribution Type:**
- [ ] Novel algorithm/method
- [ ] Novel application (method to new domain)
- [x] Empirical evaluation (likely)
- [ ] New dataset/benchmark
- [ ] Reproduction/validation study
- [ ] Survey/systematic review

**Positioning Statement:** [To be written after literature review]

---

## 8.6 Related Work Section (Draft Template)

**For Paper - To be filled after literature review:**

### 8.6.1 Hybrid Retrieval Methods

[Paragraph summarizing dense, sparse, hybrid approaches]

[Paragraph on reranking methods]

[Paragraph on fusion strategies]

**Relevance to our work:** We evaluate dense (BGE-M3), sparse (BM25), hybrid (RRF), and reranked retrieval on legal text.

---

### 8.6.2 Legal Information Retrieval

[Paragraph on challenges of legal IR]

[Paragraph on prior legal IR systems and benchmarks]

[Paragraph on case law retrieval specifically]

**Relevance to our work:** We focus on Indian Supreme Court judgments, an underexplored corpus compared to US/EU legal IR.

---

### 8.6.3 Retrieval-Augmented Generation

[Paragraph on RAG architecture]

[Paragraph on faithfulness and hallucination challenges]

[Paragraph on RAG in specialized domains]

**Relevance to our work:** We evaluate citation accuracy and faithfulness specifically for legal RAG, where grounding is critical.

---

### 8.6.4 Legal NLP and Indian Law

[Paragraph on legal NLP challenges]

[Paragraph on Indian legal text processing if prior work exists]

**Relevance to our work:** First (or among first) systematic evaluation of retrieval methods for Indian legal judgments.

---

## 8.7 Citation Tracking

### Key Papers to Cite (Candidates - verify during search)

**Retrieval:**
- Khattab et al., ColBERT (if relevant)
- Formal et al., SPLADE (if relevant)
- Cormack et al., RRF fusion
- Nogueira et al., Cross-encoder reranking

**Legal IR:**
- COLIEE proceedings
- Legal IR survey papers
- Precedent retrieval papers

**RAG:**
- Lewis et al., 2020 - RAG paper
- Recent RAG surveys
- Faithfulness evaluation papers

**Embeddings:**
- BGE-M3 paper (cite the model)
- Sentence-transformers (cite the library)

**Indian Legal:**
- Any prior work on Indian legal NLP
- FIRE proceedings if relevant

---

## 8.8 Novelty Assessment After Literature Review

**Questions to Answer:**

1. **Has hybrid retrieval been evaluated on Indian legal text before?**
   - [ ] Yes → Cite and compare
   - [ ] No → This is a contribution

2. **Do Indian legal IR benchmarks exist?**
   - [ ] Yes → Compare to existing benchmark
   - [ ] No → Our evaluation dataset is a contribution

3. **Has citation accuracy been measured for legal RAG?**
   - [ ] Yes → Cite methodology, compare results
   - [ ] No → Novel evaluation approach

4. **Has anyone compared dense/sparse/hybrid on legal documents?**
   - [ ] Yes → Position as validation/extension
   - [ ] No → Novel empirical contribution

---

## 8.9 Action Items

**Week 1:**
- [ ] Run all search queries
- [ ] Screen titles/abstracts for relevance
- [ ] Download ~50-100 relevant papers
- [ ] Organize in citation manager

**Week 2:**
- [ ] Read and summarize key papers (20-30 most relevant)
- [ ] Fill in literature review notes
- [ ] Identify gaps
- [ ] Draft related work section

**Week 3:**
- [ ] Verify novelty claims
- [ ] Revise research questions if needed
- [ ] Update positioning statement
- [ ] Finalize citation list

---

## 8.10 Red Flags to Watch For

**During Literature Review:**

⚠️ **Red Flag 1:** Identical system already published
- **Action:** Reframe as validation study, cite extensively, emphasize differences

⚠️ **Red Flag 2:** Benchmark dataset already exists for this task
- **Action:** Use existing benchmark instead of creating new one

⚠️ **Red Flag 3:** Novel claim already made by prior work
- **Action:** Remove novelty claim, position as extension or different corpus

⚠️ **Red Flag 4:** Method found to be suboptimal in prior work
- **Action:** Justify why we still evaluate it (completeness, different domain)

---

## 8.11 Summary

**Status:** Literature review is **critical prerequisite** for:
- Claiming novelty
- Positioning contributions
- Writing related work section
- Selecting appropriate baselines
- Interpreting results in context

**Timeline:** Complete before drafting paper (estimated 2 weeks)

**Deliverable:** Filled literature review notes, related work section draft, gap analysis, revised positioning statement

**DO NOT SKIP THIS STEP.**
