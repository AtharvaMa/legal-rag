import json
import requests
import os

try:
    from datasets import load_dataset
except ImportError:
    print("Please run: pip install datasets")
    exit(1)

def fetch_and_prepare_statutes():
    output_path = "data/statutes.jsonl"
    os.makedirs("data", exist_ok=True)
    
    statute_chunks = []
    
    # ---------------------------------------------------------
    # 1. Fetching BNS, BNSS, BSA from Hugging Face
    # ---------------------------------------------------------
    print("Fetching new criminal laws (BNS, BNSS, BSA) from Hugging Face...")
    try:
        # This dataset is pre-chunked for Legal RAG systems
        ds = load_dataset("Hrutik2003/Bns_Law_Rag_DB", split="train")
        for item in ds:
            text = item.get("text", "")
            if len(text.strip()) > 20:
                chunk = {
                    "id": f"CriminalLaw_{len(statute_chunks)}",
                    "text": text,
                    "metadata": {
                        "document_type": "statute",
                        "act_name": "Bharatiya Nyaya/Nagarik/Sakshya Sanhita (2023)"
                    }
                }
                statute_chunks.append(chunk)
        print(f"Loaded {len(ds)} chunks from Hugging Face.")
    except Exception as e:
        print(f"Error fetching from Hugging Face: {e}")

    # ---------------------------------------------------------
    # 2. Fetching Motor Vehicles Act (MVA) from GitHub
    # ---------------------------------------------------------
    print("\nFetching Motor Vehicles Act, 1988 from GitHub...")
    mva_url = "https://raw.githubusercontent.com/civictech-India/Indian-Law-Penal-Code-Json/main/MVA.json"
    try:
        response = requests.get(mva_url)
        if response.status_code == 200:
            mva_data = response.json()
            
            # The civictech JSON contains an array of sections
            for entry in mva_data:
                section_num = entry.get("section", "")
                title = entry.get("title", "")
                desc = entry.get("desc", "")
                
                # Format exactly as needed for BM25 keyword matching
                full_text = f"Section {section_num} of Motor Vehicles Act, 1988: {title}. {desc}".strip()
                
                if desc:
                    chunk = {
                        "id": f"MVA_1988_Sec_{section_num}",
                        "text": full_text,
                        "metadata": {
                            "document_type": "statute",
                            "act_name": "Motor Vehicles Act, 1988",
                            "section": f"Section {section_num}"
                        }
                    }
                    statute_chunks.append(chunk)
            print(f"Loaded {len(mva_data)} sections of the Motor Vehicles Act.")
        else:
            print(f"Failed to fetch MVA. Status Code: {response.status_code}")
    except Exception as e:
        print(f"Error fetching MVA from GitHub: {e}")

    # ---------------------------------------------------------
    # 3. Write out to statutes.jsonl
    # ---------------------------------------------------------
    print(f"\nWriting {len(statute_chunks)} total statutory chunks to {output_path}...")
    with open(output_path, 'w', encoding='utf-8') as f:
        for chunk in statute_chunks:
            f.write(json.dumps(chunk) + '\n')
            
    print("Done! You can now run the ingest_statutes.py script to embed these into Qdrant.")

if __name__ == "__main__":
    fetch_and_prepare_statutes()