import json
from pathlib import Path

def build_master_dataset():
    input_dir = Path("data/chunks")
    output_dir = Path("data/processed")
    
    # Ensure the output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)
    master_file = output_dir / "chunks.jsonl"
    
    jsonl_files = list(input_dir.glob("*.jsonl"))
    if not jsonl_files:
        print("No chunk files found in data/chunks/")
        return
        
    print(f"Combining {len(jsonl_files)} files into master dataset...")
    
    total_lines = 0
    with open(master_file, 'w', encoding='utf-8') as outfile:
        for jsonl_file in jsonl_files:
            with open(jsonl_file, 'r', encoding='utf-8') as infile:
                for line in infile:
                    # Parse the existing line
                    data = json.loads(line)
                    
                    # Extract the chunk_id from metadata to put it at the root level
                    # (This matches your tutorial's exact schema)
                    chunk_id = data["metadata"].pop("chunk_id", f"unknown_id_{total_lines}")
                    
                    # Restructure to match Step 11 schema
                    formatted_data = {
                        "id": chunk_id,
                        "text": data["text"],
                        "metadata": data["metadata"]
                    }
                    
                    # Write the formatted line to the master file
                    outfile.write(json.dumps(formatted_data, ensure_ascii=False) + "\n")
                    total_lines += 1
                    
    print(f"Success! Master dataset created at {master_file} with {total_lines} total chunks.")

if __name__ == "__main__":
    build_master_dataset()