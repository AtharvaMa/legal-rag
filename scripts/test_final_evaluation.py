import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from retrieval_pipeline import LegalRetriever

def run_tests():
    print("=" * 80)
    print("TASK 7: COMPREHENSIVE RETRIEVAL & ACCURACY EVALUATION")
    print("=" * 80)
    retriever = LegalRetriever()

    statute_test_queries = [
        {"query": "What is the punishment for murder under BNS?", "expected_act": "BNS_2023", "expected_sec": "103"},
        {"query": "What does Section 103 BNS say?", "expected_act": "BNS_2023", "expected_sec": "103"},
        {"query": "What is the punishment for murder under Section 302 IPC?", "expected_act": "IPC_1860", "expected_sec": "302"},
        {"query": "Procedure for arrest without warrant under BNSS", "expected_act": "BNSS_2023", "expected_sec": "35"},
        {"query": "Procedure for arrest without warrant under CrPC", "expected_act": "CrPC_1973", "expected_sec": "41"},
    ]

    judgment_test_queries = [
        {"query": "Principles for grant of anticipatory bail in economic offences", "expected_type": "judgment"},
        {"query": "Grounds for interference in arbitration award under Section 34", "expected_type": "judgment"},
    ]

    print("\n" + "#" * 80)
    print("PART 1: STATUTORY BENCHMARK QUERIES")
    print("#" * 80)

    all_statute_passed = True
    for item in statute_test_queries:
        q = item["query"]
        exp_act = item["expected_act"]
        exp_sec = item["expected_sec"]

        print(f"\n================================================================================")
        print(f"QUERY: '{q}'")
        print(f"Target Expectation: Act={exp_act}, Section={exp_sec}")
        print("================================================================================")

        results = retriever.retrieve_and_rerank(q, initial_k=30, final_k=5)
        
        found_target = False
        target_rank = None

        print("\nTOP 5 RESULTS:")
        for rank, res in enumerate(results, 1):
            chunk = res["point"]
            score = res["rerank_score"]
            payload = chunk.payload
            
            doc_id = payload.get("document_id", "N/A")
            sec = str(payload.get("section_number", payload.get("legal_section", "N/A")))
            text = payload.get("text", "").replace("\n", " ")
            text_100 = text[:100]
            
            # Check match
            is_match = (doc_id == exp_act and (exp_sec in sec or f"Section {exp_sec}" in sec or f"sec_{exp_sec}" in str(chunk.id)))
            if is_match and not found_target:
                found_target = True
                target_rank = rank
            
            flag = " [MATCH!]" if is_match else ""
            print(f"  {rank}. Score={score:.4f} | Doc: {doc_id} | Section: {sec}{flag}")
            print(f"     Text[:100]: {text_100}...")

        if found_target:
            print(f"\n>>> VERIFICATION SUCCESS: Target provision {exp_act} Sec {exp_sec} found at RANK {target_rank} in top 5!")
        else:
            print(f"\n>>> VERIFICATION FAILURE: Target provision {exp_act} Sec {exp_sec} NOT found in top 5.")
            all_statute_passed = False

    print("\n" + "#" * 80)
    print("PART 2: JUDGMENT RETRIEVAL (REGRESSION TEST)")
    print("#" * 80)

    for item in judgment_test_queries:
        q = item["query"]
        print(f"\n================================================================================")
        print(f"QUERY: '{q}'")
        print("================================================================================")

        results = retriever.retrieve_and_rerank(q, initial_k=30, final_k=5)
        judgment_count = 0
        for rank, res in enumerate(results, 1):
            chunk = res["point"]
            score = res["rerank_score"]
            payload = chunk.payload
            doc_id = payload.get("document_id", "N/A")
            doc_type = payload.get("document_type", "N/A")
            case_name = payload.get("case_name", "N/A")
            if doc_type == "judgment":
                judgment_count += 1
            print(f"  {rank}. Score={score:.4f} | Type: {doc_type} | Doc: {doc_id} | Case: {case_name}")

        print(f"\n>>> Judgments in Top 5: {judgment_count}/5")

    retriever.client.close()
    print("\nAll tests complete. Qdrant client closed.")

if __name__ == "__main__":
    run_tests()
