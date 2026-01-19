import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv("Backend/.env") # .env dosyasının yoluna dikkat et
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("HATA: API Key bulunamadı!")
else:
    genai.configure(api_key=api_key)
    print(f"API Key bulundu. Kullanılabilir modeller listeleniyor...\n")
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"- {m.name}")
    except Exception as e:
        print(f"HATA: {e}")