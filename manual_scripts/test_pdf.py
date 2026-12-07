
from pathlib import Path
from app.services.pdf_service import extract_text_from_pdf

pdf_files = list(Path("uploads").glob("*.pdf"))

if not pdf_files:
    print("No PDF found in uploads folder.")
else:
    pdf_path = pdf_files[0]

    text = extract_text_from_pdf(str(pdf_path))

    print("PDF extraction successful!")
    print("File:", pdf_path.name)
    print("Extracted characters:", len(text))
    print("\nExtracted text preview:\n")
    print(text[:1000])
