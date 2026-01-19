import re
import time # Time kütüphanesini en tepeye eklemeyi unutma
from typing import Dict, Any, List
from .workers import QuizDesignerAgent, SummarizerAgent, ResearcherAgent, PedagogueAgent

class Coordinator:
    def __init__(self):
        self.quiz_agent = QuizDesignerAgent()
        self.summary_agent = SummarizerAgent()
        self.researcher_agent = ResearcherAgent()
        self.pedagogue_agent = PedagogueAgent()

    def run_quiz_workflow(self, text: str, num: int, q_type: str, diff: str) -> Dict[str, Any]:
        """Sınav oluşturma sürecini yönetir (Kota Dostu Versiyon)."""
        
        # 1. Soru Hazırlat (En önemli adım, önce bu çalışsın)
        raw_quiz = self.quiz_agent.create_quiz(text, num, diff, q_type)
        
        # --- KOTA KORUMASI: 3 SANİYE BEKLE ---
        # Google'ın 'Dakikada 5 istek' limitini aşmamak için fren yapıyoruz.
        time.sleep(3) 
        
        # 2. Soruları Parse Et (Bu işlem API kullanmaz, beklemesine gerek yok)
        parsed_questions = self._parse_quiz_text(raw_quiz)
        
        # 3. Analiz Et (Pedagog)
        # Eğer soru oluşmadıysa pedagoga gitme (Boşuna kota harcama)
        if parsed_questions:
            feedback = self.pedagogue_agent.analyze_quality(raw_quiz)
        else:
            feedback = "Soru oluşturulamadığı için analiz yapılamadı."

        # --- KOTA KORUMASI: 3 SANİYE DAHA BEKLE ---
        time.sleep(3)

        # 4. Kaynak Öner (Araştırmacı)
        keywords = self.researcher_agent.find_keywords(text)
        recommendations = self._create_links(keywords)

        return {
            "questions": parsed_questions,
            "feedback": feedback,
            "recommendations": recommendations
        }

    def run_summary_workflow(self, text: str) -> Dict[str, Any]:
        """Özetleme sürecini yönetir."""
        summary = self.summary_agent.summarize(text)
        keywords = self.researcher_agent.find_keywords(text)
        recs = self._create_links(keywords)
        return {"summary": summary, "recommendations": recs}

    def _create_links(self, keywords_comma_sep: str) -> List[Dict[str, str]]:
        if not keywords_comma_sep: return []
        keywords = [k.strip() for k in keywords_comma_sep.split(',') if k.strip()]
        links = []
        for kw in keywords[:3]: # Max 3 kelime al
            encoded = re.sub(r'\s+', '+', kw)
            links.append({"title": f"{kw} (Google)", "url": f"https://www.google.com/search?q={encoded}"})
        return links

    def _parse_quiz_text(self, raw_text: str) -> List[Dict[str, Any]]:
        questions = []
        
        # --- DÜZELTME BAŞLANGICI ---
        # Regex'i çok daha esnek hale getiriyoruz.
        # Hem "**1. Soru:**" hem "1. Soru:" hem de sadece "1." formatını yakalar.
        
        # 1. Bloğu Temizle: İlk sorudan öncesini at
        start_index = raw_text.find("1. Soru")
        if start_index == -1: 
             start_index = raw_text.find("**1. Soru")  
        if start_index != -1:
            raw_text = raw_text[start_index:]

        # 2. Soruları Böl (Daha affedici regex)
        # Açıklama: Satır başı veya yeni satır, opsiyonel yıldız, sayı, nokta, 'Soru' kelimesi
        question_blocks = re.split(r'(?:\n|^)(?:\*\*)?\d+\.\s+Soru(?::|\s|(?:\*\*:)?)', raw_text)
        
        for block in question_blocks:
            if not block.strip() or len(block) < 20: continue # Çok kısa veya boş blokları atla
            
            try:
                # Soru Metnini Al (A şıkkına kadar olan kısım)
                # Hem "A)" hem "a)" hem "**A)**" formatını destekle
                q_text_m = re.split(r'(?:\n|^)\s*(?:[A-a])\)', block)
                q_text = q_text_m[0].strip() if q_text_m else "Soru metni bulunamadı."
                # Yıldızları ve gereksiz karakterleri temizle
                q_text = q_text.replace('*', '').strip()

                # Şıkları Yakala
                options = {}
                for opt in ['A', 'B', 'C', 'D']:
                    # Regex: Satır başı, A, parantez, içerik
                    # (?=...) kısmı bir sonraki şıkka kadar al demek
                    pattern = fr'(?:\n|^)\s*{opt}\)(.*?)(?=(?:\n|$)\s*[B-E]\)|(?:\n|$)\s*Cevap|(?:\n|$)\s*Doğru)'
                    opt_match = re.search(pattern, block, re.DOTALL | re.IGNORECASE)
                    
                    if opt_match:
                        opt_val = opt_match.group(1).strip()
                        options[opt] = opt_val
                    else:
                        # Eğer regex yakalayamazsa basit split dene
                        if f"{opt})" in block:
                             parts = block.split(f"{opt})")
                             if len(parts) > 1:
                                 # Kabaca bir sonraki satıra kadar al
                                 options[opt] = parts[1].split('\n')[0].strip()

                # Doğru Cevabı Yakala
                # Hem "Cevap: A" hem "Doğru Cevap: A" hem "**Cevap:** A"
                ans_match = re.search(r'(?:Cevap|Doğru Cevap|Yanıt)\s*:?\s*(?:\*\*)?\s*([A-Da-d])', block, re.IGNORECASE)
                ans = ans_match.group(1).upper().strip() if ans_match else "A"

                # Eğer en az 2 şık varsa geçerli say
                if len(options) >= 2:
                    questions.append({
                        "question": q_text, 
                        "options": options, 
                        "correct_answer": ans
                    })
            except Exception as e:
                print(f"Parse hatası (blok): {e}")
                continue
        
        # --- HATA TOLERANSI ---
        if not questions:
             # Eğer parse edemezsek, en azından ham metni gösterelim ki boş dönmesin
             return [{
                 "question": "Yapay zeka yanıtı ayrıştırılamadı. Ham metin: " + raw_text[:200] + "...", 
                 "options": {"A": "Hata", "B": "Tekrar Dene"}, 
                 "correct_answer": "A"
             }]
             
        return questions