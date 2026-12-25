
import streamlit as st
import pandas as pd

from PIL import Image
from io import BytesIO

from detector import detect_sensitive_information
from processor import (
    process_image,
    process_pdf,
    highlight_image,
    redact_image
)
from risk_engine import calculate_risk


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="PrivyAI 2.0",
    page_icon="🛡️",
    layout="wide"
)


# ---------------------------------
# CUSTOM DESIGN
# ---------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0b1120;
    color: white;
}

.main-title {
    font-size: 42px;
    font-weight: bold;
    color: #60a5fa;
}

.subtitle {
    color: #94a3b8;
    font-size: 16px;
}

div[data-testid="stMetric"] {
    background: #172554;
    padding: 18px;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------
# HEADER
# ---------------------------------

st.markdown(
    '<div class="main-title">🛡️ PrivyAI 2.0</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Advanced AI-Powered Digital Privacy Guardian'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ---------------------------------
# SIDEBAR
# ---------------------------------

st.sidebar.title("🛡️ PrivyAI")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Privacy Scanner",
        "About Project"
    ]
)

st.sidebar.divider()

st.sidebar.success(
    "AI Privacy Protection System"
)

st.sidebar.caption(
    "Version 2.0 | Python + AI + OCR"
)


# ---------------------------------
# DASHBOARD
# ---------------------------------

if menu == "Dashboard":

    st.header("Welcome to PrivyAI")

    st.write(
        "Scan your digital content, identify "
        "sensitive information and protect your "
        "privacy before sharing."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "AI Detection",
        "Enabled"
    )

    c2.metric(
        "OCR Engine",
        "Active"
    )

    c3.metric(
        "Privacy Scanner",
        "Ready"
    )

    st.divider()

    st.subheader("Platform Capabilities")

    col1, col2 = st.columns(2)

    with col1:

        st.info(
            "📄 Document Scanning\n\n"
            "Upload screenshots, images and PDFs."
        )

        st.info(
            "🧠 AI Detection\n\n"
            "Identify names, emails, phone numbers "
            "and other supported patterns."
        )

    with col2:

        st.info(
            "👤 Face Detection\n\n"
            "Find potential face regions."
        )

        st.info(
            "🔒 Smart Redaction\n\n"
            "Hide selected detected regions."
        )


# ---------------------------------
# PRIVACY SCANNER
# ---------------------------------

elif menu == "Privacy Scanner":

    st.header("📤 Privacy Scanner")

    st.write(
        "Upload an image or PDF to start privacy analysis."
    )

    uploaded_file = st.file_uploader(
        "Choose your file",
        type=["png", "jpg", "jpeg", "pdf"]
    )

    if uploaded_file:

        file_bytes = uploaded_file.getvalue()

        if len(file_bytes) > 15 * 1024 * 1024:

            st.error(
                "File exceeds the 15 MB prototype limit."
            )

        else:

            filename = uploaded_file.name.lower()

            if filename.endswith(".pdf"):

                pages = process_pdf(file_bytes)

            else:

                image = Image.open(
                    BytesIO(file_bytes)
                ).convert("RGB")

                pages = [image]

            if not pages:

                st.error("No pages found in the file.")

            else:

                st.success("File uploaded successfully!")

                # -------------------------
                # AI SCANNING
                # -------------------------

                all_results = []
                page_results = []

                with st.spinner(
                    "AI is scanning your document..."
                ):

                    for page in pages:

                        results = process_image(page)

                        page_results.append(results)

                        all_results.extend(results)

                # -------------------------
                # RISK ASSESSMENT
                # -------------------------

                report = calculate_risk(
                    all_results
                )

                st.divider()

                st.subheader(
                    "📊 Privacy Risk Assessment"
                )

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "Risk Score",
                    f"{report['score']}/100"
                )

                c2.metric(
                    "Risk Level",
                    report["level"]
                )

                c3.metric(
                    "Detected Items",
                    report["total"]
                )

                st.progress(
                    report["score"] / 100
                )

                if report["level"] == "High":

                    st.error(
                        "High detected privacy risk. "
                        "Review sensitive information."
                    )

                elif report["level"] == "Medium":

                    st.warning(
                        "Medium detected privacy risk."
                    )

                else:

                    st.success(
                        "Low detected privacy risk."
                    )

                # -------------------------
                # CATEGORY REPORT
                # -------------------------

                st.divider()

                st.subheader(
                    "🔍 Detection Report"
                )

                if all_results:

                    df = pd.DataFrame([
                        {
                            "Category": item["category"],
                            "Detected Information": item["text"],
                            "Risk": item["risk"],
                            "Confidence": (
                                f"{item['confidence']:.0%}"
                            )
                        }
                        for item in all_results
                    ])

                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.subheader(
                        "Category Statistics"
                    )

                    category_df = pd.DataFrame(
                        list(
                            report["category_counts"].items()
                        ),
                        columns=[
                            "Category",
                            "Count"
                        ]
                    )

                    st.bar_chart(
                        category_df.set_index("Category")
                    )

                else:

                    st.info(
                        "No supported sensitive information detected."
                    )

                # -------------------------
                # RECOMMENDATIONS
                # -------------------------

                st.divider()

                st.subheader(
                    "💡 Privacy Recommendations"
                )

                for recommendation in report[
                    "recommendations"
                ]:

                    st.write("• " + recommendation)

                # -------------------------
                # HIGHLIGHTED PREVIEW
                # -------------------------

                st.divider()

                st.subheader(
                    "🖼️ Detected Information Preview"
                )

                for index, page in enumerate(pages):

                    highlighted = highlight_image(
                        page,
                        page_results[index]
                    )

                    st.image(
                        highlighted,
                        caption=f"Scanned Page {index + 1}",
                        use_container_width=True
                    )

                # -------------------------
                # SELECTIVE REDACTION
                # -------------------------

                st.divider()

                st.subheader(
                    "🔐 Smart Redaction"
                )

                categories = sorted(
                    set(
                        item["category"]
                        for item in all_results
                    )
                )

                if categories:

                    selected = st.multiselect(
                        "Select categories to redact",
                        options=categories,
                        default=categories
                    )

                    st.caption(
                        "Only detected regions belonging "
                        "to the selected categories will "
                        "be covered."
                    )

                    if st.button(
                        "Generate Protected File",
                        type="primary"
                    ):

                        if not selected:

                            st.warning(
                                "Select at least one category."
                            )

                        else:

                            protected_pages = []

                            for index, page in enumerate(pages):

                                protected = redact_image(
                                    page,
                                    page_results[index],
                                    selected
                                )

                                protected_pages.append(
                                    protected
                                )

                            st.success(
                                "Protected document generated!"
                            )

                            for index, page in enumerate(
                                protected_pages
                            ):

                                st.image(
                                    page,
                                    caption=(
                                        f"Protected Page {index + 1}"
                                    ),
                                    use_container_width=True
                                )

                            # Create downloadable file
                            buffer = BytesIO()

                            if filename.endswith(".pdf"):

                                protected_pages[0].save(
                                    buffer,
                                    format="PDF",
                                    save_all=True,
                                    append_images=(
                                        protected_pages[1:]
                                    )
                                )

                                output_name = (
                                    "PrivyAI_Protected.pdf"
                                )

                                mime = "application/pdf"

                            else:

                                protected_pages[0].save(
                                    buffer,
                                    format="PNG"
                                )

                                output_name = (
                                    "PrivyAI_Protected.png"
                                )

                                mime = "image/png"

                            buffer.seek(0)

                            st.download_button(
                                "⬇️ Download Protected File",
                                data=buffer.getvalue(),
                                file_name=output_name,
                                mime=mime
                            )

                else:

                    st.info(
                        "No redaction categories available."
                    )


# ---------------------------------
# ABOUT PROJECT
# ---------------------------------

elif menu == "About Project":

    st.header("About PrivyAI")

    st.write("""
    PrivyAI is an AI-powered Digital Privacy Guardian
    designed to detect potentially sensitive personal
    information in images, screenshots and PDF documents.

    It combines OCR, NLP, computer vision and pattern
    recognition to identify privacy risks.

    Users can review detected regions and selectively
    redact information before sharing their content.
    """)

    st.subheader("Technologies")

    st.write("""
    - Python
    - Streamlit
    - Tesseract OCR
    - spaCy NLP
    - OpenCV
    - Pillow
    - PyMuPDF
    - Pandas
    - NumPy
    """)

    st.subheader("Project Innovation")

    st.success(
        "Combining text detection, face detection, "
        "QR-code detection and user-controlled "
        "redaction in a single privacy platform."
    )


# ---------------------------------
# FOOTER
# ---------------------------------

st.divider()

st.caption(
    "PrivyAI 2.0 | AI-Powered Digital Privacy Guardian"
)

st.caption(
    "Prototype: Automated detection may miss sensitive "
    "information. Always manually review protected files."
)
