import re


NOT_FOUND = "கிடைக்கவில்லை"


def clean(value):

    if not value:
        return NOT_FOUND

    value = value.strip()

    value = re.sub(
        r"^[\s:：|.,;]+",
        "",
        value
    )

    value = re.sub(
        r"[\s|]+$",
        "",
        value
    )

    return value.strip()


def normalize(text):

    replacements = {

        "மாவட்டம்‌": "மாவட்டம்",
        "வட்டம்‌": "வட்டம்",
        "வருவாய்‌": "வருவாய்",
        "பட்டா எண்‌": "பட்டா எண்",
        "உரிமையாளர்கள்‌": "உரிமையாளர்கள்",
        "உரிமையாளர்‌": "உரிமையாளர்",
        "தந்தை பெயர்‌": "தந்தை பெயர்",
        "பாலினம்‌": "பாலினம்",
        "சர்வே எண்‌": "சர்வே எண்",
        "நிலப்பரப்பு‌": "நிலப்பரப்பு",
        "தேதி‌": "தேதி",

        # Common OCR errors
        "கயம்பு": "சுயம்பு",
        "கயம்பு(எ": "சுயம்பு(எ",
        "கயம்பு(லிங்கராஜ்": "சுயம்பு லிங்கராஜ்",

    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text


# ---------------------------------------------------------
# DISTRICT
# ---------------------------------------------------------

def extract_district(text):

    lines = text.splitlines()

    for line in lines:

        if "மாவட்டம்" not in line:
            continue

        match = re.search(
            r"மாவட்டம்\s*[:：|]?\s*(.*?)(?=\s*வட்டம்|\s*$)",
            line
        )

        if match:

            value = clean(
                match.group(1)
            )

            value = re.sub(
                r"^[|॥\[\]0-9.\s]+",
                "",
                value
            )

            if value:
                return value

    return NOT_FOUND


# ---------------------------------------------------------
# TALUK
# ---------------------------------------------------------

def extract_taluk(text):

    lines = text.splitlines()

    for line in lines:

        if "வட்டம்" not in line:
            continue

        match = re.search(
            r"வட்டம்\s*[:：|]?\s*(.*?)(?=\s*வருவாய்|\s*பட்டா|\s*$)",
            line
        )

        if match:

            value = clean(
                match.group(1)
            )

            value = re.sub(
                r"^[|॥\[\]0-9.\s]+",
                "",
                value
            )

            if value:
                return value

    return NOT_FOUND


# ---------------------------------------------------------
# VILLAGE
# ---------------------------------------------------------

def extract_village(text):

    lines = text.splitlines()

    for line in lines:

        if "வருவாய்" not in line:
            continue

        match = re.search(
            r"வருவாய்\s*(?:கிராமம்|ராமம்)\s*[:：|]?\s*(.*?)(?=\s*பட்டா|\s*$)",
            line
        )

        if match:

            value = clean(
                match.group(1)
            )

            value = re.sub(
                r"^[|॥\[\]0-9.\s]+",
                "",
                value
            )

            if value:
                return value

    return NOT_FOUND


# ---------------------------------------------------------
# PATTA NUMBER
# ---------------------------------------------------------

def extract_patta_number(text):

    patterns = [

        r"பட்டா\s*எண்\s*[:：|]?\s*([0-9]{1,10})",

        r"பட்டா\s*எண்\s*[:：|]?\s*[^\d]{0,5}([0-9]{1,10})",

    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text
        )

        if match:

            return match.group(1)

    return NOT_FOUND


# ---------------------------------------------------------
# OWNER + FATHER
# ---------------------------------------------------------

def extract_owner_and_father(text):

    lines = text.splitlines()

    owner = NOT_FOUND
    father = NOT_FOUND

    for i, line in enumerate(lines):

        if (
            "உரிமையாளர்கள்" in line
            or "உரிமையாளர்" in line
        ):

            search_area = " ".join(
                lines[i:i + 4]
            )

            search_area = re.sub(
                r"உரிமையாளர்கள்?\s*(பெயர்)?\s*[:：]?",
                "",
                search_area
            )

            search_area = re.sub(
                r"^[0-9]+\s*[\.,]\s*",
                "",
                search_area
            )

            # Father relationship
            father_match = re.search(
                r"மகன்\s*\.?\s*([^\[\]|]+)",
                search_area
            )

            if father_match:

                father = clean(
                    father_match.group(1)
                )

                father = re.split(
                    r"\[|\]|சர்வே|நிலப்பரப்பு|தேதி",
                    father
                )[0]

                father = father.strip()

                father = father.replace(
                    "கயம்பு",
                    "சுயம்பு"
                )

            # Owner
            owner_part = re.split(
                r"\s+மகன்\s*\.?\s*",
                search_area
            )[0]

            owner_part = re.split(
                r"\s+மகள்\s*\.?\s*",
                owner_part
            )[0]

            owner_part = clean(
                owner_part
            )

            # Remove OCR numbering
            owner_part = re.sub(
                r"^[0-9]+\s*[\.,]\s*",
                "",
                owner_part
            )

            if len(owner_part) >= 3:
                owner = owner_part

            break

    return owner, father


# ---------------------------------------------------------
# GENDER
# ---------------------------------------------------------

def extract_gender(text):

    match = re.search(
        r"பாலினம்\s*[:：]?\s*([^\n]+)",
        text
    )

    if match:

        value = clean(
            match.group(1)
        )

        if value != NOT_FOUND:
            return value

    if "பெண்" in text:
        return "பெண்"

    if "ஆண்" in text:
        return "ஆண்"

    return NOT_FOUND


# ---------------------------------------------------------
# SURVEY NUMBER
# ---------------------------------------------------------

def extract_survey_number(text):

    # First look specifically near survey words
    patterns = [

        r"(?:சர்வே\s*எண்|சர்வே|புல\s*எண்)\s*[:：]?\s*([0-9]{1,6}\s*/\s*[0-9]{1,8})",

        r"\b([0-9]{1,6}\s*/\s*[0-9]{1,8})\b",

    ]

    for pattern in patterns:

        matches = re.findall(
            pattern,
            text
        )

        for value in matches:

            value = re.sub(
                r"\s+",
                "",
                value
            )

            # Don't mistake dates
            if re.fullmatch(
                r"\d{1,2}/\d{1,2}",
                value
            ):
                continue

            return value

    return NOT_FOUND


# ---------------------------------------------------------
# LAND AREA
# ---------------------------------------------------------

def extract_land_area(text):

    patterns = [

        r"நிலப்பரப்பு\s*[:：]?\s*([^\n]+)",

        r"நிலப்பரப்பு\s+([^\n]+)",

        r"பரப்பு\s*[:：]?\s*([^\n]+)",

    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text
        )

        if match:

            value = clean(
                match.group(1)
            )

            if (
                value != NOT_FOUND
                and len(value) < 100
            ):
                return value

    return NOT_FOUND


# ---------------------------------------------------------
# DATE
# ---------------------------------------------------------

def extract_date(text):

    # Only valid dates
    pattern = (
        r"\b"
        r"(0?[1-9]|[12][0-9]|3[01])"
        r"[-/.]"
        r"(0?[1-9]|1[0-2])"
        r"[-/.]"
        r"(20[0-9]{2})"
        r"\b"
    )

    matches = re.findall(
        pattern,
        text
    )

    for day, month, year in matches:

        return (
            f"{int(day):02d}-"
            f"{int(month):02d}-"
            f"{year}"
        )

    return NOT_FOUND


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def extract_patta_details(text):

    if not text:
        return {
            "மாவட்டம்": NOT_FOUND,
            "வட்டம்": NOT_FOUND,
            "வருவாய் கிராமம்": NOT_FOUND,
            "பட்டா எண்": NOT_FOUND,
            "உரிமையாளர்": NOT_FOUND,
            "தந்தை பெயர்": NOT_FOUND,
            "பாலினம்": NOT_FOUND,
            "சர்வே எண்": NOT_FOUND,
            "நிலப்பரப்பு": NOT_FOUND,
            "தேதி": NOT_FOUND,
        }

    text = normalize(text)

    owner, father = extract_owner_and_father(
        text
    )

    return {

        "மாவட்டம்":
            extract_district(text),

        "வட்டம்":
            extract_taluk(text),

        "வருவாய் கிராமம்":
            extract_village(text),

        "பட்டா எண்":
            extract_patta_number(text),

        "உரிமையாளர்":
            owner,

        "தந்தை பெயர்":
            father,

        "பாலினம்":
            extract_gender(text),

        "சர்வே எண்":
            extract_survey_number(text),

        "நிலப்பரப்பு":
            extract_land_area(text),

        "தேதி":
            extract_date(text),
    }