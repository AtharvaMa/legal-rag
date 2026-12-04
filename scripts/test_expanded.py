import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.abspath("scripts"))
from retrieval_pipeline import LegalRetriever

# Query expansion mapping for common Indian legal abbreviations
LEGAL_ABBREVIATIONS = {
    r"\bBNS\b": "BNS Bharatiya Nyaya Sanhita",
    r"\bBNSS\b": "BNSS Bharatiya Nagarik Suraksha Sanhita",
    r"\bIPC\b": "IPC Indian Penal Code",
    r"\bCrPC\b": "CrPC Code of Criminal Procedure",
    r"\bCPC\b": "CPC Code of Civil Procedure",
    r"\bIEA\b": "IEA Indian Evidence Act",
    r"\bBSA\b": "BSA Bharatiya Sakshya Adhiniyam",
}

def expand_query(q: str) -> str:
    expanded = q
    for pattern, replacement in LEGAL_ABBREVIATIONS.items():
        expanded = re.sub(pattern, replacement, expanded, flags=re.IGNORECASE)
    return expanded

r = LegalRetriever()

queries = [
    ("What is the punishment for murder under BNS?", "BNS_2023", "103"),
    ("What does Section 103 BNS say?", "BNS_2023", "103"),
    ("What is the punishment for murder under Section 302 IPC?", "IPC_1860", "302"),
    ("Procedure for arrest without warrant under BNSS", "BNSS_2023", "35"),
    ("Procedure for arrest without warrant under CrPC", "CrPC_1973", "41"),
]

for orig_q, exp_act, exp_sec in queries:
    q = expand_query(orig_q)
    print("\n" + "="*80)
    print(f"QUERY: '{orig_q}' -> Expanded: '{q}'")
    print(f"TARGET: {exp_act} Section {exp_sec}")
    print("="*80)
    
    results = r.retrieve_and_rerank(q, initial_k=50, final_k=10)
    found = False
    for rank, res in enumerate(results, 1):
        p = res["point"]
        doc = p.payload.get("document_id")
        sec = str(p.payload.get("section_number") or p.payload.get("legal_section") or "")
        title = p.payload.get("section_title", "")
        score = res["rerank_score"]
        match = " [MATCH!]" if doc == exp_act and exp_sec in sec else ""
        if match and not found:
            found = True
        if rank <= 5 or match:
            print(f"  {rank:2d}. Score={score:.4f} | {doc} | Sec {sec} | {title[:45]}{match}")
    if found:
        print(f"  >>> SUCCESS: Target {exp_act} Sec {exp_sec} found!")
    else:
        print(f"  >>> FAILED to find in top 10")

r.client.close()
