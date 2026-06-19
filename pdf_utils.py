import PyPDF2


def extract_text_from_pdf(pdf_file) -> str:
    """Extract all readable text from an uploaded PDF file."""
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    return "\n".join(page.extract_text() or "" for page in pdf_reader.pages)
