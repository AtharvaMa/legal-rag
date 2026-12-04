import fitz  # This is the PyMuPDF library
from pathlib import Path

def extract_text():
    # Define directories based on your project structure
    extracted_dir = Path("data/extracted")
    
    # Ensure the directory exists just in case
    extracted_dir.mkdir(parents=True, exist_ok=True)
    
    # Recursively find all PDFs in the extracted directory
    pdf_files = list(extracted_dir.rglob("*.pdf"))
    
    if not pdf_files:
        print("No PDF files found in data/extracted/")
        return

    print(f"Found {len(pdf_files)} PDFs. Starting extraction...")

    for pdf_path in pdf_files:
        try:
            # 1. Open the PDF (one at a time)
            document = fitz.open(pdf_path)
            full_text = ""

            # 2. Extract text page by page
            for page in document:
                full_text += page.get_text()

            # 3. Save text to a .txt file in the same base directory
            # Changes 'case_001.pdf' to 'case_001.txt'
            txt_filename = pdf_path.with_suffix('.txt').name 
            txt_output_path = extracted_dir / txt_filename
            
            with open(txt_output_path, "w", encoding="utf-8") as f:
                f.write(full_text)
            
            # 4. Close the document to immediately free up RAM before moving to the next
            document.close()
            
            print(f"Successfully extracted: {txt_filename}")
            
        except Exception as e:
            print(f"Failed to process {pdf_path.name}. Error: {e}")

if __name__ == "__main__":
    extract_text()