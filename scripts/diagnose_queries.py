import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.abspath("scripts"))
from retrieval_pipeline import LegalRetriever

r = LegalRetriever()

queries = [
    ("What does Section 103 BNS say?", "BNS_2023", "103"),
    ("Procedure for arrest without warrant under BNSS", "BNSS_2023", "35"),
    ("Procedure for arrest without warrant under CrPC", "CrPC_1973", "41"),
]

for q, exp_act, exp_sec in queries:
    print("\n" + "="*80)
    print(f"QUERY: {q}")
    print(f"TARGET: {exp_act} Section {exp_sec}")
    print("="*80)
    
    # Let's get top 30
    results = r.retrieve_and_rerank(q, initial_k=50, final_k=30)
    for rank, res in enumerate(results, 1):
        p = res["point"]
        doc = p.payload.get("document_id")
        sec = p.payload.get("section_number") or p.payload.get("legal_section")
        title = p.payload.get("section_title", "")
        text = p.payload.get("text", "")[:80].replace("\n", " ")
        score = res["rerank_score"]
        match = " <<< TARGET" if doc == exp_act and str(sec) == str(exp_sec) else ""
        if rank <= 10 or match:
            print(f"  {rank:2d}. Score={score:.4f} | {doc} | Sec {sec} | {title[:40]}{match}")

r.client.close()
