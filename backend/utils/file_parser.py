import PyPDF2
from docx import Document
import io
import logging

logger = logging.getLogger(__name__)

def parse_pdf(file_content: bytes) -> str:
    try:
        pdf_file = io.BytesIO(file_content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        logger.error(f"Error parsing PDF: {str(e)}")
        raise ValueError(f"Failed to parse PDF: {str(e)}")

def parse_docx(file_content: bytes) -> str:
    try:
        docx_file = io.BytesIO(file_content)
        doc = Document(docx_file)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text.strip()
    except Exception as e:
        logger.error(f"Error parsing DOCX: {str(e)}")
        raise ValueError(f"Failed to parse DOCX: {str(e)}")

def parse_document(file_content: bytes, filename: str) -> str:
    if filename.lower().endswith('.pdf'):
        return parse_pdf(file_content)
    elif filename.lower().endswith('.docx'):
        return parse_docx(file_content)
    else:
        raise ValueError("Unsupported file format. Please upload PDF or DOCX files.")