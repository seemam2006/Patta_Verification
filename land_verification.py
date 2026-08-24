import os
import re
import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "database", "land_records.csv")


# ============================================================
# TEXT NORMALIZATION
# ============================================================

def normalize_text(value):
    """
    Normalize text so OCR variations do not immediately
    become mismatches.
    """

    if value is None:
        return ""

    value = str(value).strip()

    if value.lower() in [
        "",
        "none",
        "nan",
        "கிடைக்கவில்லை",
        "not found",
        "unknown"
    ]:
        return ""

    # Remove OCR punctuation
    value = re.sub(r"[^\w\s/().-]", " ", value, flags=re.UNICODE)

    # Remove extra spaces
    value = re.sub(r"\s+", " ", value).strip()

    return value.casefold()


# ============================================================
# NUMBER NORMALIZATION
# ============================================================

def normalize_number(value):
    if value is None:
        return ""

    value = str(value).strip()

    # Convert common OCR separators
    value = value.replace(" ", "")
    value = value.replace("—", "-")
    value = value.replace("–", "-")

    return value


# ============================================================
# LAND AREA CONVERSION
# ============================================================

def extract_area_number(value):
    """
    Extract numeric land-area value.
    Supports values such as:
    1.25
    1.25 acre
    2.50
    """

    if value is None:
        return None

    text = str(value)

    match = re.search(r"\d+(?:\.\d+)?", text)

    if match:
        try:
            return float(match.group())
        except ValueError:
            return None

    return None


# ============================================================
# FIELD COMPARISON
# ============================================================

def compare_text_fields(extracted, reference):
    extracted_norm = normalize_text(extracted)
    reference_norm = normalize_text(reference)

    if not extracted_norm:
        return {
            "status": "MISSING",
            "match": False,
            "extracted": extracted,
            "reference": reference,
            "explanation": "The field could not be extracted from the Patta document."
        }

    if not reference_norm:
        return {
            "status": "REFERENCE_MISSING",
            "match": False,
            "extracted": extracted,
            "reference": reference,
            "explanation": "The reference land record does not contain this field."
        }

    if extracted_norm == reference_norm:
        return {
            "status": "MATCH",
            "match": True,
            "extracted": extracted,
            "reference": reference,
            "explanation": "Extracted value matches the reference land record."
        }

    # Partial matching for names and village names
    if (
        extracted_norm in reference_norm
        or reference_norm in extracted_norm
    ):
        return {
            "status": "PARTIAL_MATCH",
            "match": True,
            "extracted": extracted,
            "reference": reference,
            "explanation": "The values are similar but not exactly identical."
        }

    return {
        "status": "MISMATCH",
        "match": False,
        "extracted": extracted,
        "reference": reference,
        "explanation": (
            f"Extracted value '{extracted}' differs from "
            f"reference value '{reference}'."
        )
    }


# ============================================================
# AREA COMPARISON
# ============================================================

def compare_area(extracted, reference):

    extracted_area = extract_area_number(extracted)
    reference_area = extract_area_number(reference)

    if extracted_area is None:
        return {
            "status": "MISSING",
            "match": False,
            "extracted": extracted,
            "reference": reference,
            "difference": 0.0,
            "explanation": "Land area could not be extracted."
        }

    if reference_area is None:
        return {
            "status": "REFERENCE_MISSING",
            "match": False,
            "extracted": extracted,
            "reference": reference,
            "difference": 0.0,
            "explanation": "Reference land area is unavailable."
        }

    difference = abs(extracted_area - reference_area)

    # Small OCR/rounding tolerance
    if difference <= 0.05:
        return {
            "status": "MATCH",
            "match": True,
            "extracted": extracted,
            "reference": reference,
            "difference": difference,
            "explanation": "Land area matches within the allowed tolerance."
        }

    return {
        "status": "MISMATCH",
        "match": False,
        "extracted": extracted,
        "reference": reference,
        "difference": difference,
        "explanation": (
            f"Land area differs by {difference:.2f} "
            f"from the reference record."
        )
    }


# ============================================================
# FIND REFERENCE RECORD
# ============================================================

def find_reference_record(details, dataframe):

    if dataframe.empty:
        return None, "Reference dataset is empty."

    # Possible column names
    column_mapping = {
        "owner": [
            "owner_name",
            "Owner Name",
            "owner",
            "உரிமையாளர்"
        ],
        "patta": [
            "patta_number",
            "Patta Number",
            "patta_no",
            "பட்டா எண்"
        ],
        "survey": [
            "survey_number",
            "Survey Number",
            "survey_no",
            "சர்வே எண்"
        ],
        "village": [
            "village",
            "Village",
            "வருவாய் கிராமம்"
        ],
        "taluk": [
            "taluk",
            "Taluk",
            "வட்டம்"
        ],
        "district": [
            "district",
            "District",
            "மாவட்டம்"
        ]
    }

    def get_column(possible_names):

        for name in possible_names:
            if name in dataframe.columns:
                return name

        return None

    patta_column = get_column(column_mapping["patta"])
    survey_column = get_column(column_mapping["survey"])
    village_column = get_column(column_mapping["village"])
    taluk_column = get_column(column_mapping["taluk"])
    district_column = get_column(column_mapping["district"])

    candidates = dataframe.copy()

    # --------------------------------------------------------
    # BEST MATCH: PATTA NUMBER
    # --------------------------------------------------------

    patta_value = normalize_number(
        details.get("பட்டா எண்", "")
    )

    if patta_column and patta_value:

        candidates = candidates[
            candidates[patta_column]
            .astype(str)
            .map(normalize_number)
            == patta_value
        ]

    # --------------------------------------------------------
    # SECOND MATCH: SURVEY NUMBER
    # --------------------------------------------------------

    survey_value = normalize_number(
        details.get("சர்வே எண்", "")
    )

    if survey_column and survey_value and len(candidates) > 1:

        candidates = candidates[
            candidates[survey_column]
            .astype(str)
            .map(normalize_number)
            == survey_value
        ]

    # --------------------------------------------------------
    # DISTRICT
    # --------------------------------------------------------

    district_value = normalize_text(
        details.get("மாவட்டம்", "")
    )

    if district_column and district_value and len(candidates) > 1:

        candidates = candidates[
            candidates[district_column]
            .astype(str)
            .map(normalize_text)
            == district_value
        ]

    # --------------------------------------------------------
    # TALUK
    # --------------------------------------------------------

    taluk_value = normalize_text(
        details.get("வட்டம்", "")
    )

    if taluk_column and taluk_value and len(candidates) > 1:

        candidates = candidates[
            candidates[taluk_column]
            .astype(str)
            .map(normalize_text)
            == taluk_value
        ]

    # --------------------------------------------------------
    # VILLAGE
    # --------------------------------------------------------

    village_value = normalize_text(
        details.get("வருவாய் கிராமம்", "")
    )

    if village_column and village_value and len(candidates) > 1:

        candidates = candidates[
            candidates[village_column]
            .astype(str)
            .map(normalize_text)
            == village_value
        ]

    if len(candidates) == 1:
        return candidates.iloc[0].to_dict(), "Unique reference record found."

    if len(candidates) > 1:
        return None, "Multiple reference records found."

    return None, "No matching reference record found."


# ============================================================
# LAND VERIFICATION ENGINE
# ============================================================

def verify_land(details):

    print()
    print("=" * 60)
    print("AI LAND VERIFICATION ENGINE")
    print("=" * 60)

    # --------------------------------------------------------
    # LOAD DATASET
    # --------------------------------------------------------

    if not os.path.exists(DATASET_PATH):

        print("ERROR: Reference dataset not found.")
        print("Expected:")
        print(DATASET_PATH)

        return {
            "status": "ERROR",
            "verification_score": 0,
            "risk": "HIGH",
            "fields": {},
            "inconsistencies": [],
            "ml_features": {}
        }

    try:
        dataframe = pd.read_csv(
            DATASET_PATH,
            encoding="utf-8-sig"
        )
    except Exception as e:

        print("ERROR loading reference dataset:")
        print(e)

        return {
            "status": "ERROR",
            "verification_score": 0,
            "risk": "HIGH",
            "fields": {},
            "inconsistencies": [],
            "ml_features": {}
        }

    # --------------------------------------------------------
    # FIND RECORD
    # --------------------------------------------------------

    reference, reference_message = find_reference_record(
        details,
        dataframe
    )

    if reference is None:

        print("STATUS            : UNVERIFIED")
        print("VERIFICATION SCORE: 0 / 100")
        print("PROPERTY RISK     : HIGH")
        print("REFERENCE MATCHED :", reference_message)

        result = {
            "status": "UNVERIFIED",
            "verification_score": 0,
            "risk": "HIGH",
            "reference": None,
            "fields": {},
            "inconsistencies": [
                reference_message
            ],
            "ml_features": {
                "number_of_matches": 0,
                "number_of_mismatches": 0,
                "number_of_missing_fields": 7,
                "critical_mismatch": 0,
                "land_area_difference": 0.0,
                "verification_score": 0,
                "risk_encoded": 2
            }
        }

        return result

    # --------------------------------------------------------
    # FIELD MAP
    # --------------------------------------------------------

    fields = {
        "Owner Name": (
            "உரிமையாளர்",
            [
                "owner_name",
                "Owner Name",
                "owner",
                "உரிமையாளர்"
            ]
        ),

        "Patta Number": (
            "பட்டா எண்",
            [
                "patta_number",
                "Patta Number",
                "patta_no",
                "பட்டா எண்"
            ]
        ),

        "Survey Number": (
            "சர்வே எண்",
            [
                "survey_number",
                "Survey Number",
                "survey_no",
                "சர்வே எண்"
            ]
        ),

        "Village": (
            "வருவாய் கிராமம்",
            [
                "village",
                "Village",
                "வருவாய் கிராமம்"
            ]
        ),

        "Taluk": (
            "வட்டம்",
            [
                "taluk",
                "Taluk",
                "வட்டம்"
            ]
        ),

        "District": (
            "மாவட்டம்",
            [
                "district",
                "District",
                "மாவட்டம்"
            ]
        ),

        "Land Area": (
            "நிலப்பரப்பு",
            [
                "land_area",
                "Land Area",
                "area",
                "நிலப்பரப்பு"
            ]
        )
    }

    # --------------------------------------------------------
    # FIND REFERENCE COLUMNS
    # --------------------------------------------------------

    def find_column(names):

        for name in names:

            if name in reference:
                return name

        return None

    # --------------------------------------------------------
    # VERIFY EACH FIELD
    # --------------------------------------------------------

    verification_fields = {}
    mismatches = []
    missing_fields = 0
    matches = 0
    partial_matches = 0
    critical_mismatch = 0
    land_area_difference = 0.0

    critical_fields = [
        "Owner Name",
        "Patta Number",
        "Survey Number"
    ]

    for field_name, mapping in fields.items():

        extracted_key = mapping[0]
        possible_reference_columns = mapping[1]

        extracted_value = details.get(
            extracted_key,
            ""
        )

        reference_column = find_column(
            possible_reference_columns
        )

        if reference_column is None:

            verification_fields[field_name] = {
                "status": "REFERENCE_MISSING",
                "match": False,
                "extracted": extracted_value,
                "reference": "",
                "explanation": "Reference field is unavailable."
            }

            continue

        reference_value = reference.get(
            reference_column,
            ""
        )

        if field_name == "Land Area":

            comparison = compare_area(
                extracted_value,
                reference_value
            )

            land_area_difference = comparison.get(
                "difference",
                0.0
            )

        else:

            comparison = compare_text_fields(
                extracted_value,
                reference_value
            )

        verification_fields[field_name] = comparison

        status = comparison["status"]

        if status == "MATCH":
            matches += 1

        elif status == "PARTIAL_MATCH":
            partial_matches += 1

        elif status == "MISMATCH":

            mismatches.append(
                f"{field_name}: {comparison['explanation']}"
            )

            if field_name in critical_fields:
                critical_mismatch += 1

        elif status == "MISSING":
            missing_fields += 1

    # --------------------------------------------------------
    # SCORE
    # --------------------------------------------------------

    total_fields = len(fields)

    score = 0

    for field_result in verification_fields.values():

        status = field_result["status"]

        if status == "MATCH":
            score += 100 / total_fields

        elif status == "PARTIAL_MATCH":
            score += 50 / total_fields

    score = round(score)

    # --------------------------------------------------------
    # RISK CLASSIFICATION
    # --------------------------------------------------------

    if critical_mismatch > 0 or score < 50:
        risk = "HIGH"

    elif score < 80 or len(mismatches) > 0:
        risk = "MEDIUM"

    else:
        risk = "LOW"

    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    if risk == "LOW":
        status = "VERIFIED"

    elif risk == "MEDIUM":
        status = "PARTIALLY VERIFIED"

    else:
        status = "SUSPICIOUS"

    # --------------------------------------------------------
    # ML FEATURES
    # --------------------------------------------------------

    risk_encoding = {
        "LOW": 0,
        "MEDIUM": 1,
        "HIGH": 2
    }

    ml_features = {
        "number_of_matches": matches,
        "number_of_partial_matches": partial_matches,
        "number_of_mismatches": len(mismatches),
        "number_of_missing_fields": missing_fields,
        "critical_mismatch": critical_mismatch,
        "land_area_difference": round(
            land_area_difference,
            4
        ),
        "verification_score": score,
        "risk_encoded": risk_encoding[risk]
    }

    # --------------------------------------------------------
    # PRINT RESULT
    # --------------------------------------------------------

    print(
        f"STATUS            : {status}"
    )

    print(
        f"VERIFICATION SCORE: {score} / 100"
    )

    print(
        f"PROPERTY RISK     : {risk}"
    )

    print(
        "REFERENCE MATCHED : Unique reference record found."
    )

    print()
    print("=" * 60)
    print("FIELD LEVEL VERIFICATION")
    print("=" * 60)

    for field_name, result_field in verification_fields.items():

        print()
        print(field_name)

        print(
            "  Extracted :",
            result_field.get("extracted", "")
        )

        print(
            "  Reference :",
            result_field.get("reference", "")
        )

        print(
            "  Status    :",
            result_field.get("status", "")
        )

        print(
            "  Explanation:",
            result_field.get("explanation", "")
        )

    print()
    print("=" * 60)
    print("SUSPICIOUS INCONSISTENCIES")
    print("=" * 60)

    if mismatches:

        for mismatch in mismatches:
            print("-", mismatch)

    else:
        print("No suspicious inconsistencies detected.")

    print()
    print("=" * 60)
    print("ML-READY FRAUD FEATURES")
    print("=" * 60)

    for key, value in ml_features.items():
        print(f"{key}: {value}")

    return {
        "status": status,
        "verification_score": score,
        "risk": risk,
        "reference": reference,
        "fields": verification_fields,
        "inconsistencies": mismatches,
        "ml_features": ml_features
    }


# ============================================================
# PRINT VERIFICATION
# ============================================================

def print_verification(result):

    print()
    print("=" * 60)
    print("LAND VERIFICATION SUMMARY")
    print("=" * 60)

    print(
        "Status:",
        result.get("status", "UNKNOWN")
    )

    print(
        "Verification Score:",
        result.get("verification_score", 0),
        "/ 100"
    )

    print(
        "Property Risk:",
        result.get("risk", "HIGH")
    )

    print()
    print("Field Results")
    print("-" * 60)

    for field_name, field_result in result.get(
        "fields",
        {}
    ).items():

        print(
            f"{field_name}: "
            f"{field_result.get('status', 'UNKNOWN')}"
        )

    print()
    print("Inconsistencies")
    print("-" * 60)

    inconsistencies = result.get(
        "inconsistencies",
        []
    )

    if inconsistencies:

        for item in inconsistencies:
            print("-", item)

    else:
        print("None")

    print()
    print("ML Features")
    print("-" * 60)

    for key, value in result.get(
        "ml_features",
        {}
    ).items():

        print(
            f"{key}: {value}"
        )


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("LAND VERIFICATION ENGINE TEST")
    print("=" * 60)

    sample_details = {
        "மாவட்டம்": "பெரம்பலூர்",
        "வட்டம்": "பெரம்பலூர்",
        "வருவாய் கிராமம்": "பெரம்பலூர் (வடக்கு)",
        "பட்டா எண்": "2423",
        "உரிமையாளர்": "துரைசாமி நாடார்",
        "தந்தை பெயர்": "சுயம்பு லிங்கராஜ்",
        "பாலினம்": "",
        "சர்வே எண்": "7/0105",
        "நிலப்பரப்பு": "",
        "தேதி": "22-09-2017"
    }

    result = verify_land(sample_details)

    print_verification(result)