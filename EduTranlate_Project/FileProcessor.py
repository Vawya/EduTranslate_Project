import os
from docx import Document
from pptx import Presentation
from PyPDF2 import PdfReader
import io

def extract_docx(file_obj):
    """Extracts text from a DOCX file object."""
    doc = Document(file_obj)
    # Extract text from paragraphs and tables
    text_parts = []
    for element in doc.elements:
        if hasattr(element, 'paragraphs'):
            text_parts.extend([p.text for p in element.paragraphs if p.text.strip()])
        elif hasattr(element, 'tables'):
            for table in element.tables:
                for row in table.rows:
                    text_parts.extend([cell.text for cell in row.cells if cell.text.strip()])
    return "\n\n".join(text_parts).strip()

def extract_pptx(file_obj):
    """Extracts text from a PPTX file object."""
    prs = Presentation(file_obj)
    text_runs = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                # Use slide notes as a proxy for paragraph separation for LLM
                text_runs.append(shape.text)
    return "\n\n".join(text_runs).strip()

def extract_pdf(file_obj):
    """Extracts text from a PDF file object."""
    reader = PdfReader(file_obj)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n\n"
    return text.strip()

def batch_extract_from_streamlit(uploaded_files):
    """Processes Streamlit uploaded files and returns a list of (filename, text) tuples."""
    file_data = []
    for uploaded_file in uploaded_files:
        filename = uploaded_file.name
        file_bytes = uploaded_file.read()
        file_obj = io.BytesIO(file_bytes)
        
        if filename.endswith('.docx'):
            text = extract_docx(file_obj)
        elif filename.endswith('.pptx'):
            text = extract_pptx(file_obj)
        elif filename.endswith('.pdf'):
            text = extract_pdf(file_obj)
        else:
            continue
        
        if text:
            file_data.append((filename, text))
    return file_data