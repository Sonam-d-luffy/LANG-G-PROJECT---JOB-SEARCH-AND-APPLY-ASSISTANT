import fitz
from docx import Document
import os

def extract_resume_text(file_path):
    if not os.path.exists(file_path):
        raise FileExistsError("Resume file not found")
    extension = os.path.splitext(file_path)[1].lower()
    text = ""
    
    if extension==".pdf":
        doc = fitz.open(file_path)
        for page in doc:
            text+=page.get_text() + "\n"
        doc.close()
    elif extension== ".docx":
        doc = Document(file_path)
        for paragraph in doc.paragraphs:
            text+=paragraph.text + "\n"
        for table in doc.tables:
            for row in table.rows:
                text+=" ".join(cell.text for cell in row.cells)+ "\n"
    else:
        raise ValueError("Only PDF and DOCX files are supported")
    return text.strip()