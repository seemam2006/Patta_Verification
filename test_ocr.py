import os
import cv2
import pytesseract


# Tesseract location
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def preprocess_image(image_path):
    os.makedirs("outputs", exist_ok=True)

    image = cv2.imread(image_path)

    if image is None:
        raise FileNotFoundError(f"Image not found: {image_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Improve Tamil document OCR
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

    # Remove noise
    gray = cv2.GaussianBlur(gray, (3, 3), 0)

    # Threshold
    processed = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )[1]

    output_path = "outputs/preprocessed_patta.png"
    cv2.imwrite(output_path, processed)

    print("Preprocessed image saved:", output_path)

    return processed


def extract_text_from_image(image_path):

    print("Preprocessing image...")

    image = preprocess_image(image_path)

    print("Running Tesseract OCR...")

    # Tamil + English because the document contains numbers
    config = "--oem 3 --psm 6"

    text = pytesseract.image_to_string(
        image,
        lang="tam+eng",
        config=config
    )

    return text