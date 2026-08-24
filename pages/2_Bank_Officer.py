
import streamlit as st
import os
import sys
import json

# ============================================================
# PROJECT PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


# ============================================================
# IMPORT EXISTING PROJECT MODULES
# ============================================================

from ocr_engine import extract_text_from_image
from patta_extractor import extract_patta_details
from land_verification import verify_land


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="TerraVerify AI - Bank Officer",
    page_icon="🏦",
    layout="wide"
)


# ============================================================
# LOGIN CHECK
# ============================================================

user = st.session_state.get("user", {})

role = str(
    user.get("role", "")
).strip().lower()

if role != "bank officer":
    st.error(
        "This dashboard is available only for Bank Officers."
    )
    st.stop()


# ============================================================
# CSS
# ============================================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #eff6ff 0%,
        #ffffff 55%,
        #ecfdf5 100%
    );
}

.main-title {
    font-size: 36px;
    font-weight: 800;
    color: #1e3a8a;
}

.subtitle {
    color: #64748b;
    font-size: 16px;
    margin-bottom: 25px;
}

.card {
    background: rgba(255,255,255,0.96);
    padding: 22px;
    border-radius: 18px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 8px 25px rgba(15,23,42,0.08);
    margin-bottom: 18px;
}

.metric-title {
    color: #64748b;
    font-size: 14px;
}

.metric-value {
    font-size: 28px;
    font-weight: 800;
    color: #2563eb;
}

.low {
    background: #ecfdf5;
    border-left: 5px solid #10b981;
    padding: 18px;
    border-radius: 10px;
}

.medium {
    background: #fff7ed;
    border-left: 5px solid #f97316;
    padding: 18px;
    border-radius: 10px;
}

.high {
    background: #fef2f2;
    border-left: 5px solid #ef4444;
    padding: 18px;
    border-radius: 10px;
}

.section-title {
    color: #1e3a8a;
    font-size: 24px;
    font-weight: 750;
    margin-top: 20px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## 🏦 TerraVerify AI")

    st.markdown("---")

    st.markdown("### 👮 Bank Officer")

    st.write(
        f"Welcome, {user.get('name', 'Bank Officer')}"
    )

    st.markdown("---")

    st.markdown("### Navigation")

    st.write("📊 Dashboard")
    st.write("🔍 Land Verification")
    st.write("📄 Document Upload")
    st.write("🧾 OCR Results")
    st.write("🤖 Fraud Risk Analysis")
    st.write("💰 Loan Eligibility")
    st.write("📑 Verification Reports")
    st.write("🔔 Notifications")
    st.write("⚙️ Settings")

    st.markdown("---")

    if st.button(
        "🚪 Logout",
        width="stretch"
    ):

        st.session_state.clear()
        st.switch_page("app.py")


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="main-title">'
    '🏦 Bank Officer Dashboard'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'AI-Powered Land Verification and Fraud Detection'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# DASHBOARD CARDS
# ============================================================

c1, c2, c3, c4 = st.columns(4)

cards = [
    ("Total Verification Requests", "120"),
    ("Verified Properties", "86"),
    ("Pending Requests", "21"),
    ("High Risk Properties", "13")
]

for column, (title, value) in zip(
    [c1, c2, c3, c4],
    cards
):

    with column:

        st.markdown(
            f"""
            <div class="card">
                <div class="metric-title">
                    {title}
                </div>

                <div class="metric-value">
                    {value}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


# ============================================================
# LAND DOCUMENT UPLOAD
# ============================================================

st.markdown(
    '<div class="section-title">'
    '🔍 Land Verification'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="card">
    Upload a Patta document to perform:
    <b>OCR → Patta Extraction → Land Verification →
    Fraud Risk Prediction</b>
    </div>
    """,
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Upload Patta Document",
    type=[
        "png",
        "jpg",
        "jpeg"
    ]
)


# ============================================================
# PROCESS UPLOADED DOCUMENT
# ============================================================

if uploaded_file is not None:

    st.success(
        f"Uploaded: {uploaded_file.name}"
    )

    upload_dir = os.path.join(
        BASE_DIR,
        "uploads"
    )

    os.makedirs(
        upload_dir,
        exist_ok=True
    )

    file_path = os.path.join(
        upload_dir,
        uploaded_file.name
    )

    with open(
        file_path,
        "wb"
    ) as file:

        file.write(
            uploaded_file.getbuffer()
        )

    st.image(
        uploaded_file,
        caption="Uploaded Patta Document",
        width="stretch"
    )

    if st.button(
        "🚀 Start AI Verification",
        type="primary",
        width="stretch"
    ):

        # ====================================================
        # STEP 1 - OCR
        # ====================================================

        with st.spinner(
            "🔎 Running OCR..."
        ):

            try:

                ocr_result = extract_text_from_image(
                    file_path
                )

                st.session_state[
                    "ocr_result"
                ] = ocr_result

            except Exception as e:

                st.error(
                    f"OCR Error: {e}"
                )

                st.stop()


        # ====================================================
        # STEP 2 - CONVERT OCR RESULT TO TEXT
        # ====================================================

        if isinstance(
            ocr_result,
            str
        ):

            ocr_text = ocr_result

        elif isinstance(
            ocr_result,
            list
        ):

            ocr_text = "\n".join(
                str(x)
                for x in ocr_result
            )

        else:

            ocr_text = str(
                ocr_result
            )


        st.session_state[
            "ocr_text"
        ] = ocr_text


        # ====================================================
        # STEP 3 - PATTA EXTRACTION
        # ====================================================

        with st.spinner(
            "🧾 Extracting Patta details..."
        ):

            try:

                details = extract_patta_details(
                    ocr_text
                )

            except Exception as e:

                st.error(
                    f"Patta extraction error: {e}"
                )

                st.stop()


        # ====================================================
        # STEP 4 - NORMALIZE EXTRACTED DETAILS
        # ====================================================

        # Some extractor versions may return
        # dictionaries, tuples or other structures.

        if isinstance(
            details,
            dict
        ):

            patta_details = details.copy()

        else:

            st.error(
                "Patta extractor did not return a dictionary."
            )

            st.write(
                "Extractor output:"
            )

            st.write(
                details
            )

            st.stop()


        # ====================================================
        # HANDLE COMMON KEY VARIATIONS
        # ====================================================

        aliases = {

            "owner_name": [
                "owner_name",
                "owner",
                "ownerName",
                "name"
            ],

            "patta_number": [
                "patta_number",
                "patta_no",
                "pattaNumber",
                "patta"
            ],

            "survey_number": [
                "survey_number",
                "survey_no",
                "surveyNumber",
                "survey"
            ],

            "village": [
                "village",
                "revenue_village",
                "revenueVillage"
            ],

            "taluk": [
                "taluk",
                "taluk_name",
                "talukName"
            ],

            "district": [
                "district",
                "district_name",
                "districtName"
            ],

            "land_area": [
                "land_area",
                "landArea",
                "area",
                "extent",
                "land_extent"
            ]
        }


        normalized_details = {}

        for standard_key, possible_keys in aliases.items():

            value = ""

            for possible_key in possible_keys:

                if possible_key in patta_details:

                    candidate = patta_details.get(
                        possible_key
                    )

                    if candidate is not None:

                        if str(candidate).strip():

                            value = candidate
                            break

            normalized_details[
                standard_key
            ] = value


        # ====================================================
        # SAVE DETAILS
        # ====================================================

        st.session_state[
            "patta_details"
        ] = normalized_details


        # ====================================================
        # STEP 5 - LAND VERIFICATION
        # ====================================================

        with st.spinner(
            "🔍 Verifying land records..."
        ):

            try:

                verification = verify_land(
                    normalized_details
                )

                st.session_state[
                    "verification_result"
                ] = verification

            except Exception as e:

                st.error(
                    f"Land verification error: {e}"
                )

                st.stop()


        st.success(
            "✅ AI verification completed successfully!"
        )


# ============================================================
# OCR RESULTS
# ============================================================

if "ocr_text" in st.session_state:

    st.markdown(
        '<div class="section-title">'
        '🧾 OCR Extraction Results'
        '</div>',
        unsafe_allow_html=True
    )

    with st.expander(
        "View Complete OCR Text",
        expanded=True
    ):

        st.text(
            st.session_state[
                "ocr_text"
            ]
        )


# ============================================================
# PATTA DETAILS
# ============================================================

if "patta_details" in st.session_state:

    details = st.session_state[
        "patta_details"
    ]

    st.markdown(
        '<div class="section-title">'
        '📋 Extracted Patta Details'
        '</div>',
        unsafe_allow_html=True
    )

    fields = [
        ("👤 Owner Name", "owner_name"),
        ("🪪 Patta Number", "patta_number"),
        ("📍 Survey Number", "survey_number"),
        ("🏘️ Village", "village"),
        ("🏛️ Taluk", "taluk"),
        ("🗺️ District", "district"),
        ("📐 Land Area", "land_area")
    ]

    columns = st.columns(3)

    for index, (
        label,
        key
    ) in enumerate(fields):

        with columns[index % 3]:

            value = details.get(
                key,
                ""
            )

            if value is None:
                value = ""

            if not str(value).strip():

                display_value = "Not Available"

            else:

                display_value = str(
                    value
                )

            st.markdown(
                f"""
                <div class="card">
                    <div class="metric-title">
                        {label}
                    </div>

                    <b>
                        {display_value}
                    </b>
                </div>
                """,
                unsafe_allow_html=True
            )


# ============================================================
# VERIFICATION RESULT
# ============================================================

if "verification_result" in st.session_state:

    result = st.session_state[
        "verification_result"
    ]

    st.markdown(
        '<div class="section-title">'
        '🤖 AI Land Verification'
        '</div>',
        unsafe_allow_html=True
    )

    score = result.get(
        "verification_score",
        0
    )

    status = result.get(
        "status",
        "UNVERIFIED"
    )

    risk = result.get(
        "property_risk",
        "UNKNOWN"
    )


    # --------------------------------------------------------
    # SCORE CARDS
    # --------------------------------------------------------

    c1, c2, c3 = st.columns(3)

    with c1:

        st.metric(
            "Verification Score",
            f"{score} / 100"
        )

    with c2:

        st.metric(
            "Verification Status",
            status
        )

    with c3:

        st.metric(
            "Property Risk",
            risk
        )


    # --------------------------------------------------------
    # RISK BOX
    # --------------------------------------------------------

    risk_lower = str(
        risk
    ).lower()

    if risk_lower == "low":

        st.markdown(
            """
            <div class="low">
            🟢 <b>LOW RISK</b><br>
            Property appears consistent with
            the reference land records.
            </div>
            """,
            unsafe_allow_html=True
        )

    elif risk_lower == "medium":

        st.markdown(
            """
            <div class="medium">
            🟠 <b>MEDIUM RISK</b><br>
            Some inconsistencies were detected.
            Manual verification is recommended.
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            """
            <div class="high">
            🔴 <b>HIGH RISK</b><br>
            Important inconsistencies were detected.
            Detailed verification is recommended.
            </div>
            """,
            unsafe_allow_html=True
        )


    # ========================================================
    # FIELD RESULTS
    # ========================================================

    st.markdown(
        "### ✅ Field-Level Verification"
    )

    field_results = result.get(
        "field_results",
        {}
    )

    if field_results:

        rows = []

        display_names = {
            "owner_name": "Owner Name",
            "patta_number": "Patta Number",
            "survey_number": "Survey Number",
            "village": "Village",
            "taluk": "Taluk",
            "district": "District",
            "land_area": "Land Area"
        }

        for key, value in field_results.items():

            rows.append(
                {
                    "Field":
                        display_names.get(
                            key,
                            key
                        ),

                    "Status":
                        value.get(
                            "status",
                            ""
                        ),

                    "Extracted":
                        value.get(
                            "extracted",
                            ""
                        ),

                    "Reference":
                        value.get(
                            "reference",
                            ""
                        )
                }
            )

        st.dataframe(
            rows,
            width="stretch",
            hide_index=True
        )

    else:

        st.warning(
            "No field-level verification results available."
        )


    # ========================================================
    # ML FEATURES
    # ========================================================

    st.markdown(
        "### 🧠 ML Fraud Features"
    )

    features = result.get(
        "ml_features",
        {}
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            "Matches",
            features.get(
                "number_of_matches",
                0
            )
        )

    with c2:
        st.metric(
            "Partial Matches",
            features.get(
                "number_of_partial_matches",
                0
            )
        )

    with c3:
        st.metric(
            "Mismatches",
            features.get(
                "number_of_mismatches",
                0
            )
        )

    with c4:
        st.metric(
            "Missing Fields",
            features.get(
                "number_of_missing_fields",
                0
            )
        )


    # ========================================================
    # ML PREDICTION
    # ========================================================

    prediction = result.get(
        "ml_prediction",
        {}
    )

    st.markdown(
        "### 🤖 Random Forest Fraud Prediction"
    )

    predicted_risk = prediction.get(
        "risk",
        "UNKNOWN"
    )

    st.write(
        f"**Predicted Risk: {predicted_risk}**"
    )

    st.info(
        prediction.get(
            "explanation",
            "No ML explanation available."
        )
    )


    # ========================================================
    # INCONSISTENCIES
    # ========================================================

    st.markdown(
        "### ⚠️ Suspicious Inconsistencies"
    )

    inconsistencies = result.get(
        "inconsistencies",
        []
    )

    if inconsistencies:

        for item in inconsistencies:

            st.warning(
                item
            )

    else:

        st.success(
            "No suspicious inconsistencies detected."
        )


    # ========================================================
    # REFERENCE RECORD
    # ========================================================

    reference = result.get(
        "reference_record"
    )

    if reference:

        st.markdown(
            "### 🗂️ Matched Reference Land Record"
        )

        st.dataframe(
            [reference],
            width="stretch",
            hide_index=True
        )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.caption(
    "TerraVerify AI © 2026 | "
    "AI Powered Smart Land Verification System"
)
