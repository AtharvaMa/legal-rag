# 09: Limitations and Validity Threats

**Status:** Verified from system audit  
**Last Updated:** 2026-10-22  
**Purpose:** Document all limitations transparently for research integrity

---

## 9.1 Corpus Limitations

### 9.1.1 Temporal Coverage

**Limitation:** Corpus contains only 2020-2025 judgments (6 years)

**Impact:**
- Cannot answer queries about pre-2020 cases
- Historical precedents missing
- Cannot study long-term legal evolution

**Validity Threat:** Results may not generalize to broader temporal range

**Mitigation:** Clearly state temporal scope in paper, acknowledge as limitation

**Evidence:** TAR file dates, corpus inspection (`03_corpus_and_legal_coverage.md`)

---

### 9.1.2 Jurisdictional Coverage

**Limitation:** Only Supreme Court of India, no High Courts, no lower courts

**Impact:**
- Cannot answer queries about High Court precedents
- High Court precedents are binding in their jurisdictions but not indexed
- Missing tribunal decisions (NCLT, CAT, etc.)

**Validity Threat:** System cannot serve as complete legal research tool

**Mitigation:** Explicitly state "Supreme Court only" in scope, recommend expansion

**Evidence:** Metadata analysis (100% Supreme Court), `03_corpus_and_legal_coverage.md:52-74`

---

### 9.1.3 Completeness Unknown

**Limitation:** 4,833 documents over 6 years (~805/year) seems low for SC output

**Impact:**
- May be missing significant cases
- Cannot claim "complete coverage" of 2020-2025 SC judgments
- Unknown selection bias (if subset, what criteria?)

**Validity Threat:** Evaluation results may not reflect performance on complete corpus

**Mitigation:** 
- Label corpus as "subset of SC judgments 2020-2025"
- Investigate actual SC output numbers (verify if data is complete or sampled)
- Document provenance

**Evidence:** Document count (4,833), `03_corpus_and_legal_coverage.md:192-205`

---

### 9.1.4 Metadata Quality

**Limitation:** 100% of sampled chunks have fallback metadata (year=2023, case_name="Unknown Case")

**Impact:**
- Cannot verify citation accuracy automatically
- Cannot filter by year or case name
- Cannot evaluate citation format correctness
- Manual verification required for every citation

**Validity Threat:** Citation accuracy evaluation will be labor-intensive and subjective

**Mitigation:**
- Manual verification of citations against source PDFs
- Parse metadata from PDF headers (future work)
- Document metadata limitations in paper

**Evidence:** Metadata sample analysis, `03_corpus_and_legal_coverage.md:108-139`

---

### 9.1.5 Statutory Coverage

**Limitation:** Statutes not indexed separately (`statutes.jsonl` is empty, 0 bytes)

**Impact:**
- Cannot answer "What does Section X say?" directly
- Only retrieves judgments that cite statutes
- Missing primary legal sources

**Validity Threat:** System cannot distinguish statute text from judicial interpretation

**Mitigation:**
- State clearly that system indexes judgments, not statutes
- Future work: Index IPC, BNS, CrPC, Constitution, major acts

**Evidence:** `ls -lh data/statutes.jsonl` → 0 bytes, `03_corpus_and_legal_coverage.md:149-162`

---

### 9.1.6 Language Coverage

**Limitation:** English only, no Hindi or regional languages

**Impact:**
- Cannot process queries or judgments in other languages
- May miss legally significant non-English judgments

**Validity Threat:** Limited applicability in multilingual legal context

**Mitigation:** State "English judgments only" in scope

**Evidence:** File naming `*_EN.pdf`, `03_corpus_and_legal_coverage.md:164-175`

---

### 9.1.7 Temporal Legal Validity

**Limitation:** IPC→BNS transition (2023-2024) not handled

**Impact:**
- System doesn't distinguish old law (IPC) from new law (BNS)
- User asking "Section 304A" could mean IPC or BNS
- No temporal tagging of which law applies when

**Validity Threat:** Answers may cite superseded law without warning

**Mitigation:**
- Disclaimer about temporal validity
- Future work: Parse judgment dates, add temporal filters
- Warn users to verify current applicability

**Evidence:** Corpus spans IPC-BNS transition, `03_corpus_and_legal_coverage.md:177-196`

---

## 9.2 System Limitations

### 9.2.1 No Evaluation Dataset

**Limitation:** No held-out test queries with gold answers

**Impact:**
- Cannot report retrieval quality metrics
- Cannot report answer correctness
- Cannot validate design choices empirically

**Validity Threat:** **Critical** - All quality claims are unsubstantiated

**Mitigation:** 
- Create evaluation dataset before publication (see `06_experimental_protocol.md`)
- Do NOT publish without evaluation

**Evidence:** Empty `evaluation/` directory, `05_existing_experiments_and_evidence.md`

---

### 9.2.2 No Baseline Comparisons

**Limitation:** Dense-only, sparse-only, and RRF variants not evaluated

**Impact:**
- Cannot claim hybrid is better than alternatives
- Cannot isolate effect of reranking
- Cannot justify design choices

**Validity Threat:** **Critical** - Cannot claim superiority without comparison

**Mitigation:** Implement baselines in evaluation protocol (see `06_experimental_protocol.md:6.4.1`)

**Evidence:** No baseline evaluation scripts, `05_existing_experiments_and_evidence.md:107-116`

---

### 9.2.3 Optimization Quality Impact Unknown

**Limitation:** initial_k reduced from 30→20, text truncated to 512 chars, no quality measurement

**Impact:**
- Unknown if optimizations hurt retrieval quality
- Speed-accuracy tradeoff not characterized

**Validity Threat:** Optimizations may have degraded results unknowingly

**Mitigation:**
- Evaluate multiple configurations (initial_k ∈ {10,20,30,50})
- Test text truncation effect on reranking accuracy

**Evidence:** `PERFORMANCE_OPTIMIZATION.md` shows latency improvement but no quality measurement, `05_existing_experiments_and_evidence.md:32-57`

---

### 9.2.4 CPU-Only Inference

**Limitation:** No GPU acceleration, 16-20s per query

**Impact:**
- Slow for interactive use
- Cannot scale to high query volume
- User experience limited

**Validity Threat:** Latency may limit practical deployment

**Mitigation:**
- Report latency in paper
- Discuss GPU speedup potential (5-10x expected)
- Label as research prototype

**Evidence:** `PERFORMANCE_OPTIMIZATION.md`, `CLAUDE.md:112-124`

---

### 9.2.5 Local LLM (Qwen3:4b)

**Limitation:** 4B parameter model, CPU-only, quality not compared to larger models

**Impact:**
- Answer quality may be lower than Gemini, GPT-4, Claude
- No quality comparison performed

**Validity Threat:** Results may not reflect state-of-art LLM capabilities

**Mitigation:**
- State model size and generation config in paper
- Acknowledge larger models may perform better
- Focus on retrieval evaluation (generation is secondary)

**Evidence:** `LLM_MIGRATION.md`, `scripts/llm_generator.py:49-50`

---

## 9.3 Evaluation Limitations (Anticipated)

### 9.3.1 Sample Size

**Limitation:** Planned n=60 queries (50 standard + 10 adversarial)

**Impact:**
- Small sample for some subgroup analyses
- Confidence intervals may be wide
- Some queries may not have representatives of all legal domains

**Validity Threat:** Results may not generalize

**Mitigation:**
- Report confidence intervals
- Stratify queries by domain and difficulty
- Acknowledge sample size limitation

**Evidence:** Proposed protocol, `06_experimental_protocol.md:6.3.1`

---

### 9.3.2 Single Annotator for Most Judgments

**Limitation:** Only 20% dual-annotated (inter-annotator agreement check)

**Impact:**
- 80% of judgments have no second opinion
- Annotation errors possible
- Subjectivity not fully controlled

**Validity Threat:** Gold standard may contain errors

**Mitigation:**
- High inter-annotator agreement requirement (κ ≥ 0.6)
- Spot-check 10% of single-annotated judgments
- Clear annotation guidelines

**Evidence:** Proposed protocol, `06_experimental_protocol.md:6.3.3`

---

### 9.3.3 Manual Evaluation Labor-Intensive

**Limitation:** Answer correctness, citation accuracy, faithfulness require manual verification

**Impact:**
- Cannot scale to thousands of queries
- Time-consuming (estimated 4-6 weeks)
- Costly if annotators are paid

**Validity Threat:** May limit evaluation scope

**Mitigation:**
- Focus on quality over quantity (50 queries, deep analysis)
- Prioritize retrieval metrics (can be automated)
- Use generation evaluation as secondary analysis

**Evidence:** Proposed protocol timeline, `06_experimental_protocol.md:6.10`

---

### 9.3.4 No User Study

**Limitation:** No real legal researchers tested the system

**Impact:**
- Unknown if system addresses actual user needs
- Unknown if UI is usable
- Unknown if answers are practically useful

**Validity Threat:** System may not be useful in practice despite good metrics

**Mitigation:**
- Acknowledge as limitation
- Recommend user study as future work
- Focus on intrinsic evaluation (retrieval quality, faithfulness)

**Evidence:** No user study planned, `05_existing_experiments_and_evidence.md:158-160`

---

## 9.4 Methodological Limitations

### 9.4.1 No Reproducibility Guarantees

**Limitation:** No `requirements.txt`, no model version pinning, no random seeds

**Impact:**
- Another researcher may get different results
- Model updates may change behavior
- Reproducibility threatened

**Validity Threat:** Results may not be reproducible

**Mitigation:**
- Create `requirements.txt` with pinned versions
- Set random seeds in evaluation scripts
- Document exact model versions used
- Archive model checkpoints

**Evidence:** No requirements.txt found, `02_system_architecture.md:166-174`

---

### 9.4.2 Text Extraction Quality Unknown

**Limitation:** PyMuPDF extraction may introduce errors (column order, tables, footnotes)

**Impact:**
- Some chunks may contain garbled text
- Retrieval may surface low-quality chunks
- Answer quality may suffer

**Validity Threat:** Poor extraction quality may degrade results artificially

**Mitigation:**
- Validate extraction quality on sample (n=20-50 documents)
- Report extraction issues if found
- Consider alternative extraction methods if quality is poor

**Evidence:** `03_corpus_and_legal_coverage.md:221-246`

---

### 9.4.3 Chunking Strategy Not Validated

**Limitation:** Legal-aware chunking (800 tokens, 100 overlap) not compared to alternatives

**Impact:**
- May not be optimal chunk size
- Unknown if legal sections improve retrieval
- Cannot recommend chunking strategy definitively

**Validity Threat:** Results may be sensitive to chunking choices

**Mitigation:**
- Acknowledge chunking as a design choice (not optimized)
- Future work: Evaluate multiple chunking strategies
- Report chunking parameters clearly

**Evidence:** `04_research_questions_and_novelty.md:37-46` (Candidate B not selected as primary RQ)

---

## 9.5 Generalization Limitations

### 9.5.1 Domain Specificity

**Limitation:** Evaluated on Indian Supreme Court judgments only

**Impact:**
- Results may not generalize to:
  - Other legal systems (US, UK, EU)
  - Other document types (contracts, briefs, pleadings)
  - Other languages
  - Other specialized domains (medical, scientific)

**Validity Threat:** Findings may be corpus-specific

**Mitigation:**
- State clearly: "Results apply to Indian SC judgments"
- Avoid overgeneralizing to "legal IR" broadly
- Recommend evaluation on other corpora

---

### 9.5.2 Query Distribution

**Limitation:** Queries created by researchers, not real users

**Impact:**
- May not reflect actual user information needs
- May be easier or harder than real queries
- Query difficulty distribution may be artificial

**Validity Threat:** Results may not reflect real-world performance

**Mitigation:**
- Create diverse queries (semantic, keyword, mixed)
- Include adversarial queries (corpus coverage test)
- Acknowledge queries are synthetic

**Evidence:** Proposed query creation method, `06_experimental_protocol.md:6.3.2`

---

### 9.5.3 Static Corpus

**Limitation:** Corpus frozen at ingestion time, no updates

**Impact:**
- Cannot answer queries about judgments after 2025
- Legal landscape changes (new laws, overruled cases)
- No tracking of superseded law

**Validity Threat:** System becomes outdated over time

**Mitigation:**
- Timestamp corpus clearly (2020-2025)
- Recommend periodic re-ingestion for production
- Warn users about corpus currency

---

## 9.6 Ethical and Legal Limitations

### 9.6.1 Not Legal Advice

**Limitation:** System is research prototype, not professional legal tool

**Impact:**
- Cannot replace lawyer consultation
- May produce incorrect or incomplete answers
- Users may misinterpret results

**Validity Threat:** Misuse could harm users (wrong legal advice)

**Mitigation:**
- **Prominent disclaimer** in paper and system UI:
  - "This is a research prototype, not legal advice"
  - "Consult a qualified lawyer for legal matters"
  - "Results may be incomplete or incorrect"

---

### 9.6.2 Corpus Licensing Unknown

**Limitation:** No LICENSE file, provenance unclear

**Impact:**
- May not be able to share corpus publicly
- Reproducibility threatened if corpus not shareable
- Legal restrictions may apply to redistribution

**Validity Threat:** Dataset may not be publishable

**Mitigation:**
- Investigate corpus licensing before publication
- If public domain (government judgments), document this clearly
- If restricted, publish evaluation queries and relevance judgments only

**Evidence:** No LICENSE file in repo, `03_corpus_and_legal_coverage.md:206-215`

---

### 9.6.3 Potential for Harm

**Limitation:** System could provide incorrect legal information

**Impact:**
- User relies on wrong answer, faces legal consequences
- Hallucinated citations mislead users
- Outdated law cited without warning

**Validity Threat:** Ethical obligation to prevent harm

**Mitigation:**
- Strong disclaimers
- Evaluation focused on faithfulness and citation accuracy
- Document failure modes transparently
- Recommend professional verification

---

## 9.7 Technical Debt and Implementation Limitations

### 9.7.1 No Error Recovery

**Limitation:** If Ollama crashes, no fallback

**Impact:**
- Query fails without graceful degradation
- User experience poor

**Validity Threat:** System reliability low

**Mitigation:** Label as research prototype, not production system

---

### 9.7.2 No Caching

**Limitation:** Every query re-runs full pipeline

**Impact:**
- Repeated queries still take 16-20s
- Inefficient for common queries

**Validity Threat:** Scalability limited

**Mitigation:** Future work: Implement query/result caching

---

### 9.7.3 No Query Preprocessing

**Limitation:** No spell-check, query expansion, or legal term normalization

**Impact:**
- Misspelled queries may fail
- Synonyms may not be matched

**Validity Threat:** Results may be sensitive to query formulation

**Mitigation:** Document as limitation, future work

---

## 9.8 Validity Threats Summary

### Internal Validity (Causal Inference)

**Threat:** Confounding variables
- **Issue:** If baselines use different corpus, generation model, or parameters
- **Mitigation:** Control all variables except retrieval method

**Threat:** Instrumentation
- **Issue:** Annotation quality drift over time
- **Mitigation:** Inter-annotator agreement checks, periodic re-calibration

**Threat:** Selection bias
- **Issue:** Query selection may favor certain systems
- **Mitigation:** Diverse query set, stratified sampling

---

### External Validity (Generalizability)

**Threat:** Corpus specificity
- **Issue:** Results may only apply to Indian SC judgments 2020-2025
- **Mitigation:** State scope clearly, recommend broader evaluation

**Threat:** Query artificiality
- **Issue:** Researcher-created queries may not reflect real users
- **Mitigation:** Create realistic queries, validate with legal experts if possible

**Threat:** Model specificity
- **Issue:** Results specific to BGE-M3, BM25, Qwen3:4b
- **Mitigation:** Compare to alternative models if feasible

---

### Construct Validity (Measurement)

**Threat:** Metric mismatch
- **Issue:** Metrics may not capture actual system quality
- **Mitigation:** Use multiple metrics (retrieval + generation), human evaluation

**Threat:** Annotation subjectivity
- **Issue:** Relevance judgments may be subjective
- **Mitigation:** Clear guidelines, inter-annotator agreement ≥ 0.6

**Threat:** Gold standard errors
- **Issue:** Gold answers may themselves be wrong
- **Mitigation:** Legal expert validation, multiple annotators

---

### Conclusion Validity (Statistical)

**Threat:** Low statistical power
- **Issue:** Small sample (n=60) may miss real effects
- **Mitigation:** Report confidence intervals, effect sizes, acknowledge limitation

**Threat:** Multiple comparisons
- **Issue:** Testing many hypotheses increases false positive risk
- **Mitigation:** Bonferroni correction, pre-register primary hypothesis

**Threat:** Assumption violations
- **Issue:** T-tests assume normality, may be violated
- **Mitigation:** Use non-parametric tests (Wilcoxon) as backup

---

## 9.9 Mitigation Summary

**For Each Limitation:**
1. **Acknowledge transparently** in paper
2. **Quantify impact** where possible (e.g., "corpus covers only 6 years")
3. **Document in methods** (e.g., "single annotator for 80% of judgments")
4. **Discuss in limitations section** (dedicated section in paper)
5. **Recommend future work** (e.g., "expand to High Courts")

**Do NOT:**
- Hide limitations
- Overstate generalizability
- Ignore validity threats
- Make claims unsupported by evidence

---

## 9.10 Limitations Section Draft (For Paper)

**Template:**

> This study has several limitations. First, the corpus covers only Indian Supreme Court judgments from 2020-2025 (4,833 documents), excluding High Courts and earlier precedents. Second, metadata quality is limited, with case names and citations requiring manual verification. Third, our evaluation dataset is relatively small (n=60 queries) and queries are researcher-created rather than from real users. Fourth, we evaluate only CPU-based inference with a 4B parameter local LLM (Qwen3:4b); larger models may achieve better results. Fifth, we do not compare to commercial legal search systems, limiting our ability to assess real-world competitiveness. Finally, the system is a research prototype, not suitable for actual legal advice, and should not replace professional legal consultation. Future work should expand the corpus, create larger evaluation datasets with real user queries, and deploy with GPU acceleration.

---

## 9.11 Checklist: Limitations Documented

- [x] Corpus limitations (temporal, jurisdictional, completeness)
- [x] Metadata quality issues
- [x] Evaluation dataset limitations
- [x] System performance limitations (CPU, latency)
- [x] Generalization limitations (domain, query distribution)
- [x] Ethical limitations (not legal advice)
- [x] Validity threats (internal, external, construct, conclusion)
- [x] Proposed mitigations for each

**All limitations documented. Ready for transparent reporting in paper.**
