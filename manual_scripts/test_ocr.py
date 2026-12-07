
from app.services.image_processing import extract_text_from_image

image_path = input("Enter the image file path: ")

try:
    extracted_text = extract_text_from_image(image_path)

    print("\n========== EXTRACTED TEXT ==========\n")
    print(extracted_text)

except Exception as error:
    print("OCR Error:", error)
