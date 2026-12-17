
from pypdf import PdfReader
from io import BytesIO


def extract_resume_text(pdf_bytes: bytes):

    pdf_file = BytesIO(pdf_bytes)

    reader = PdfReader(pdf_file)

    extracted_text = ""

    for page in reader.pages:

        text = page.extract_text()

        if text:
            extracted_text += text + "\n"

    extracted_text = extracted_text.strip()

    if not extracted_text:

        raise ValueError(
            "No readable text found in the PDF."
        )

    return extracted_text
