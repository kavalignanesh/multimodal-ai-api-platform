
from pathlib import Path
from app.services.document_processing import process_pdf_document

pdf_files = list(Path("uploads").glob("*.pdf"))

if not pdf_files:
    print("No PDF found in uploads folder.")
else:
    result = process_pdf_document(str(pdf_files[0]))

    print("PDF processing successful!")
    print("Filename:", result["filename"])
    print("Total characters:", result["total_characters"])
    print("Total chunks:", result["total_chunks"])

    print("\nFirst chunk preview:\n")
    print(result["chunks"][0])
