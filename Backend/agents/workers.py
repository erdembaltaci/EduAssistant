from .base import BaseAgent

class QuizDesignerAgent(BaseAgent):
    def __init__(self):
        super().__init__(role="deneyimli bir eğitimci ve soru hazırlama uzmanı")
    
    def create_quiz(self, text: str, num: int, diff: str, q_type: str) -> str:
        # Prompt'u güçlendirdik: "KESİNLİKLE {num} adet" vurgusu eklendi.
        prompt = f"""
        GÖREV: Aşağıdaki metni kullanarak KESİNLİKLE {num} adet soru oluştur.
        
        DETAYLAR:
        - Zorluk Seviyesi: {diff}
        - Soru Tipi: {q_type}
        - Soru Sayısı: Tam olarak {num} adet olmalı. Daha az olamaz.
        
        FORMAT KURALLARI:
        1. Her soru "**Soru Numarası. Soru:**" formatıyla başlamalı. (Örn: **1. Soru:**)
        2. Seçenekler A) B) C) D) formatında alt alta olmalı.
        3. Her sorunun altında "**Doğru Cevap: Şık**" yazmalı.
        4. Sorular arasında boşluk bırak.

        Analiz Edilecek Metin:
        "{text}"
        """
        return self.generate(prompt)

class SummarizerAgent(BaseAgent):
    def __init__(self):
        super().__init__(role="metin analiz ve özetleme uzmanı")

    def summarize(self, text: str) -> str:
        prompt = f"""
        Aşağıdaki metni analiz et ve ana fikirleri kapsayan akıcı, 3-4 cümlelik bir özet çıkar.
        Metin: "{text}"
        """
        return self.generate(prompt)

class ResearcherAgent(BaseAgent):
    def __init__(self):
        super().__init__(role="akademik araştırmacı ve kaynak bulucu")

    def find_keywords(self, text: str) -> str:
        prompt = f"""
        Metindeki en önemli 3 akademik anahtar kelimeyi virgülle ayırarak ver. Sadece kelimeleri yaz.
        Metin: "{text}"
        """
        return self.generate(prompt)

class PedagogueAgent(BaseAgent):
    def __init__(self):
        super().__init__(role="eğitim teknolojileri ve ölçme değerlendirme uzmanı")

    def analyze_quality(self, questions_text: str) -> str:
        prompt = f"""
        Aşağıdaki sınav sorularını Bloom taksonomisine göre analiz et.
        Öğretmene bu soruları nasıl geliştirebileceğine dair 1 tane kısa ve somut öneri ver.
        
        Sorular: "{questions_text}"
        """
        return self.generate(prompt)