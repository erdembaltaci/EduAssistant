import os
import re
from typing import List, Dict, Any
from Backend.agents.manager import WorkflowManager

# --- GLOBAL DEĞİŞKENLER ---
workflow_manager = None

def init_gemini(api_key: str):
    """
    Manager sınıfını başlatır. 
    Önemli: API Key'i ortam değişkeni olarak ayarlar, böylece alt agentlar bunu kullanabilir.
    """
    global workflow_manager
    try:
        # 1. API Anahtarının Güvenliğini Sağla
        if not api_key:
            print("🛑 HATA: init_gemini çağrıldı ama api_key boş!")
            return

        # Tırnak temizliği (Her ihtimale karşı, olmasa da çalışır ama garanti olur)
        clean_key = api_key.replace('"', '').replace("'", "").strip()
        
        # 2. Ortam Değişkenini Güncelle (Agentlar buradan okuyacak)
        os.environ["GOOGLE_API_KEY"] = clean_key
        
        # 3. Yöneticiyi Başlat
        print(f"🚀 Gemini Servisi Başlatılıyor... (Key: {clean_key[:5]}...)")
        workflow_manager = WorkflowManager()
        print("✅ Multi-Agent Sistemi Hazır.")
        
    except Exception as e:
        print(f"❌ HATA: Sistem başlatılamadı: {e}")
        workflow_manager = None

# --- YARDIMCI FONKSİYONLAR ---

def parse_quiz_text(raw_text: str) -> List[Dict[str, Any]]:
    """
    Gemini API'den gelen ham metin formatındaki sınavı, yapısal bir listeye dönüştürür.
    Regex kullanarak soru, şıklar ve cevapları ayrıştırır.
    """
    questions = []
    # Gelen metni, her sorunun başlangıcını belirten desene göre böler.
    question_blocks = re.split(r'\*\*\d+\.\s+Soru:\*\*', raw_text)

    for block in question_blocks:
        if not block.strip():
            continue
        try:
            # Regex desenleri ile her bir bileşeni (soru, şıklar, cevap) yakala
            question_text = re.search(r'(.*?)\nA\)', block, re.DOTALL).group(1).strip()
            option_a = re.search(r'A\)\s(.*?)\nB\)', block, re.DOTALL).group(1).strip()
            option_b = re.search(r'B\)\s(.*?)\nC\)', block, re.DOTALL).group(1).strip()
            option_c = re.search(r'C\)\s(.*?)\nD\)', block, re.DOTALL).group(1).strip()
            option_d = re.search(r'D\)\s(.*?)\n', block, re.DOTALL).group(1).strip()
            correct_answer = re.search(r'\*\*Doğru Cevap:\s+([A-D])\*\*', block).group(1).strip()

            questions.append({
                "question": question_text,
                "options": {"A": option_a, "B": option_b, "C": option_c, "D": option_d},
                "correct_answer": correct_answer
            })
        except AttributeError:
            # Eğer API'den gelen format beklenenden farklıysa ve bir blok ayrıştırılamazsa,
            # hatayı terminale yazdır ve diğer sorularla devam et.
            print(f"Aşağıdaki blok ayrıştırılamadı:\n{block}")
            continue
    return questions

def analyze_question_types(questions: List[Dict[str, Any]]) -> str:
    """
    Üretilen soruları anahtar kelimelere göre analiz eder ve metnin kalitesi
    hakkında pedagojik bir geri bildirim oluşturur.
    """
    if not questions:
        return None

    # Bloom Taksonomisine göre basit bir sınıflandırma
    knowledge_keywords = ["nedir", "kimdir", "nerede", "ne zaman", "hangisidir", "tanımla"]
    comprehension_keywords = ["neden", "nasıl", "açıkla", "karşılaştır", "yorumla", "örnek ver"]

    knowledge_count = 0
    comprehension_count = 0

    for q_data in questions:
        question_text = q_data.get("question", "").lower()
        if any(keyword in question_text for keyword in comprehension_keywords):
            comprehension_count += 1
        elif any(keyword in question_text for keyword in knowledge_keywords):
            knowledge_count += 1
    
    total_questions = len(questions)
    if total_questions == 0:
        return None

    knowledge_percentage = (knowledge_count / total_questions) * 100
    
    if knowledge_percentage > 70:
        return f"Üretilen soruların ~%{int(knowledge_percentage)}'i bilgi düzeyindedir. Metninize neden-sonuç ilişkileri ekleyerek kavrama düzeyindeki (neden, nasıl) soruları artırabilirsiniz."
    elif knowledge_percentage < 30:
         return f"Üretilen soruların büyük çoğunluğu kavrama ve analiz düzeyindedir. Bu, öğrencilerin konuyu derinlemesine anlama yeteneğini ölçmek için harikadır."
    
    return "Üretilen sorular, hem bilgi hem de kavrama düzeyini ölçen dengeli bir dağılıma sahiptir."

# --- ANA SERVİS FONKSİYONLARI ---
# Artık iş mantığı (Business Logic) burada değil, Coordinator ve Agent'larda.
# Service katmanı sadece bir köprü görevi görüyor.

def generate_questions_from_gemini(text: str, num_questions: int, question_type: str, difficulty: str):
    if not workflow_manager:
        return {"questions": [{"error": "Sistem başlatılamadı (API Key sorunu)."}]}
    
    # Text boşsa hata döndür
    if not text:
        return {"questions": [{"error": "İşlenecek metin bulunamadı."}]}

    return workflow_manager.process_quiz_request(text, num_questions, question_type, difficulty)

def generate_summary_from_gemini(text: str) -> str:
    if not workflow_manager:
        return "Hata: Sistem henüz hazır değil."
    return workflow_manager.process_summary_request(text)["summary"]

def get_recommendations(text: str):
    if not workflow_manager: return []
    return workflow_manager.process_summary_request(text)["recommendations"]