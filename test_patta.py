import os
import sys

from ocr_engine import extract_text_from_image
from patta_extractor import extract_patta_details
from land_verification import verify_land, print_verification


print("=" * 60)
print("PATTA AI PROJECT")
print("=" * 60)


# ------------------------------------------------------------
# IMAGE
# ------------------------------------------------------------

image_path = os.path.join(
    "uploads",
    "patta.png"
)

if not os.path.exists(image_path):

    print("ERROR: Patta image not found.")
    print("Expected:", image_path)
    sys.exit()


print()
print("Image found:")
print(image_path)

print()
print("Starting OCR...")

# ------------------------------------------------------------
# OCR
# ------------------------------------------------------------

try:

    extracted_text = extract_text_from_image(
        image_path
    )

except Exception as e:

    print("OCR ERROR:")
    print(e)
    sys.exit()


print()
print("=" * 60)
print("OCR EXTRACTED TEXT")
print("=" * 60)

print(extracted_text)


# ------------------------------------------------------------
# PATTA EXTRACTION
# ------------------------------------------------------------

print()
print("=" * 60)
print("EXTRACTING PATTA DETAILS")
print("=" * 60)

try:

    details = extract_patta_details(
        extracted_text
    )

except Exception as e:

    print("PATTA EXTRACTION ERROR:")
    print(e)
    sys.exit()


for key, value in details.items():

    print(
        f"{key:<20}: {value}"
    )


# ------------------------------------------------------------
# LAND VERIFICATION
# ------------------------------------------------------------

print()
print("=" * 60)
print("STARTING LAND VERIFICATION")
print("=" * 60)

try:

    result = verify_land(
        details
    )

    print_verification(
        result
    )

except Exception as e:

    print("LAND VERIFICATION ERROR:")
    print(e)
    sys.exit()


print()
print("=" * 60)
print("PATTA + LAND VERIFICATION COMPLETED")
print("=" * 60)