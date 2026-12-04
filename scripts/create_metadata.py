import json
import logging
import argparse
import sys
import time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed

# ---------------------------------------------------------------------------
# LOGGING SETUP
# ---------------------------------------------------------------------------
def setup_logger(log_file: Path) -> logging.Logger:
    logger = logging.getLogger("MetadataPipeline")
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    fh = logging.FileHandler(log_file, encoding='utf-8')
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    
    return logger

# ---------------------------------------------------------------------------
# METADATA GENERATION LOGIC
# ---------------------------------------------------------------------------
def load_master_metadata(metadata_path: Path, logger: logging.Logger) -> dict:
    """Loads the master JSON index to cross-reference document IDs."""
    if not metadata_path.exists():
        logger.warning(f"Master metadata file not found at {metadata_path}. Using fallback generation.")
        return {}
    
    try:
        with open(metadata_path, 'r', encoding='utf-8') as f:
            # Assuming the index is a JSON object mapping doc_id -> metadata
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load master metadata: {e}")
        return {}

def generate_sidecar_metadata(txt_path: Path, output_dir: Path, master_data: dict) -> tuple[Path, bool, str]:
    """Generates a sidecar .json file for a given .txt file."""
    doc_id = txt_path.stem  # e.g., 'case_001'
    
    try:
        # 1. Look up actual metadata if we have a master index
        specific_data = master_data.get(doc_id, {})
        
        # 2. Map to the required schema, falling back to defaults/heuristics if missing
        metadata_schema = {
            "document_id": doc_id,
            "court": specific_data.get("court", "Supreme Court of India"),
            "year": specific_data.get("year", 2023),
            "case_name": specific_data.get("case_name", "Unknown Case"),
            "judgment_date": specific_data.get("judgment_date", "Unknown Date"),
            "citation": specific_data.get("citation", "Unknown Citation"),
            "source": specific_data.get("source", "Indian Supreme Court Judgments Dataset"),
            "document_type": specific_data.get("document_type", "judgment")
        }
        
        # 3. Save as a JSON sidecar file
        json_output_path = output_dir / f"{doc_id}.json"
        with open(json_output_path, "w", encoding="utf-8") as f:
            json.dump(metadata_schema, f, indent=4, ensure_ascii=False)
            
        return (txt_path, True, "")
    except Exception as e:
        return (txt_path, False, str(e))

# ---------------------------------------------------------------------------
# ORCHESTRATION
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Generate metadata sidecar files for legal texts.")
    parser.add_argument("--input", type=str, default="data/cleaned", help="Path to cleaned text files")
    parser.add_argument("--output", type=str, default="data/metadata", help="Path to save JSON sidecars")
    parser.add_argument("--master-index", type=str, default="data/raw/metadata.index.json", help="Path to downloaded metadata index")
    parser.add_argument("--workers", type=int, default=None, help="Number of CPU cores to use")
    args = parser.parse_args()

    input_dir = Path(args.input)
    output_dir = Path(args.output)
    master_index_path = Path(args.master_index)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    logger = setup_logger(output_dir / "metadata_generation.log")
    
    logger.info("Initializing Metadata Generation Pipeline...")
    
    # Load the master metadata dictionary if it exists
    master_data = load_master_metadata(master_index_path, logger)

    txt_files = list(input_dir.glob("*.txt"))
    if not txt_files:
        logger.error(f"No .txt files found in {input_dir}")
        sys.exit(1)

    logger.info(f"Generating metadata for {len(txt_files)} files...")
    
    success_count = 0
    failure_count = 0
    start_time = time.time()

    # Process files in parallel
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(generate_sidecar_metadata, path, output_dir, master_data): path 
            for path in txt_files
        }
        
        for future in as_completed(futures):
            txt_path, success, error_msg = future.result()
            
            if success:
                success_count += 1
                if success_count % 100 == 0:
                    logger.info(f"Progress: Generated {success_count}/{len(txt_files)} metadata files...")
            else:
                failure_count += 1
                logger.error(f"Failed to process {txt_path.name}: {error_msg}")

    elapsed_time = time.time() - start_time
    logger.info("Pipeline Complete!")
    logger.info(f"Successfully generated: {success_count}")
    logger.info(f"Failed: {failure_count}")
    logger.info(f"Time taken: {elapsed_time:.2f} seconds")

if __name__ == "__main__":
    main()