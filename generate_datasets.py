import csv
import random

random.seed(42)

# ============================================================
# SETTINGS
# ============================================================

REFERENCE_RECORDS = 2000
ML_RECORDS = 5000

# ============================================================
# SAMPLE OWNER NAMES
# ============================================================

owners = [
    "துரைசாமி நாடார்",
    "சுயம்பு லிங்கராஜ்",
    "ராமசாமி",
    "முருகன்",
    "குமார்",
    "செல்வராஜ்",
    "லட்சுமி",
    "சாந்தி",
    "மணிகண்டன்",
    "ராஜேந்திரன்",
    "பாலசுப்பிரமணியன்",
    "கலையரசி",
    "அருண்குமார்",
    "விஜயகுமார்",
    "மாலதி",
    "பிரபாகரன்",
    "சிவகுமார்",
    "மோகன்",
    "ரவி",
    "சரவணன்",
    "வெங்கடேசன்",
    "சுதாகர்",
    "கோபால்",
    "முரளி",
    "ரமேஷ்",
    "சுரேஷ்",
    "கண்ணன்",
    "தங்கராஜ்",
    "ராஜா",
    "அன்பழகன்",
    "பிரகாஷ்",
    "பிரேமா",
    "வசந்த்",
    "கார்த்திக்",
    "தேவி",
    "மீனாட்சி",
    "ஜெயக்குமார்",
    "சரவணகுமார்",
    "பூங்கொடி",
    "நடராஜன்",
    "சுரேஷ்குமார்",
    "மோகன்ராஜ்",
    "பாண்டியன்",
    "செந்தில்குமார்",
    "மாரியப்பன்",
    "கோவிந்தன்",
    "சண்முகம்",
    "பாலமுருகன்",
    "வேல்முருகன்",
    "சக்திவேல்"
]

# ============================================================
# VILLAGE / TALUK / DISTRICT
# ============================================================

locations = [
    ("பெரம்பலூர் (வடக்கு)", "பெரம்பலூர்", "பெரம்பலூர்"),
    ("பெரம்பலூர் (தெற்கு)", "பெரம்பலூர்", "பெரம்பலூர்"),
    ("வேப்பந்தட்டை", "வேப்பந்தட்டை", "பெரம்பலூர்"),
    ("வேப்பூர்", "வேப்பூர்", "பெரம்பலூர்"),
    ("குன்னம்", "குன்னம்", "பெரம்பலூர்"),
    ("அரும்பாவூர்", "வேப்பந்தட்டை", "பெரம்பலூர்"),
    ("சிறுவாச்சூர்", "பெரம்பலூர்", "பெரம்பலூர்"),
    ("கிருஷ்ணாபுரம்", "வேப்பூர்", "பெரம்பலூர்"),
    ("ஆலத்தூர்", "ஆலத்தூர்", "பெரம்பலூர்"),
    ("செட்டிகுளம்", "பெரம்பலூர்", "பெரம்பலூர்"),
    ("வேலூர்", "வேப்பூர்", "பெரம்பலூர்"),
    ("நக்கசேலம்", "பெரம்பலூர்", "பெரம்பலூர்"),
    ("பாடாலூர்", "ஆலத்தூர்", "பெரம்பலூர்"),
    ("அயிலூர்", "குன்னம்", "பெரம்பலூர்"),
    ("அத்தியூர்", "வேப்பந்தட்டை", "பெரம்பலூர்"),
    ("சத்திரமனை", "பெரம்பலூர்", "பெரம்பலூர்"),
    ("எசனை", "பெரம்பலூர்", "பெரம்பலூர்"),
    ("புதுநடுவலூர்", "குன்னம்", "பெரம்பலூர்"),
    ("திருவாலந்துறை", "வேப்பூர்", "பெரம்பலூர்"),
    ("மருவத்தூர்", "ஆலத்தூர்", "பெரம்பலூர்")
]

# ============================================================
# CREATE REFERENCE LAND RECORDS
# ============================================================

reference_records = []

for i in range(REFERENCE_RECORDS):

    village, taluk, district = locations[
        i % len(locations)
    ]

    owner = owners[
        i % len(owners)
    ]

    patta_number = 2423 + i

    survey_major = 1 + (i // 100)

    survey_minor = (i % 100) + 1

    survey_number = (
        f"{survey_major}/{survey_minor:04d}"
    )

    land_area = round(
        random.uniform(0.50, 10.00),
        2
    )

    reference_records.append({

        "owner_name": owner,

        "patta_number": patta_number,

        "survey_number": survey_number,

        "village": village,

        "taluk": taluk,

        "district": district,

        "land_area": land_area
    })


# ============================================================
# SAVE REFERENCE DATASET
# ============================================================

with open(
    "land_records.csv",
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "owner_name",
            "patta_number",
            "survey_number",
            "village",
            "taluk",
            "district",
            "land_area"
        ]
    )

    writer.writeheader()

    writer.writerows(
        reference_records
    )


# ============================================================
# CREATE ML FRAUD DATASET
# ============================================================

training_records = []

for i in range(ML_RECORDS):

    scenario = random.choices(

        [
            "clean",
            "minor_difference",
            "partial_match",
            "mismatch",
            "missing",
            "fraud"
        ],

        weights=[
            25,
            15,
            15,
            15,
            10,
            20
        ],

        k=1
    )[0]


    # --------------------------------------------------------
    # LOW RISK
    # --------------------------------------------------------

    if scenario == "clean":

        matches = 7
        partial = 0
        mismatches = 0
        missing = 0
        critical = 0
        area_difference = 0.0

        risk = "Low"


    # --------------------------------------------------------
    # LOW / MEDIUM
    # --------------------------------------------------------

    elif scenario == "minor_difference":

        matches = 6
        partial = 1
        mismatches = 0
        missing = 0
        critical = 0

        area_difference = round(
            random.uniform(0.01, 0.15),
            2
        )

        risk = random.choice(
            ["Low", "Low", "Medium"]
        )


    # --------------------------------------------------------
    # MEDIUM
    # --------------------------------------------------------

    elif scenario == "partial_match":

        matches = random.choice(
            [4, 5]
        )

        partial = random.choice(
            [1, 2]
        )

        mismatches = max(
            0,
            7 - matches - partial
        )

        missing = 0

        critical = random.choice(
            [0, 0, 1]
        )

        area_difference = round(
            random.uniform(0.10, 0.75),
            2
        )

        risk = "Medium"


    # --------------------------------------------------------
    # MEDIUM / HIGH
    # --------------------------------------------------------

    elif scenario == "mismatch":

        matches = random.choice(
            [3, 4]
        )

        partial = random.choice(
            [0, 1]
        )

        mismatches = (
            7 - matches - partial
        )

        missing = random.choice(
            [0, 1]
        )

        critical = random.choice(
            [0, 1]
        )

        area_difference = round(
            random.uniform(0.30, 2.00),
            2
        )

        if critical == 1:
            risk = "High"
        else:
            risk = "Medium"


    # --------------------------------------------------------
    # MISSING DATA
    # --------------------------------------------------------

    elif scenario == "missing":

        missing = random.choice(
            [1, 2, 3]
        )

        mismatches = random.choice(
            [0, 1, 2]
        )

        partial = random.choice(
            [0, 1]
        )

        matches = max(
            0,
            7 - missing - mismatches - partial
        )

        critical = 1 if mismatches >= 2 else 0

        area_difference = round(
            random.uniform(0.00, 1.50),
            2
        )

        if critical:
            risk = "High"
        else:
            risk = "Medium"


    # --------------------------------------------------------
    # HIGH RISK / FRAUD
    # --------------------------------------------------------

    else:

        matches = random.choice(
            [1, 2, 3]
        )

        partial = random.choice(
            [0, 1]
        )

        mismatches = max(
            1,
            7 - matches - partial
        )

        missing = random.choice(
            [0, 1, 2]
        )

        critical = 1

        area_difference = round(
            random.uniform(1.00, 8.00),
            2
        )

        risk = "High"


    # ========================================================
    # VERIFICATION SCORE
    # ========================================================

    score = 100

    score -= mismatches * 15

    score -= partial * 5

    score -= missing * 8

    score -= critical * 15

    score -= min(
        area_difference * 5,
        20
    )

    score = round(
        max(
            0,
            min(
                100,
                score
            )
        )
    )


    # ========================================================
    # KEEP RISK CONSISTENT
    # ========================================================

    if risk == "Low":

        score = max(
            score,
            70
        )

    elif risk == "Medium":

        score = min(
            max(
                score,
                40
            ),
            69
        )

    else:

        score = min(
            score,
            39
        )


    training_records.append({

        "number_of_matches":
            matches,

        "number_of_partial_matches":
            partial,

        "number_of_mismatches":
            mismatches,

        "number_of_missing_fields":
            missing,

        "critical_mismatch":
            critical,

        "land_area_difference":
            area_difference,

        "verification_score":
            score,

        "risk":
            risk
    })


# ============================================================
# SAVE ML DATASET
# ============================================================

with open(
    "fraud_training_dataset.csv",
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "number_of_matches",
            "number_of_partial_matches",
            "number_of_mismatches",
            "number_of_missing_fields",
            "critical_mismatch",
            "land_area_difference",
            "verification_score",
            "risk"
        ]
    )

    writer.writeheader()

    writer.writerows(
        training_records
    )


# ============================================================
# SUMMARY
# ============================================================

from collections import Counter

risk_counts = Counter(
    row["risk"]
    for row in training_records
)

print()
print("=" * 60)
print("DATASET GENERATION COMPLETED")
print("=" * 60)

print(
    f"Reference land records : {REFERENCE_RECORDS}"
)

print(
    f"ML training records    : {ML_RECORDS}"
)

print()
print("Risk distribution:")

for risk in [
    "Low",
    "Medium",
    "High"
]:

    print(
        f"{risk:8} : "
        f"{risk_counts[risk]}"
    )

print()
print("Created files:")

print(
    "land_records.csv"
)

print(
    "fraud_training_dataset.csv"
)

print("=" * 60)