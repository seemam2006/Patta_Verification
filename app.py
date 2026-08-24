import os
import streamlit as st

from ocr_engine import extract_text_from_image
from patta_extractor import extract_patta_details
from land_verification import verify_land


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Patta AI",
    page_icon="🌾",
    layout="wide"
)


# ============================================================
# HEADER
# ============================================================

st.title("🌾 டெர்ராவெரிஃபை AI")

st.subheader(
    "தமிழ்நாடு பட்டா ஆவண தகவல் பிரித்தெடுப்பு மற்றும் நில சரிபார்ப்பு"
)

st.write(
    "எந்த பட்டா ஆவணத்தையும் பதிவேற்றவும். "
    "OCR மூலம் தகவல்கள் பிரித்தெடுக்கப்பட்டு, "
    "reference land records உடன் சரிபார்க்கப்படும்."
)


# ============================================================
# UPLOAD
# ============================================================

uploaded_file = st.file_uploader(
    "📤 பட்டா ஆவணத்தை பதிவேற்றவும்",
    type=["png", "jpg", "jpeg"]
)


# ============================================================
# PROCESS DOCUMENT
# ============================================================

if uploaded_file is not None:

    os.makedirs("uploads", exist_ok=True)

    file_path = os.path.join(
        "uploads",
        uploaded_file.name
    )

    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    st.success("✅ ஆவணம் பதிவேற்றப்பட்டது")

    # --------------------------------------------------------
    # OCR
    # --------------------------------------------------------

    with st.spinner("🔍 OCR மூலம் ஆவணம் படிக்கப்படுகிறது..."):

        try:

            extracted_text = extract_text_from_image(
                file_path
            )

        except Exception as e:

            st.error(
                f"OCR Error: {e}"
            )

            st.stop()


    # --------------------------------------------------------
    # SHOW OCR
    # --------------------------------------------------------

    with st.expander(
        "🔎 OCR பெறப்பட்ட உரையை பார்க்க"
    ):

        st.text(
            extracted_text
        )


    # --------------------------------------------------------
    # PATTA EXTRACTION
    # --------------------------------------------------------

    with st.spinner(
        "📋 பட்டா தகவல்கள் பிரித்தெடுக்கப்படுகின்றன..."
    ):

        try:

            details = extract_patta_details(
                extracted_text
            )

        except Exception as e:

            st.error(
                f"Patta extraction error: {e}"
            )

            st.stop()


    st.success(
        "✅ தகவல்கள் வெற்றிகரமாக பிரித்தெடுக்கப்பட்டன!"
    )


    # ========================================================
    # PATTA DETAILS
    # ========================================================

    st.markdown(
        "## 📋 பட்டா விவரங்கள்"
    )


    col1, col2 = st.columns(2)


    # --------------------------------------------------------
    # LAND DETAILS
    # --------------------------------------------------------

    with col1:

        st.markdown(
            "### 🏛️ நில விவரங்கள்"
        )

        st.write(
            "**மாவட்டம்:**",
            details.get(
                "மாவட்டம்",
                "கிடைக்கவில்லை"
            )
        )

        st.write(
            "**வட்டம்:**",
            details.get(
                "வட்டம்",
                "கிடைக்கவில்லை"
            )
        )

        st.write(
            "**வருவாய் கிராமம்:**",
            details.get(
                "வருவாய் கிராமம்",
                "கிடைக்கவில்லை"
            )
        )

        st.write(
            "**பட்டா எண்:**",
            details.get(
                "பட்டா எண்",
                "கிடைக்கவில்லை"
            )
        )

        st.write(
            "**சர்வே எண்:**",
            details.get(
                "சர்வே எண்",
                "கிடைக்கவில்லை"
            )
        )

        st.write(
            "**நிலப்பரப்பு:**",
            details.get(
                "நிலப்பரப்பு",
                "கிடைக்கவில்லை"
            )
        )

        st.write(
            "**தேதி:**",
            details.get(
                "தேதி",
                "கிடைக்கவில்லை"
            )
        )


    # --------------------------------------------------------
    # OWNER DETAILS
    # --------------------------------------------------------

    with col2:

        st.markdown(
            "### 👤 உரிமையாளர் விவரங்கள்"
        )

        st.write(
            "**உரிமையாளர்:**",
            details.get(
                "உரிமையாளர்",
                "கிடைக்கவில்லை"
            )
        )

        st.write(
            "**தந்தை பெயர்:**",
            details.get(
                "தந்தை பெயர்",
                "கிடைக்கவில்லை"
            )
        )

        st.write(
            "**பாலினம்:**",
            details.get(
                "பாலினம்",
                "கிடைக்கவில்லை"
            )
        )


    # ========================================================
    # LAND VERIFICATION
    # ========================================================

    st.markdown("---")

    st.markdown(
        "## 🔐 AI Land Verification"
    )

    with st.spinner(
        "🔎 Reference land records உடன் சரிபார்க்கப்படுகிறது..."
    ):

        try:

            verification = verify_land(
                details
            )

        except Exception as e:

            st.error(
                f"Verification Error: {e}"
            )

            st.stop()


    # ========================================================
    # VERIFICATION SUMMARY
    # ========================================================

    status = verification.get(
        "status",
        "UNKNOWN"
    )

    score = verification.get(
        "verification_score",
        0
    )

    risk = verification.get(
        "risk",
        "HIGH"
    )


    # --------------------------------------------------------
    # SCORE / STATUS / RISK
    # --------------------------------------------------------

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


    # ========================================================
    # FIELD VERIFICATION
    # ========================================================

    st.markdown(
        "### 🔍 Field-Level Verification"
    )

    verification_fields = verification.get(
        "fields",
        {}
    )


    if verification_fields:

        for field_name, result in verification_fields.items():

            field_status = result.get(
                "status",
                "UNKNOWN"
            )

            extracted = result.get(
                "extracted",
                ""
            )

            reference = result.get(
                "reference",
                ""
            )

            explanation = result.get(
                "explanation",
                ""
            )


            if field_status == "MATCH":

                st.success(
                    f"✅ {field_name} — MATCH"
                )

            elif field_status == "PARTIAL_MATCH":

                st.warning(
                    f"🟡 {field_name} — PARTIAL MATCH"
                )

            elif field_status == "MISMATCH":

                st.error(
                    f"❌ {field_name} — MISMATCH"
                )

            else:

                st.warning(
                    f"⚠️ {field_name} — {field_status}"
                )


            with st.expander(
                f"View {field_name} details"
            ):

                st.write(
                    "**Extracted:**",
                    extracted
                )

                st.write(
                    "**Reference:**",
                    reference
                )

                st.write(
                    "**Explanation:**",
                    explanation
                )


    # ========================================================
    # SUSPICIOUS INCONSISTENCIES
    # ========================================================

    st.markdown(
        "### 🚨 Suspicious Inconsistencies"
    )

    inconsistencies = verification.get(
        "inconsistencies",
        []
    )


    if inconsistencies:

        for item in inconsistencies:

            st.error(
                item
            )

    else:

        st.success(
            "✅ No suspicious inconsistencies detected."
        )


    # ========================================================
    # ML FEATURES
    # ========================================================

    st.markdown(
        "### 🤖 ML-Ready Fraud Features"
    )

    ml_features = verification.get(
        "ml_features",
        {}
    )


    if ml_features:

        st.json(
            ml_features
        )


    # ========================================================
    # FINAL MESSAGE
    # ========================================================

    st.markdown("---")

    if risk == "LOW":

        st.success(
            "🟢 இந்த நில பதிவு குறைந்த அபாயம் கொண்டதாக உள்ளது."
        )

    elif risk == "MEDIUM":

        st.warning(
            "🟡 இந்த நில பதிவில் சில முரண்பாடுகள் உள்ளன. "
            "மேலும் சரிபார்ப்பு தேவை."
        )

    else:

        st.error(
            "🔴 இந்த நில பதிவு அதிக அபாயம் கொண்டதாக உள்ளது. "
            "முக்கியமான முரண்பாடுகள் கண்டறியப்பட்டுள்ளன."
        )