import os
import sys
from dotenv import load_dotenv

# --- DİZİN AYARLAMASI ---
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

# --- KRİTİK: İMPORTLARDAN ÖNCE .ENV YÜKLE ---
# Bu satırı en tepeye taşıdık, böylece diğer dosyalar import edildiğinde key hazır olur.
env_path = os.path.join(current_dir, ".env")
load_dotenv(env_path)

from fastapi import FastAPI, UploadFile, File, Form, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from typing import List, Dict, Any

# --- İMPORTLAR (Backend. ile başlayarak) ---
from Backend.services.gemini_service import init_gemini, generate_questions_from_gemini, generate_summary_from_gemini, get_recommendations
from Backend.utils.text_extractor import extract_text_from_file
# PDF generator servisi varsa:
try:
    from Backend.services.pdf_generator import create_quiz_pdf 
except ImportError:
    create_quiz_pdf = None

api_key = os.getenv("GOOGLE_API_KEY")

# Sistemi Başlat
init_gemini(api_key)

app = FastAPI(title="PratikAi API - MultiAgent System")

# CORS
origins = ["*"] # Sunum için herkesi kabul et
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- API ENDPOINT'LERİ ---

@app.get("/api/v1/health", tags=["General"])
def read_health():
    return {"status": "OK", "agent_system": "Active"}

@app.post("/api/v1/generate-quiz-from-text", tags=["Quiz Generation"])
def generate_quiz_from_text(
    text: str = Form(...),
    num_questions: int = Form(5),
    question_type: str = Form("çoktan seçmeli"),
    difficulty: str = Form("orta")
):
    print(f"Sınav İsteği Alındı: {text[:50]}...")
    return generate_questions_from_gemini(text, num_questions, question_type, difficulty)

@app.post("/api/v1/generate-quiz-from-file", tags=["Quiz Generation"])
async def generate_quiz_from_file(
    file: UploadFile = File(...),
    num_questions: int = Form(5),
    question_type: str = Form("çoktan seçmeli"),
    difficulty: str = Form("orta")
):
    print(f"Dosya İsteği Alındı: {file.filename}")
    file_bytes = await file.read()
    extracted_text = extract_text_from_file(file_bytes, file.filename)
    return generate_questions_from_gemini(extracted_text, num_questions, question_type, difficulty)

@app.post("/api/v1/generate-summary-from-text", tags=["Summary Generation"])
def generate_summary_from_text(text: str = Form(...)):
    print("Özet İsteği (Text) Alındı.")
    result = generate_summary_from_gemini(text)
    # Servis artık doğrudan metin döndürüyor olabilir, kontrol ediyoruz
    if isinstance(result, dict):
        return result
    # Eğer servis sadece summary text dönüyorsa recommendations'ı ayrıca alıyoruz
    recommendations = get_recommendations(text)
    return {"summary": result, "recommendations": recommendations}

@app.post("/api/v1/generate-summary-from-file", tags=["Summary Generation"])
async def generate_summary_from_file(file: UploadFile = File(...)):
    print(f"Özet İsteği (Dosya) Alındı: {file.filename}")
    file_bytes = await file.read()
    extracted_text = extract_text_from_file(file_bytes, file.filename)
    
    summary = generate_summary_from_gemini(extracted_text)
    recommendations = get_recommendations(extracted_text)
    return {"summary": summary, "recommendations": recommendations}

@app.post("/api/v1/download-quiz-pdf", tags=["PDF Generation"])
def download_quiz_pdf(quiz_data: List[Dict[str, Any]] = Body(...)):
    if create_quiz_pdf:
        pdf_path = create_quiz_pdf(quiz_data)
        return FileResponse(path=pdf_path, media_type='application/pdf', filename='PratikAi_Sinavi.pdf')
    return {"error": "PDF servisi aktif değil"}