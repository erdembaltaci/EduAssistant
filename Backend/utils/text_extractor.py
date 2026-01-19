import io
import os
import pandas as pd
import pypdf
from docx import Document
from pptx import Presentation

def extract_text_from_file(file_bytes: bytes, filename: str) -> str:
    """
    Verilen dosya baytlarını ve ismini alıp, uzantısına göre
    içerideki metni string olarak döndürür.
    desteklenenler: .pdf, .docx, .pptx, .csv, .xlsx, .txt
    """
    ext = os.path.splitext(filename)[1].lower()
    
    try:
        if ext == '.pdf':
            return _read_pdf(file_bytes)
        elif ext == '.docx':
            return _read_docx(file_bytes)
        elif ext == '.pptx':
            return _read_pptx(file_bytes)
        elif ext == '.csv':
            return _read_csv(file_bytes)
        elif ext in ['.xlsx', '.xls']:
            return _read_excel(file_bytes)
        elif ext == '.txt':
            return file_bytes.decode('utf-8')
        else:
            return f"Hata: {ext} formatı desteklenmiyor."
    except Exception as e:
        return f"Dosya okunurken hata: {str(e)}"

# --- Okuyucu Fonksiyonlar ---

def _read_pdf(content):
    reader = pypdf.PdfReader(io.BytesIO(content))
    text = []
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted: text.append(extracted)
    return "\n".join(text)

def _read_docx(content):
    doc = Document(io.BytesIO(content))
    return "\n".join([para.text for para in doc.paragraphs])

def _read_pptx(content):
    prs = Presentation(io.BytesIO(content))
    text = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text.append(shape.text)
    return "\n".join(text)

def _read_csv(content):
    # CSV'yi metne dökerken basit bir string formatına çeviriyoruz
    df = pd.read_csv(io.BytesIO(content))
    return df.to_string(index=False)

def _read_excel(content):
    df = pd.read_excel(io.BytesIO(content))
    return df.to_string(index=False)