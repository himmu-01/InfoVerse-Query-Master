# utils/loaders.py

from pypdf import PdfReader
import docx

def load_pdf(file):
    reader = PdfReader(file)
    return "\n".join([page.extract_text() for page in reader.pages])

def load_docx(file):
    doc = docx.Document(file)
    return "\n".join([para.text for para in doc.paragraphs])

def load_txt(file):
    return file.read().decode("utf-8")