import os
import streamlit as st
from pypdf import PdfReader
from dotenv import load_dotenv
import google.generativeai as genai

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="AI Document Assistant",
    page_icon="📄"
)

# -----------------------------
# Load API Key
# -----------------------------
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("❌ GEMINI_API_KEY not found in .env file")
    st.stop()

# -----------------------------
# Configure Gemini
# -----------------------------
genai.configure(api_key=api_key)

model = genai.GenerativeModel(
    "gemini-3.5-flash-lite"
)

# -----------------------------
# Title
# -----------------------------
st.title("📄 AI Document Assistant")

st.write(
    "Upload a PDF document and ask questions about it."
)

# -----------------------------
# Upload PDF
# -----------------------------
uploaded_file = st.file_uploader(
    "Upload PDF",
    type=["pdf"]
)

if uploaded_file:

    reader = PdfReader(uploaded_file)

    document_text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            document_text += page_text + "\n"

    st.success("✅ PDF uploaded successfully")

    # Show Extracted Text
    st.subheader("Extracted Text")

    st.text_area(
        "Document Content",
        document_text,
        height=300
    )

    # -----------------------------
    # Generate Summary
    # -----------------------------
    st.subheader("📑 Document Summary")

    if st.button("Generate Summary"):

        try:

            summary_prompt = f"""
            Summarize the following document clearly:

            {document_text}
            """

            response = model.generate_content(
                summary_prompt
            )

            st.write(response.text)

        except Exception as e:

            if "429" in str(e):

                st.warning(
                    "⏳ Gemini quota reached. Please wait 1 minute and try again."
                )

            else:

                st.error(f"Error: {e}")

    # -----------------------------
    # Ask Questions
    # -----------------------------
    st.subheader("🤖 Ask Questions")

    question = st.text_input(
        "Enter your question"
    )

    if st.button("Get Answer"):

        if not question.strip():

            st.warning(
                "Please enter a question."
            )

        else:

            try:

                prompt = f"""
                You are an AI Document Assistant.

                Use ONLY the information provided below.

                DOCUMENT:
                {document_text}

                QUESTION:
                {question}

                ANSWER:
                """

                response = model.generate_content(
                    prompt
                )

                st.subheader("Answer")

                st.write(response.text)

            except Exception as e:

                if "429" in str(e):

                    st.warning(
                        "⏳ Gemini quota reached. Please wait 1 minute and try again."
                    )

                else:

                    st.error(f"Error: {e}")