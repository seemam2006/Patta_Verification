import streamlit as st
import os
import sys

# ============================================================
# PROJECT PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


# ============================================================
# IMPORT EXISTING MODULES
# ============================================================

from ocr_engine import extract_text_from_image
from patta_extractor import extract_patta_details
from land_verification import verify_land


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Property Buyer | Patta AI",
    page_icon="🏠",
    layout="wide"
)


# ============================================================
# CSS
# ============================================================

st.markdown(
    """
    <style>

    .stApp {
        background:
        linear-gradient(
            135deg,
            #eefbf3,
            #f8fffb
        );
    }

    .title {
        font-size: 38px;
        font-weight: 800;
        color: #14532d;
    }

    .subtitle {
        color: #64748b;
        font-size: 17px;
    }

    .card {
        background: white;
        padding: 22px;
        border-radius: 18px;
        border: 1px solid #dbeee2;
        box-shadow: 0 5px 20px rgba(0,0,0,0.06);
        margin-bottom: 20px;
    }

    .risk {
        padding: 18px;
        border-radius: 15px;
        text-align: center;
        font-size: 25px;
        font-weight: 800;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# LOGIN CHECK
# ============================================================

if not st.session_state.get("authenticated", False):

    st.warning(
        "Please login through the main Patta AI page."
    )

    st.stop()


user = st.session_state.get("user", {})


# ============================================================
# ROLE CHECK
# ============================================================

if user.get("role") != "Property Buyer":

    st.error(
        "This page is available only for Property Buyers."
    )

    st.stop()


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="title">🏠 Property Buyer Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Verify a property before purchasing'
    '</div>',
    unsafe_allow_html=True
)

st.write(
    f"Welcome, **{user.get('name', 'Buyer')}** 👋"
)


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("🏠 Buyer Menu")

menu = st.sidebar.radio(
    "Navigate",
    [
        "Property Verification",
        "About Verification"
    ]
)


# ============================================================
# ABOUT
# ============================================================

if menu == "About Verification":

    st.markdown(
        """
        <div class="card">

        ### 🔐 How Patta AI verifies a property

        **1. Upload Patta**

        Upload the Patta image/document.

        **2. OCR Extraction**

        Text is extracted from the uploaded document.

        **3. Structured Data**

        Important fields are identified:

        - Owner Name
        - Patta Number
        - Survey Number
        - Village
        - Taluk
        - District
        - Land Area

        **4. Land Verification**

        Extracted values are compared with the
        reference land-record dataset.

        **5. Fraud Risk Analysis**

        The verification features are used for
        fraud-risk prediction.

        **6. Final Result**

        The system displays:

        - Verification Score
        - Matches
        - Mismatches
        - Suspicious inconsistencies
        - Property Risk

        </div>
        """,
        unsafe_allow_html=True
    )

    st.stop()


# ============================================================
# UPLOAD SECTION
# ============================================================

st.markdown(
    '<div class="card">',
    unsafe_allow_html=True
)

st.subheader("📤 Upload Property Patta")

uploaded_file = st.file_uploader(
    "Upload any Patta document",
    type=[
        "png",
        "jpg",
        "jpeg"
    ]
)

st.markdown(
    "</div>",
    unsafe_allow_html=True
)


# ============================================================
# PROCESS DOCUMENT
# ============================================================

if uploaded_file is not None:

    st.success(
        "✅ Patta document uploaded successfully."
    )

    os.makedirs(
        os.path.join(BASE_DIR, "uploads"),
        exist_ok=True
    )

    upload_path = os.path.join(
        BASE_DIR,
        "uploads",
        "buyer_patta.png"
    )

    with open(
        upload_path,
        "wb"
    ) as file:

        file.write(
            uploaded_file.getbuffer()
        )


    # --------------------------------------------------------
    # OCR
    # --------------------------------------------------------

    st.markdown("## 🔎 Document Processing")

    try:

        with st.spinner(
            "Extracting text from Patta..."
        ):

            extracted_text = extract_text_from_image(
                upload_path
            )

        if not extracted_text:

            st.error(
                "❌ OCR could not extract text from this document."
            )

            st.stop()

        st.success(
            "✅ OCR completed successfully."
        )


    except Exception as e:

        st.error(
            f"OCR Error: {e}"
        )

        st.stop()


    # --------------------------------------------------------
    # OCR TEXT
    # --------------------------------------------------------

    with st.expander(
        "🔎 View OCR Extracted Text"
    ):

        st.text_area(
            "OCR Text",
            extracted_text,
            height=300
        )


    # --------------------------------------------------------
    # PATTA EXTRACTION
    # --------------------------------------------------------

    try:

        with st.spinner(
            "Extracting structured Patta details..."
        ):

            details = extract_patta_details(
                extracted_text
            )

        st.success(
            "✅ Patta details extracted successfully."
        )

    except Exception as e:

        st.error(
            f"Patta extraction error: {e}"
        )

        st.stop()


    # ========================================================
    # DISPLAY PATTA DETAILS
    # ========================================================

    st.markdown("## 📋 Extracted Property Details")

    col1, col2, col3 = st.columns(3)


    def display_value(value):

        if value is None:
            return "Not Found"

        value = str(value).strip()

        if not value:
            return "Not Found"

        if value.lower() in [
            "கிடைக்கவில்லை",
            "not found",
            "missing",
            "none"
        ]:

            return "Not Found"

        return value


    with col1:

        st.markdown("### 🏛️ Location")

        st.write(
            "**District:**",
            display_value(
                details.get("மாவட்டம்")
            )
        )

        st.write(
            "**Taluk:**",
            display_value(
                details.get("வட்டம்")
            )
        )

        st.write(
            "**Village:**",
            display_value(
                details.get("வருவாய் கிராமம்")
            )
        )


    with col2:

        st.markdown("### 📜 Land Details")

        st.write(
            "**Patta Number:**",
            display_value(
                details.get("பட்டா எண்")
            )
        )

        st.write(
            "**Survey Number:**",
            display_value(
                details.get("சர்வே எண்")
            )
        )

        st.write(
            "**Land Area:**",
            display_value(
                details.get("நிலப்பரப்பு")
            )
        )


    with col3:

        st.markdown("### 👤 Owner")

        st.write(
            "**Owner:**",
            display_value(
                details.get("உரிமையாளர்")
            )
        )

        st.write(
            "**Father Name:**",
            display_value(
                details.get("தந்தை பெயர்")
            )
        )

        st.write(
            "**Date:**",
            display_value(
                details.get("தேதி")
            )
        )


    # ========================================================
    # LAND VERIFICATION
    # ========================================================

    st.markdown("## 🔐 Land Verification")

    try:

        with st.spinner(
            "Comparing with reference land records..."
        ):

            verification = verify_land(
                details
            )

    except Exception as e:

        st.error(
            f"Land verification error: {e}"
        )

        st.stop()


    # ========================================================
    # RESULT
    # ========================================================

    if verification:

        score = verification.get(
            "verification_score",
            0
        )

        risk = verification.get(
            "risk",
            verification.get(
                "property_risk",
                "Unknown"
            )
        )

        status = verification.get(
            "status",
            "Unknown"
        )


        st.markdown(
            "## 📊 Verification Result"
        )


        c1, c2, c3 = st.columns(3)


        with c1:

            st.metric(
                "Verification Score",
                f"{score}/100"
            )


        with c2:

            st.metric(
                "Status",
                status
            )


        with c3:

            st.metric(
                "Property Risk",
                risk
            )


        # ====================================================
        # FIELD RESULTS
        # ====================================================

        st.markdown(
            "### 🔍 Field-Level Verification"
        )


        field_results = verification.get(
            "field_results",
            {}
        )


        if field_results:

            rows = []

            for field, result in field_results.items():

                if isinstance(result, dict):

                    rows.append(
                        {
                            "Field": field,
                            "Status": result.get(
                                "status",
                                "Unknown"
                            ),
                            "Extracted": result.get(
                                "extracted_value",
                                ""
                            ),
                            "Reference": result.get(
                                "reference_value",
                                ""
                            ),
                            "Explanation": result.get(
                                "explanation",
                                ""
                            )
                        }
                    )

                else:

                    rows.append(
                        {
                            "Field": field,
                            "Status": str(result),
                            "Extracted": "",
                            "Reference": "",
                            "Explanation": ""
                        }
                    )


            if rows:

                st.dataframe(
                    rows,
                    use_container_width=True,
                    hide_index=True
                )


        # ====================================================
        # INCONSISTENCIES
        # ====================================================

        st.markdown(
            "### 🚨 Suspicious Inconsistencies"
        )


        inconsistencies = verification.get(
            "inconsistencies",
            []
        )


        if inconsistencies:

            for item in inconsistencies:

                st.warning(
                    f"⚠️ {item}"
                )

        else:

            st.success(
                "✅ No suspicious inconsistencies detected."
            )


        # ====================================================
        # BUYER RECOMMENDATION
        # ====================================================

        st.markdown(
            "## 🏠 Buyer Recommendation"
        )


        if score >= 80 and str(risk).lower() == "low":

            st.success(
                "✅ PROPERTY DETAILS VERIFIED — "
                "Low apparent verification risk."
            )

        elif score >= 60:

            st.warning(
                "⚠️ VERIFY MORE — "
                "Some fields require additional checking."
            )

        else:

            st.error(
                "🚨 HIGH RISK — "
                "Do not proceed without further verification."
            )


        # ====================================================
        # ML FEATURES
        # ====================================================

        ml_features = verification.get(
            "ml_features",
            {}
        )


        if ml_features:

            with st.expander(
                "🤖 ML Fraud-Risk Features"
            ):

                for key, value in ml_features.items():

                    st.write(
                        f"**{key}:** {value}"
                    )