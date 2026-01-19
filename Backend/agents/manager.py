from typing import Dict, Any, List
import re
from .workers import QuizDesignerAgent, SummarizerAgent, ResearcherAgent, PedagogueAgent

class WorkflowManager:
    def __init__(self):
        # İşçileri işe alıyoruz
        self.quiz_agent = QuizDesignerAgent()
        self.summary_agent = SummarizerAgent()
        self.researcher_agent = ResearcherAgent()
        self.pedagogue_agent = PedagogueAgent()

    def process_quiz_request(self, text: str, num: int, q_type: str, diff: str) -> Dict[str, Any]:
        # 1. Adım: Sınav Oluşturma (QuizDesigner)
        raw_quiz = self.quiz_agent.create_quiz(text, num, diff, q_type)
        
        parsed_questions = []
        feedback = None
        recommendations = []

        # 2. Adım: Soruları Parse Et (Burası business logic olduğu için Manager'da kalabilir)
        if q_type == "çoktan seçmeli":
            parsed_questions = self._parse_quiz_text(raw_quiz)
            
            # 3. Adım: Paralel Görev - Analiz Yap (Pedagogue)
            # Sadece sorular başarıyla parse edildiyse analiz et
            if parsed_questions:
                feedback = self.pedagogue_agent.analyze_quality(raw_quiz)
        else:
            parsed_questions = [{"raw_text": raw_quiz}]

        # 4. Adım: Tavsiye Oluştur (Researcher)
        keywords_text = self.researcher_agent.find_keywords(text)
        recommendations = self._create_links(keywords_text)

        return {
            "questions": parsed_questions,
            "recommendations": recommendations,
            "feedback": feedback
        }

    def process_summary_request(self, text: str) -> Dict[str, Any]:
        # 1. Özetle
        summary = self.summary_agent.summarize(text)
        # 2. Kaynak Bul
        keywords = self.researcher_agent.find_keywords(text)
        recs = self._create_links(keywords)
        
        return {"summary": summary, "recommendations": recs}

    def _create_links(self, keywords_comma_sep: str) -> List[Dict[str, str]]:
        if not keywords_comma_sep: return []
        keywords = [k.strip() for k in keywords_comma_sep.split(',') if k.strip()]
        links = []
        for kw in keywords:
            encoded = re.sub(r'\s+', '+', kw)
            links.append({"title": f"'{kw}' - Google", "url": f"https://www.google.com/search?q={encoded}"})
            links.append({"title": f"'{kw}' - YouTube", "url": f"https://www.youtube.com/results?search_query={encoded}"})
        return links

    def _parse_quiz_text(self, raw_text: str) -> List[Dict[str, Any]]:
        # Mevcut regex parsing mantığını buraya taşıyoruz
        questions = []
        question_blocks = re.split(r'\*\*\d+\.\s+Soru:\*\*', raw_text)
        for block in question_blocks:
            if not block.strip(): continue
            try:
                q_text = re.search(r'(.*?)\nA\)', block, re.DOTALL).group(1).strip()
                op_a = re.search(r'A\)\s(.*?)\nB\)', block, re.DOTALL).group(1).strip()
                op_b = re.search(r'B\)\s(.*?)\nC\)', block, re.DOTALL).group(1).strip()
                op_c = re.search(r'C\)\s(.*?)\nD\)', block, re.DOTALL).group(1).strip()
                op_d = re.search(r'D\)\s(.*?)\n', block, re.DOTALL).group(1).strip()
                ans = re.search(r'\*\*Doğru Cevap:\s+([A-D])\*\*', block).group(1).strip()
                questions.append({
                    "question": q_text,
                    "options": {"A": op_a, "B": op_b, "C": op_c, "D": op_d},
                    "correct_answer": ans
                })
            except AttributeError: continue
        
        if not questions: # Fallback
             return [{"error": "Yapay zeka çıktısı parse edilemedi, lütfen tekrar deneyin.", "raw": raw_text}]
        return questions