
from pathlib import Path

from app.services.pdf_service import extract_text_from_pdf
from app.services.image_processing import extract_text_from_image
from app.services.text_chunking import split_text_into_chunks


def process_document(file_path: str) -> dict:
    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        extracted_text = extract_text_from_pdf(file_path)

    elif extension in {".png", ".jpg", ".jpeg"}:
        extracted_text = extract_text_from_image(file_path)

    else:
        raise ValueError("Unsupported document format.")

    if not extracted_text.strip():
        raise ValueError("No readable text found in the document.")

    chunks = split_text_into_chunks(
        extracted_text,
        chunk_size=800,
        chunk_overlap=150
    )

    return {
        "filename": Path(file_path).name,
        "total_characters": len(extracted_text),
        "total_chunks": len(chunks),
        "chunks": chunks
    }
