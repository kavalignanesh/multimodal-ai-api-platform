
import os
import shutil
from pathlib import Path

import pytesseract
from PIL import Image


# Automatically locate Tesseract on Windows or Linux.
tesseract_path = (
    os.getenv("TESSERACT_CMD")
    or shutil.which("tesseract")
    or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

pytesseract.pytesseract.tesseract_cmd = tesseract_path


def extract_text_from_image(file_path: str) -> str:
    image_path = Path(file_path)

    if not image_path.exists():
        raise FileNotFoundError("Image file not found.")

    allowed_extensions = {".png", ".jpg", ".jpeg"}

    if image_path.suffix.lower() not in allowed_extensions:
        raise ValueError("Only PNG, JPG, and JPEG images are supported.")

    try:
        with Image.open(image_path) as image:
            image = image.convert("RGB")
            extracted_text = pytesseract.image_to_string(
                image,
                lang="eng"
            )

        if not extracted_text.strip():
            return "No readable text found in the image."

        return extracted_text.strip()

    except pytesseract.TesseractNotFoundError as error:
        raise RuntimeError(
            "Tesseract OCR engine not found. Check its installation."
        ) from error

    except Exception as error:
        raise RuntimeError(
            f"Image text extraction failed: {error}"
        ) from error
