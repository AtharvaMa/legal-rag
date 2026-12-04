import json
import re
import logging
import argparse
import sys
import time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed

try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    print("Error: Missing dependencies. Run: pip install langchain-text-splitters tiktoken")
    sys.exit(1)

# ---------------------------------------------------------------------------
# PRE-COMPILED REGEX FOR LEGAL BOUNDARIES
# ---------------------------------------------------------------------------
# Looks for these specific words appearing on their own line (case-insensitive)
LEGAL_HEADERS = [
    r"FACTS", r"ISSUES?", r"ARGUMENTS?", r"SUBMISSIONS?", 
    r"LAW", r"ANALYSIS", r"JUDGMENT", r"ORDER", r"CONCLUSION"
]
HEADER_PATTERN = re.compile(r'(?i)^\s*(' + '|'.join(LEGAL_HEADERS) + r')\s*$', flags=re.MULTILINE)

# ---------------------------------------------------------------------------
# LOGGING SETUP
# ---------------------------------------------------------------------------
def setup_logger(log_file: Path) -> logging.Logger:
    logger = logging.getLogger("ChunkingPipeline")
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
# CHUNKING LOGIC
# ---------------------------------------------------------------------------
def split_by_legal_sections(text: str) -> list[tuple[str, str]]:
    """Splits text by legal headers. Returns a list of (section_name, text_content)."""
    parts = HEADER_PATTERN.split(text)
    sections = []
    
    # The first part is usually introductory text before any header
    if parts[0].strip():
        sections.append(("INTRODUCTION", parts[0].strip()))
        
    # Iterate through the rest (header, then content)
    for i in range(1, len(parts), 2):
        header = parts[i].strip().upper()
        content = parts[i+1].strip() if i+1 < len(parts) else ""
        if content:
            sections.append((header, content))
            
    return sections

def process_single_document(txt_path: Path, metadata_dir: Path, output_dir: Path, chunk_size: int, chunk_overlap: int) -> tuple[Path, int, bool, str]:
    """Chunks a single document and attaches its metadata."""
    doc_id = txt_path.stem
    meta_path = metadata_dir / f"{doc_id}.json"
    
    try:
        # Load raw text and sidecar metadata
        with open(txt_path, "r", encoding="utf-8") as f:
            text = f.read()
            
        metadata = {}
        if meta_path.exists():
            with open(meta_path, "r", encoding="utf-8") as f:
                metadata = json.load(f)
        else:
            metadata = {"document_id": doc_id, "warning": "No metadata sidecar found"}

        # Step 1: Split by legal boundaries
        legal_sections = split_by_legal_sections(text)
        
        # Step 2: Configure token-aware text splitter
        # Using tiktoken (OpenAI's tokenizer) for accurate token math
        text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

        final_chunks = []
        chunk_counter = 1
        
        for section_name, section_text in legal_sections:
            # Step 3: Split large sections down to target token size
            sub_chunks = text_splitter.split_text(section_text)
            
            for sub_chunk in sub_chunks:
                # Inherit document metadata and add chunk-specific metadata
                chunk_meta = metadata.copy()
                chunk_meta.update({
                    "chunk_id": f"{doc_id}_chunk_{chunk_counter}",
                    "legal_section": section_name
                })
                
                final_chunks.append({
                    "metadata": chunk_meta,
                    "text": sub_chunk
                })
                chunk_counter += 1

        # Step 4: Save as JSONL (JSON Lines format) for easy vector DB ingestion
        output_path = output_dir / f"{doc_id}_chunks.jsonl"
        with open(output_path, "w", encoding="utf-8") as f:
            for chunk_obj in final_chunks:
                f.write(json.dumps(chunk_obj, ensure_ascii=False) + "\n")
                
        return (txt_path, len(final_chunks), True, "")
        
    except Exception as e:
        return (txt_path, 0, False, str(e))

# ---------------------------------------------------------------------------
# ORCHESTRATION
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Chunk legal texts using semantic boundaries and token limits.")
    parser.add_argument("--input", type=str, default="data/cleaned", help="Path to cleaned text")
    parser.add_argument("--metadata", type=str, default="data/metadata", help="Path to metadata JSONs")
    parser.add_argument("--output", type=str, default="data/chunks", help="Path to save output chunks")
    parser.add_argument("--chunk-size", type=int, default=800, help="Max tokens per chunk")
    parser.add_argument("--chunk-overlap", type=int, default=100, help="Token overlap between chunks")
    parser.add_argument("--workers", type=int, default=None, help="Number of CPU cores")
    args = parser.parse_args()

    input_dir = Path(args.input)
    meta_dir = Path(args.metadata)
    output_dir = Path(args.output)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    logger = setup_logger(output_dir / "chunking.log")
    
    logger.info("Initializing Legal Chunking Pipeline...")

    txt_files = list(input_dir.glob("*.txt"))
    if not txt_files:
        logger.error(f"No .txt files found in {input_dir}")
        sys.exit(1)

    logger.info(f"Processing {len(txt_files)} documents...")
    
    success_count = 0
    failure_count = 0
    total_chunks = 0
    start_time = time.time()

    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(
                process_single_document, 
                path, meta_dir, output_dir, args.chunk_size, args.chunk_overlap
            ): path 
            for path in txt_files
        }
        
        for future in as_completed(futures):
            txt_path, chunk_count, success, error_msg = future.result()
            
            if success:
                success_count += 1
                total_chunks += chunk_count
                if success_count % 100 == 0:
                    logger.info(f"Progress: Chunked {success_count}/{len(txt_files)} files (Generated {total_chunks} total chunks)...")
            else:
                failure_count += 1
                logger.error(f"Failed to chunk {txt_path.name}: {error_msg}")

    elapsed_time = time.time() - start_time
    logger.info("Pipeline Complete!")
    logger.info(f"Successfully processed documents: {success_count}")
    logger.info(f"Failed documents: {failure_count}")
    logger.info(f"Total logical chunks generated: {total_chunks}")
    logger.info(f"Time taken: {elapsed_time:.2f} seconds")

if __name__ == "__main__":
    main()