import google.generativeai as genai
import time
from functools import lru_cache

# --- KESİN ÇÖZÜM: ANAHTARI BURAYA YAPIŞTIR ---
# .env okumayı bıraktık, direkt buraya yazıyoruz.
# ÖRNEK: "AIzaSyD1..."
MY_SECRET_KEY = "AIzaSyA62g1nc-R748eHmOL5UrNHl77-ovmvRXM" 

class BaseAgent:
    def __init__(self, role: str, model_name: str = 'gemini-2.5-flash'):
        self.role = role
        # Anahtarı değişkenden alıyoruz, dosya okuma derdi yok.
        self.api_key = MY_SECRET_KEY.strip()
        
        # İlk ayarı yap
        genai.configure(api_key=self.api_key)
        
        try:
            self.model = genai.GenerativeModel(
                'gemini-2.5-flash',
                system_instruction=f"Sen {role} olarak görev yapan uzman bir yapay zeka asistanısın."
            )
            # Güvenlik için sadece son 5 haneyi göster
            print(f"✅ [{role}] Hazır. (Key: ...{self.api_key[-5:]})")
        except Exception as e:
            print(f"❌ Başlatma Hatası: {e}")
            self.model = None

    @lru_cache(maxsize=32)
    def generate(self, prompt: str) -> str:
        if not self.model: return "Sistem hatası."
        
        # Her istekte anahtarı tekrar tanıt
        genai.configure(api_key=self.api_key)
        
        for attempt in range(3):
            try:
                response = self.model.generate_content(prompt)
                return response.text
            except Exception as e:
                print(f"⚠️ Hata ({self.role}): {e}")
                
                # Eğer yine 'API KEY INVALID' derse, bu anahtar Google tarafında iptal edilmiştir.
                if "API_KEY_INVALID" in str(e):
                    return "KRİTİK HATA: Bu API anahtarı Google tarafından reddediliyor. Lütfen yeni bir anahtar al."
                
                time.sleep(5)
        
        return "Hata: Yanıt yok."