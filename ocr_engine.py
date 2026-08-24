import os
import re
import cv2
import pytesseract

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

if not os.path.exists(TESSERACT_PATH):
    raise FileNotFoundError(
        "Tesseract-OCR not found at C:\\Program Files\\Tesseract-OCR"
    )

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


def preprocess_images(image_path):

    image = cv2.imread(image_path)

    if image is None:
        raise ValueError("Unable to read uploaded image.")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Upscale
    gray = cv2.resize(
        gray,
        None,
        fx=3,
        fy=3,
        interpolation=cv2.INTER_CUBIC
    )

    # Remove small noise
    denoised = cv2.fastNlMeansDenoising(
        gray,
        None,
        10,
        7,
        21
    )

    # OTSU
    _, otsu = cv2.threshold(
        denoised,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # Adaptive threshold
    adaptive = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        41,
        15
    )

    os.makedirs("outputs", exist_ok=True)

    cv2.imwrite(
        "outputs/preprocessed_patta.png",
        otsu
    )

    cv2.imwrite(
        "outputs/preprocessed_otsu.png",
        otsu
    )

    cv2.imwrite(
        "outputs/preprocessed_adaptive.png",
        adaptive
    )

    cv2.imwrite(
        "outputs/preprocessed_gray.png",
        denoised
    )

    return [
        denoised,
        otsu,
        adaptive
    ]


def run_ocr(image, psm):

    config = f"--oem 3 --psm {psm}"

    try:

        text = pytesseract.image_to_string(
            image,
            lang="tam+eng",
            config=config
        )

        return text

    except Exception as e:

        print("OCR error:", e)

        return ""


def score_ocr(text):

    if not text:
        return 0

    score = 0

    important_words = [
        "தமிழ்நாடு",
        "அரசு",
        "வருவாய்த்",
        "துறை",
        "மாவட்டம்",
        "வட்டம்",
        "வருவாய்",
        "கிராமம்",
        "பட்டா",
        "உரிமையாளர்",
        "உரிமையாளர்கள்",
        "மகன்",
        "மகள்",
        "தந்தை",
        "சர்வே",
        "நிலப்பரப்பு",
        "தேதி"
    ]

    for word in important_words:

        if word in text:
            score += 10

    # Survey pattern
    if re.search(
        r"\b\d+\s*/\s*\d+\b",
        text
    ):
        score += 15

    # Date pattern
    if re.search(
        r"\b\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}\b",
        text
    ):
        score += 15

    # Patta number
    if re.search(
        r"பட்டா.{0,15}\d+",
        text
    ):
        score += 20

    # Text quantity
    score += min(
        len(text) / 100,
        30
    )

    return score


def extract_text_from_image(image_path):

    print("Preprocessing image...")

    images = preprocess_images(
        image_path
    )

    print("Running Tesseract OCR...")

    results = []

    psm_modes = [
        3,
        4,
        6,
        11,
        12
    ]

    for image in images:

        for psm in psm_modes:

            text = run_ocr(
                image,
                psm
            )

            if text.strip():

                score = score_ocr(
                    text
                )

                results.append(
                    (
                        score,
                        text
                    )
                )

    if not results:
        return ""

    results.sort(
        key=lambda x: x[0],
        reverse=True
    )

    best_score, best_text = results[0]

    print(
        f"Best OCR score: {best_score:.2f}"
    )

    return best_text


def extract_text_multiple_modes(image_path):

    return extract_text_from_image(
        image_path
    )