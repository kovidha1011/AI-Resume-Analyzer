
import pymupdf
from docx import Document
from io import BytesIO


def extract_resume_text(uploaded_file):

    file_name = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()

    # Extract text from PDF
    if file_name.endswith(".pdf"):

        pdf = pymupdf.open(
            stream=file_bytes,
            filetype="pdf"
        )

        try:
            text = ""

            for page in pdf:
                text += page.get_text() + "\n"

            return text

        finally:
            pdf.close()

    # Extract text from DOCX
    elif file_name.endswith(".docx"):

        document = Document(BytesIO(file_bytes))

        text = ""

        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"

        return text

    else:
        return ""

