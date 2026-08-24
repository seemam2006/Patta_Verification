
import os
import streamlit as st

from ocr_engine import extract_text_from_image
from patta_extractor import extract_patta_details
from land_verification import verify_land


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="TerraVerify AI",
    page_icon="🌾",
    layout="wide"
)


# ============================================================
# HEADER
# ============================================================

st.title("🌾 பட்டா AI")

st.subheader(
    "தமிழ்நாடு பட்டா ஆவண தகவல் பிரித்தெடுப்பு மற்றும் நில சரிபார்ப்பு"
)

# Logged-in user
if "authenticated" in st.session_state and st.session_state.authenticated:

    user = st.session_state.get("user", {})

    st.info(
        f"👤 Logged in as {user.get('name', 'User')} | "
        f"Role: {user.get('role', 'Unknown')}"
    )


st.write(
    "எந்த பட்டா ஆவணத்தையும் பதிவேற்றவும். "
    "OCR மூலம் தகவல்கள் பிரித்தெடுக்கப்பட்டு, "
    "reference land records மற்றும் AI fraud model மூலம் "
    "சரிபார்க்கப்படும்."
)


# ============================================================
# UPLOAD
# ============================================================

uploaded_file = st.file_uploader(
    "📤 பட்டா ஆவணத்தை பதிவேற்றவும்",
    type=["png", "jpg", "jpeg"],
    key="patta_upload"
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


    # ========================================================
    # OCR
    # ========================================================

    with st.spinner(
        "🔍 OCR மூலம் ஆவணம் படிக்கப்படுகிறது..."
    ):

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
    # OCR RESULT
    # --------------------------------------------------------

    st.markdown("## 🔎 OCR Extraction")

    with st.expander(
        "🔎 OCR பெறப்பட்ட உரையை பார்க்க",
        expanded=True
    ):

        st.text(
            extracted_text
        )


    # ========================================================
    # PATTA EXTRACTION
    # ========================================================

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
        "🔎 Reference land records மற்றும் ML model மூலம் சரிபார்க்கப்படுகிறது..."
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
    # READ VERIFICATION RESULT
    # ========================================================

    status = verification.get(
        "status",
        "UNKNOWN"
    )


    score = verification.get(
        "verification_score",
        0
    )


    # IMPORTANT:
    # ML result is inside verification["ml_prediction"]

    ml_prediction = verification.get(
        "ml_prediction",
        {}
    )


    risk = ml_prediction.get(
        "risk",
        "UNKNOWN"
    )


    explanation = ml_prediction.get(
        "explanation",
        "No explanation available."
    )


    # ========================================================
    # VERIFICATION SUMMARY
    # ========================================================

    st.markdown(
        "### 📊 Verification Summary"
    )


    c1, c2, c3 = st.columns(3)


    with c1:

        st.metric(
            "Verification Score",
            f"{score}/100"
        )


    with c2:

        st.metric(
            "Verification Status",
            status
        )


    with c3:

        if str(risk).upper() == "LOW":

            st.success(
                f"🟢 ML Fraud Risk: {risk}"
            )

        elif str(risk).upper() == "MEDIUM":

            st.warning(
                f"🟠 ML Fraud Risk: {risk}"
            )

        elif str(risk).upper() == "HIGH":

            st.error(
                f"🔴 ML Fraud Risk: {risk}"
            )

        else:

            st.warning(
                "⚠️ ML Fraud Risk: UNKNOWN"
            )


    # ========================================================
    # AI FRAUD PREDICTION
    # ========================================================

    st.markdown(
        "## 🤖 AI Fraud Risk Prediction"
    )


    risk_upper = str(
        risk
    ).upper()


    if risk_upper == "LOW":

        st.success(
            "🟢 LOW RISK"
        )

    elif risk_upper == "MEDIUM":

        st.warning(
            "🟠 MEDIUM RISK"
        )

    elif risk_upper == "HIGH":

        st.error(
            "🔴 HIGH RISK"
        )

    else:

        st.warning(
            "⚠️ Risk could not be determined."
        )


    st.info(
        f"**AI Explanation:** {explanation}"
    )


    # ========================================================
    # FIELD LEVEL VERIFICATION
    # ========================================================

    st.markdown(
        "## 🔍 Field-Level Verification"
    )


    # IMPORTANT:
    # Your land_verification.py uses "field_results",
    # not "fields".

    verification_fields = verification.get(
        "field_results",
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

            explanation_field = result.get(
                "explanation",
                ""
            )


            display_name = field_name.replace(
                "_",
                " "
            ).title()


            if field_status == "MATCH":

                st.success(
                    f"✅ {display_name} — MATCH"
                )

            elif field_status == "PARTIAL_MATCH":

                st.warning(
                    f"🟡 {display_name} — PARTIAL MATCH"
                )

            elif field_status == "MISMATCH":

                st.error(
                    f"❌ {display_name} — MISMATCH"
                )

            else:

                st.warning(
                    f"⚠️ {display_name} — {field_status}"
                )


            with st.expander(
                f"View {display_name} details"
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
                    explanation_field
                )


    else:

        st.warning(
            "No field-level verification results available."
        )


    # ========================================================
    # REFERENCE RECORD
    # ========================================================

    reference_record = verification.get(
        "reference_record"
    )


    if reference_record:

        st.markdown(
            "## 📚 Reference Land Record"
        )

        st.json(
            reference_record
        )


    # ========================================================
    # SUSPICIOUS INCONSISTENCIES
    # ========================================================

    st.markdown(
        "## 🚨 Suspicious Inconsistencies"
    )


    inconsistencies = verification.get(
        "inconsistencies",
        []
    )


    if inconsistencies:

        for item in inconsistencies:

            st.error(
                f"⚠️ {item}"
            )

    else:

        st.success(
            "✅ No suspicious inconsistencies detected."
        )


    # ========================================================
    # ML FEATURES
    # ========================================================

    st.markdown(
        "## 🤖 ML Fraud Features"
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
    # ML MODEL INFORMATION
    # ========================================================

    st.markdown(
        "## 🧠 ML Model Result"
    )


    if risk_upper == "LOW":

        st.success(
            "🟢 The trained Random Forest model classified this property as LOW risk."
        )

    elif risk_upper == "MEDIUM":

        st.warning(
            "🟠 The trained Random Forest model classified this property as MEDIUM risk."
        )

    elif risk_upper == "HIGH":

        st.error(
            "🔴 The trained Random Forest model classified this property as HIGH risk."
        )

    else:

        st.info(
            "The ML model could not produce a valid risk classification."
        )


    # ========================================================
    # FINAL DECISION
    # ========================================================

    st.markdown("---")

    st.markdown(
        "## 🏦 AI Verification Decision"
    )


    if risk_upper == "LOW" and score >= 80:

        st.success(
            "🟢 PROPERTY APPEARS SAFE — "
            "Eligible for further verification/loan processing."
        )

    elif risk_upper == "MEDIUM" or score >= 50:

        st.warning(
            "🟠 MANUAL VERIFICATION REQUIRED — "
            "Some inconsistencies or incomplete information were detected."
        )

    elif risk_upper == "HIGH":

        st.error(
            "🔴 HIGH RISK PROPERTY — "
            "Detailed manual verification is required before approval."
        )

    else:

        st.warning(
            "⚠️ VERIFICATION INCOMPLETE — "
            "Additional document verification is required."
        )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.caption(
    "TerraVerify AI © 2026 | "
    "AI Powered Smart Land Verification System"
)

