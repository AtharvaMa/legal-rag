import re
import logging
import argparse
import sys
import time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed

# ---------------------------------------------------------------------------
# PRE-COMPILED REGEX PATTERNS (Performance Optimization)
# ---------------------------------------------------------------------------
PAGE_NUM_PATTERN = re.compile(r'(?i)^\s*-?\s*page\s*\d+\s*(?:of\s*\d+)?\s*-?\s*$', flags=re.MULTILINE)
DASH_NUM_PATTERN = re.compile(r'^\s*-\s*\d+\s*-\s*$', flags=re.MULTILINE)
BROKEN_WORD_PATTERN = re.compile(r'([a-zA-Z]+)-\n([a-zA-Z]+)')
WHITESPACE_PATTERN = re.compile(r'[ \t]+')
EXCESS_NEWLINE_PATTERN = re.compile(r'\n{3,}')

# ---------------------------------------------------------------------------
# LOGGING SETUP
# ---------------------------------------------------------------------------
def setup_logger(log_file: Path) -> logging.Logger:
    logger = logging.getLogger("CleanTextPipeline")
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

    # Console Handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    # File Handler
    fh = logging.FileHandler(log_file, encoding='utf-8')
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    
    return logger

# ---------------------------------------------------------------------------
# CORE LOGIC
# ---------------------------------------------------------------------------
def clean_legal_text(text: str) -> str:
    """Conservatively cleans legal text while preserving citations and sections."""
    text = PAGE_NUM_PATTERN.sub('', text)
    text = DASH_NUM_PATTERN.sub('', text)
    text = BROKEN_WORD_PATTERN.sub(r'\1\2', text)
    text = WHITESPACE_PATTERN.sub(' ', text)
    
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)
    
    text = EXCESS_NEWLINE_PATTERN.sub('\n\n', text)
    return text.strip()

def process_single_file(input_path: Path, output_dir: Path) -> tuple[Path, bool, str]:
    """Worker function for multiprocessing."""
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            raw_text = f.read()
            
        cleaned_text = clean_legal_text(raw_text)
        
        output_path = output_dir / input_path.name
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(cleaned_text)
            
        return (input_path, True, "")
    except Exception as e:
        return (input_path, False, str(e))

# ---------------------------------------------------------------------------
# ORCHESTRATION
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Clean extracted legal text files for RAG ingestion.")
    parser.add_argument("--input", type=str, default="data/extracted", help="Path to raw text files")
    parser.add_argument("--output", type=str, default="data/cleaned", help="Path to save cleaned files")
    parser.add_argument("--workers", type=int, default=None, help="Number of CPU cores to use (defaults to all)")
    args = parser.parse_args()

    input_dir = Path(args.input)
    output_dir = Path(args.output)
    
    # Ensure directories exist
    output_dir.mkdir(parents=True, exist_ok=True)
    log_file = output_dir / "clean_text.log"
    
    logger = setup_logger(log_file)
    logger.info(f"Starting text cleaning pipeline. Input: {input_dir} | Output: {output_dir}")

    txt_files = list(input_dir.glob("*.txt"))
    if not txt_files:
        logger.error(f"No .txt files found in {input_dir}")
        sys.exit(1)

    logger.info(f"Found {len(txt_files)} files. Processing...")
    
    success_count = 0
    failure_count = 0
    start_time = time.time()

    # CPU-bound task, so we use ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(process_single_file, path, output_dir): path for path in txt_files}
        
        for future in as_completed(futures):
            input_path, success, error_msg = future.result()
            
            if success:
                success_count += 1
                if success_count % 100 == 0:  # Log progress every 100 files
                    logger.info(f"Progress: Processed {success_count}/{len(txt_files)} files...")
            else:
                failure_count += 1
                logger.error(f"Failed to process {input_path.name}: {error_msg}")

    elapsed_time = time.time() - start_time
    logger.info("Pipeline Complete!")
    logger.info(f"Successfully cleaned: {success_count}")
    logger.info(f"Failed: {failure_count}")
    logger.info(f"Time taken: {elapsed_time:.2f} seconds")

if __name__ == "__main__":
    main()