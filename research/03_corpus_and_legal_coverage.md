# 03: Corpus and Legal Coverage

**Status:** Verified implementation fact  
**Last Updated:** 2026-10-21  
**Evidence:** File system inspection, data sampling

---

## 3.1 Corpus Inventory

### Raw Corpus Files

**Location:** `data/raw/`

**Supreme Court Judgments (English):**
```
english_2020.tar    242 MB    (Jan 15, 2026)
english_2021.tar    356 MB    (Jan 15, 2026)
english_2022.tar    431 MB    (Jan 15, 2026)
english_2023.tar    383 MB    (Jan 15, 2026)
english_2024.tar    194 MB    (Jan 15, 2026)
english_2025.tar    169 MB    (Apr 11, 2026)
─────────────────────────────────────────────
Total:             1775 MB    ~1.8 GB
```

**Metadata Archives:**
```
metadata_2020.tar   3.4 MB
metadata_2021.tar   4.2 MB
metadata_2022.tar   6.0 MB
metadata_2023.tar   5.5 MB
```

**Evidence:** `ls -lh data/raw/` output

**Document Count:** 4,833 cleaned text files found in `data/cleaned/`  
**Chunk Count:** 95,185 chunks in `data/processed/chunks.jsonl`

**Evidence:** `ls data/cleaned/ | wc -l` → 4,833, `wc -l data/processed/chunks.jsonl` → 95,185

---

## 3.2 Corpus Characteristics

### 3.2.1 Temporal Coverage

**Years Represented:** 2020-2025 (6 years)

**Distribution (Based on 1,000-chunk sample):**
- All 1,000 sampled chunks have `"year": 2023`
- **WARNING:** This is a fallback value from `create_metadata.py` (line 57)
- Actual year distribution **unknown** without metadata index

**Evidence:** Metadata analysis script output, `scripts/create_metadata.py:57`

**Limitation:** Cannot verify temporal distribution without parsing judgment headers or accessing metadata index that was supposedly extracted.

---

### 3.2.2 Court Coverage

**Courts Represented (Based on 1,000-chunk sample):**
- Supreme Court of India: 1,000 (100%)

**Evidence:** Metadata analysis script output

**Missing:**
- High Courts (Bombay, Delhi, Madras, Calcutta, etc.)
- District Courts
- Tribunals (NCLT, NCLAT, CAT, etc.)
- Quasi-judicial bodies

**Implication:** System can **only** answer questions about Supreme Court precedents. High Court precedents (which are binding in their jurisdictions) are **not available**.

---

### 3.2.3 Document Type Coverage

**Document Types (Based on 1,000-chunk sample):**
- Judgment: 1,000 (100%)

**Evidence:** Metadata analysis script output

**Missing Document Types:**
- Statutes (Acts of Parliament) - No systematic indexing found
  - Note: `data/statutes.jsonl` exists but is **empty** (0 bytes)
  - Scripts exist: `fetch_statutes.py`, `ingest_statutes.py` (not executed)
- Regulations and Rules
- Legal commentary
- Law commission reports
- Constitutional provisions (beyond what's cited in judgments)

**Evidence:** `ls -lh data/statutes.jsonl` → 0 bytes, `scripts/fetch_statutes.py` and `scripts/ingest_statutes.py` present but unused

---

### 3.2.4 Legal Section Distribution

**Section Types (Based on 1,000-chunk sample):**
```
INTRODUCTION:  832 chunks (83.2%)
ANALYSIS:       91 chunks (9.1%)
JUDGMENT:       72 chunks (7.2%)
ORDER:           5 chunks (0.5%)
```

**Evidence:** Metadata analysis script output

**Observations:**
- Most chunks are from introductory sections (facts, issues, arguments)
- Relatively few chunks from actual legal analysis and judgment reasoning
- This may **bias retrieval** toward case summaries rather than legal principles

**Legal Section Headers Detected:**
```python
LEGAL_HEADERS = [
    r"FACTS", r"ISSUES?", r"ARGUMENTS?", r"SUBMISSIONS?",
    r"LAW", r"ANALYSIS", r"JUDGMENT", r"ORDER", r"CONCLUSION"
]
```
**Evidence:** `scripts/chunk_documents.py:20-23`

---

### 3.2.5 Language Coverage

**Languages:** English only

**Evidence:** File naming pattern `*_EN.pdf`, corpus described as "English judgments"

**Missing:**
- Hindi judgments
- Regional language judgments (Tamil, Bengali, etc.)
- Bilingual judgments (English + Hindi)

**Implication:** Cannot answer queries about non-English judgments, even if legally significant.

---

## 3.3 Metadata Quality

### 3.3.1 Metadata Schema

**Observed Schema (from chunk sample):**
```json
{
    "document_id": "2020_10_1043_1074_EN",
    "court": "Supreme Court of India",
    "year": 2023,
    "case_name": "Unknown Case",
    "judgment_date": "Unknown Date",
    "citation": "Unknown Citation",
    "source": "Indian Supreme Court Judgments Dataset",
    "document_type": "judgment",
    "legal_section": "INTRODUCTION",
    "chunk_id": "2020_10_1043_1074_EN_chunk_1"
}
```

**Evidence:** First chunk from `data/processed/chunks.jsonl`

---

### 3.3.2 Metadata Completeness

**Fallback Values (Hardcoded in `create_metadata.py`):**
- `court`: "Supreme Court of India" (default, line 57)
- `year`: 2023 (default, line 57)
- `case_name`: "Unknown Case" (default, line 57)
- `judgment_date`: "Unknown Date" (default, line 58)
- `citation`: "Unknown Citation" (default, line 59)

**Evidence:** `scripts/create_metadata.py:54-62`

**Metadata Source:**
- **Intended:** Master metadata index at `data/raw/metadata.index.json`
- **Actual:** Fallback values used (metadata index either missing or not parsed)

**Prevalence of Fallback Values:**
- In 1,000-chunk sample: 100% have `year: 2023` and `case_name: "Unknown Case"`
- **Conclusion:** Metadata index was **not successfully loaded**

**Implications:**
1. Cannot filter by year (all have year=2023)
2. Cannot identify cases by name (all say "Unknown Case")
3. Cannot verify citation accuracy (all say "Unknown Citation")
4. Cannot track judgment date (all say "Unknown Date")

**Critical for Research:** This means **citation accuracy cannot be evaluated** without manual verification of each retrieved chunk against its source PDF.

---

### 3.3.3 Citation Format

**Expected Format (based on document_id):**
- `2020_10_1043_1074_EN` likely means:
  - `2020`: Year
  - `10`: Volume number
  - `1043`: Starting page
  - `1074`: Ending page
  - `EN`: English

**Observed Citation in Metadata:** "Unknown Citation"

**Standard Indian Citation Format:** `[Year] Volume Court_Abbreviation Page`
- Example: `2020 10 SCC 1043` (2020, Volume 10, Supreme Court Cases, page 1043)

**Problem:** Without parsed citations, cannot verify:
- Whether retrieved case actually supports the legal proposition
- Whether citation format follows legal standards
- Whether page numbers in metadata match actual page numbers

---

## 3.4 Legal Domain Coverage

### 3.4.1 Substantive Law Areas

**Unknown:** Cannot determine substantive law distribution without:
- Parsing case names
- Extracting keywords from judgments
- Analyzing cited statutes

**Likely Represented (Indian Supreme Court typical areas):**
- Constitutional law
- Criminal law
- Civil procedure
- Contract law
- Property law
- Family law
- Tax law
- Service law
- Writ jurisdiction

**Cannot Verify:** No domain classification, keyword extraction, or topic modeling has been performed.

---

### 3.4.2 Statutory Coverage

**Statutes Potentially Cited in Judgments:**
- Indian Penal Code (IPC) / Bharatiya Nyaya Sanhita (BNS)
- Code of Criminal Procedure (CrPC) / Bharatiya Nagarik Suraksha Sanhita (BNSS)
- Indian Evidence Act / Bharatiya Sakshya Adhiniyam (BSA)
- Constitution of India
- Contract Act
- Motor Vehicles Act
- IT Act
- Companies Act
- Consumer Protection Act
- Others (hundreds of acts)

**Problem:** Statutes are cited **within judgments** but are **not indexed separately**.

**Empty Statutes File:**
- `data/statutes.jsonl`: 0 bytes (empty)
- Scripts exist to fetch statutes (`fetch_statutes.py`, `ingest_statutes.py`) but were **not executed**

**Evidence:** `ls -lh data/statutes.jsonl` → 0 bytes, script files present in `scripts/`

**Implication:** Queries like "What is Section 304A IPC?" will retrieve **judgments citing that section**, not the **statute itself**. This is a major gap.

---

### 3.4.3 Temporal Validity of Law

**Critical Issue:** Indian law underwent major changes in 2023-2024:
- **IPC → BNS** (Bharatiya Nyaya Sanhita) - New criminal code
- **CrPC → BNSS** (Bharatiya Nagarik Suraksha Sanhita) - New criminal procedure code
- **Evidence Act → BSA** (Bharatiya Sakshya Adhiniyam) - New evidence law

**Corpus Dates:** 2020-2025 (spans the transition period)

**Problems:**
1. **No temporal tagging:** System doesn't distinguish old law (IPC) from new law (BNS)
2. **No transition handling:** Judgments from 2020-2023 cite IPC; judgments from 2024+ cite BNS
3. **No user disambiguation:** If user asks "Section 304A", do they mean IPC (old) or BNS (new)?

**Evidence:** Corpus includes 2020-2025, BNS came into force in 2024

**Research Implication:** Cannot study "How did legal interpretation change from IPC to BNS?" without:
- Temporal tagging of judgments
- Mapping IPC sections to BNS sections
- Filtering by pre/post-transition date

---

## 3.5 Corpus Provenance

### 3.5.1 Source

**Declared Source (in metadata):** "Indian Supreme Court Judgments Dataset"

**Actual Source (inferred):**
- TAR archives suggest bulk download
- File naming convention: `YYYY_V_START_END_EN.pdf`
- Metadata TAR archives suggest structured dataset

**Likely Source:**
- Indian Kanoon (indiankanoon.org) - Open legal database
- Supreme Court of India official website
- Other open legal data repository

**Licensing:** **Unknown** (no LICENSE file in repo)

**Research Implication:** Cannot redistribute corpus or publish dataset without verifying license.

---

### 3.5.2 Completeness

**Question:** Does this corpus contain **all** Supreme Court judgments from 2020-2025?

**Cannot Verify Without:**
- Official Supreme Court judgment count for 2020-2025
- Manifest file listing expected judgments
- Comparison with commercial databases (SCC, Manupatra)

**Document Count:** 4,833 documents over 6 years = ~805 documents/year

**Supreme Court Annual Output:** Typically **several thousand** judgments/orders per year

**Probable Completeness:** **Partial subset** (likely only reported judgments, not all orders)

**Evidence:** File count (4,833) seems low for 6 years of Supreme Court output

---

### 3.5.3 Data Quality Issues

**Issues Found:**
1. **Metadata missing:** Fallback values used extensively
2. **No deduplication:** No evidence of duplicate detection
3. **No quality filtering:** No evidence of filtering for:
   - OCR errors
   - Truncated documents
   - Formatting issues
4. **No validation:** No checks for:
   - Minimum document length
   - Presence of judgment text (vs. just orders)
   - Structural completeness (all expected sections present)

**Evidence:** No deduplication or validation scripts found in `scripts/`

---

## 3.6 Retrieval Corpus Representation

### 3.6.1 Qdrant Database Statistics

**Collection:** `legal_documents`
**Total Chunks Indexed:** 95,185 (inferred from `chunks.jsonl` line count)

**Vector Dimensions:**
- Dense: 1024 (BGE-M3)
- Sparse: Dynamic (BM25, varies per document)

**Database Size:** ~2 GB (estimated from `data/qdrant_db/` directory)

**Evidence:** `wc -l data/processed/chunks.jsonl`, Qdrant collection setup in `setup_qdrant.py`

---

### 3.6.2 Chunk Size Distribution

**Configured Chunk Size:** 800 tokens (max)  
**Configured Overlap:** 100 tokens

**Actual Distribution:** **Unknown** (no analysis script run)

**Questions:**
- What is the mean/median chunk size?
- How many chunks hit the 800 token limit?
- Do legal sections split mid-sentence?

**Evidence:** Chunking parameters in `chunk_documents.py:133-134`, no distribution analysis performed

---

### 3.6.3 Text Extraction Quality

**Extraction Method:** PyMuPDF page-by-page text extraction

**Known Issues with PDF Extraction:**
- Multi-column layouts may scramble text
- Headers/footers may be interspersed
- Page numbers may break sentences
- Tables may lose structure
- Footnotes may be out of order

**Mitigation in Code:**
- Cleaning script removes page numbers (`PAGE_NUM_PATTERN`)
- Cleaning script fixes broken words (`BROKEN_WORD_PATTERN`)

**Not Mitigated:**
- Column order issues
- Table structure loss
- Footnote placement

**Evidence:** `scripts/clean_text.py:12-16`, no further quality checks

**Implication:** Retrieval may surface **garbled text** in some chunks, reducing answer quality.

---

## 3.7 Coverage Gaps Summary

### Critical Gaps

1. **No Statutory Law Indexing**
   - Statutes file empty (`statutes.jsonl`: 0 bytes)
   - Cannot answer "What does Section X say?" (only what judgments say about it)

2. **No High Court Judgments**
   - Only Supreme Court (apex court)
   - Missing precedents binding in specific states

3. **No Metadata Extraction**
   - 100% of chunks have fallback metadata values
   - Cannot verify citations, filter by year, or identify cases by name

4. **No Temporal Distinction**
   - IPC vs. BNS transition not handled
   - Cannot distinguish old law from new law

5. **Unknown Completeness**
   - 4,833 documents over 6 years (seems low)
   - No manifest of expected judgments

### Minor Gaps

6. **No Legal Domain Classification**
   - Cannot filter by area of law (criminal, civil, tax, etc.)

7. **No Quality Validation**
   - No checks for OCR errors, truncated docs, or formatting issues

8. **No Deduplication**
   - Possible duplicate judgments (revised/corrected versions)

9. **English Only**
   - Non-English judgments excluded

10. **No Related Documents**
    - No linking of related cases, overruled cases, or statutory amendments

---

## 3.8 Implications for Research

### What Can Be Studied

✅ **Retrieval method comparison** (dense vs. sparse vs. hybrid) on this specific corpus
✅ **Answer generation faithfulness** (does answer match retrieved chunks?)
✅ **Citation format extraction** (can system format citations correctly from chunk metadata?)

### What Cannot Be Studied Without Additional Work

❌ **Complete legal coverage** (corpus is subset of unknown size)
❌ **Citation accuracy** (metadata missing case names and citations)
❌ **Temporal legal analysis** (no temporal tagging of judgments or law versions)
❌ **Cross-court reasoning** (no High Court data)
❌ **Statutory interpretation** (statutes not indexed separately)

### What Requires Disclaimer

⚠️ **Real-world legal research** - System cannot replace professional legal research tools due to:
- Incomplete corpus
- Missing metadata
- No currency guarantees (corpus frozen at ingestion time)
- No citator (overruled cases not marked)

---

## 3.9 Recommendations for Corpus Enhancement

### High Priority

1. **Fix Metadata Extraction**
   - Parse judgment headers to extract: case name, citation, court, date, judges, parties
   - Script exists (`create_metadata.py`) but metadata index not loaded
   - **Action:** Debug why metadata index wasn't loaded, or parse PDF headers directly

2. **Add Statute Indexing**
   - Execute `fetch_statutes.py` and `ingest_statutes.py`
   - Index IPC, CrPC, Constitution, major acts
   - **Action:** Complete the statute ingestion pipeline

3. **Verify Corpus Completeness**
   - Compare against Supreme Court official count
   - Document known gaps
   - **Action:** Create corpus manifest with known coverage

### Medium Priority

4. **Add Temporal Tagging**
   - Extract judgment dates from headers
   - Tag judgments as pre/post-BNS transition
   - **Action:** Parse judgment dates, add temporal filters

5. **Classify by Legal Domain**
   - Use keyword extraction or topic modeling
   - Tag judgments by area of law
   - **Action:** Add domain classification to metadata

6. **Validate Extraction Quality**
   - Sample chunks for OCR errors, formatting issues
   - Create quality score per document
   - **Action:** Build validation script, create quality report

### Low Priority

7. **Add High Court Judgments**
   - Expand corpus beyond Supreme Court
   - **Action:** Obtain and ingest High Court datasets

8. **Link Related Cases**
   - Extract case citations from judgments
   - Build citation graph
   - **Action:** Parse citations, create graph structure

---

## 3.10 Corpus Evidence Index

| Claim | Evidence | Status |
|-------|----------|--------|
| 4,833 documents | `ls data/cleaned/ \| wc -l` → 4,833 | ✅ Verified |
| 95,185 chunks | `wc -l data/processed/chunks.jsonl` | ✅ Verified |
| Years 2020-2025 | TAR file names, dates | ✅ Verified |
| Supreme Court only | Metadata sample (1,000 chunks) | ✅ Verified |
| Metadata missing | 100% have fallback values in sample | ✅ Verified |
| Statutes empty | `data/statutes.jsonl` 0 bytes | ✅ Verified |
| English only | `*_EN.pdf` naming pattern | ✅ Verified |
| Chunk size 800 tokens | `chunk_documents.py:133` | ✅ Verified |
| Overlap 100 tokens | `chunk_documents.py:134` | ✅ Verified |
| Complete coverage | No evidence | ❌ Unknown |
| Domain distribution | No analysis performed | ❌ Unknown |
| Actual year distribution | Metadata has fallback year=2023 | ❌ Unknown |
| Chunk size distribution | No analysis performed | ❌ Unknown |

---

## 3.11 Next Steps for Corpus Analysis

1. **Extract judgment dates** from PDF headers or filenames
2. **Parse case names and citations** from judgment text
3. **Create corpus manifest** with: document ID, actual case name, actual citation, actual date, word count, chunk count
4. **Validate extraction quality** on random sample (n=100)
5. **Compare against official Supreme Court records** for completeness
6. **Document licensing and redistribution terms**
7. **Execute statute ingestion scripts** to populate `statutes.jsonl`
8. **Add temporal filters** to distinguish IPC vs. BNS era judgments
