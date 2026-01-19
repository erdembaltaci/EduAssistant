from fpdf import FPDF
import os

class QuizPDF(FPDF):
    def header(self):
        # Başlık Fontu
        self.set_font('ArialData', 'B', 16)
        self.cell(0, 10, 'PratikAi - Ozel Sinav', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('ArialData', 'I', 8)
        self.cell(0, 10, f'Sayfa {self.page_no()}', 0, 0, 'C')

def create_quiz_pdf(quiz_data, filename="PratikAi_Sinavi.pdf"):
    pdf = QuizPDF()
    
    # --- FONT AYARLARI (Windows için Arial - Türkçe Destekli) ---
    font_path = r'C:\Windows\Fonts\arial.ttf'
    font_family = 'ArialData'
    
    if os.path.exists(font_path):
        pdf.add_font('ArialData', '', font_path, uni=True)
        pdf.add_font('ArialData', 'B', r'C:\Windows\Fonts\arialbd.ttf', uni=True)
        pdf.add_font('ArialData', 'I', r'C:\Windows\Fonts\ariali.ttf', uni=True)
    else:
        pdf.set_font("Helvetica", size=11)
        font_family = "Helvetica"

    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Veri kontrolü
    if isinstance(quiz_data, list):
        questions = quiz_data
    else:
        questions = quiz_data.get("questions", [])

    # --- SORULARI GENİŞ, SEÇENEKLERİ HİZALI YAZDIRMA ---
    for idx, item in enumerate(questions, 1):
        # 1. SORU METNİ
        # Soru bloğunda sayfanın en solundan başla
        pdf.set_left_margin(10)
        pdf.set_x(10)

        q_text = item.get("question", "Soru metni yok")
        
        pdf.set_font(font_family, 'B', 12)
        # Soruyu yazdır
        pdf.multi_cell(190, 8, f"{idx}. {q_text}")
        pdf.ln(1) # Soru ile şıklar arasında minik boşluk
        
        # 2. SEÇENEKLER (Bu kısım kaymayı önler)
        options = item.get("options", {})
        pdf.set_font(font_family, '', 11)
        
        # Seçenekler loop'u
        for key, value in options.items():
            # KRİTİK DÜZELTME: Her şıkkı yazdırmadan önce imleci 20 birim içeri zorla taşıyoruz.
            pdf.set_x(20) 
            
            # Şık metnini hazırla
            opt_text = f"{key}) {str(value).strip()}"
            
            # Şıkkı yazdır (Genişlik 170 çünkü 20 birim içerden başladık)
            pdf.multi_cell(170, 7, opt_text)
            
            # Her şıktan sonra bir şey yapmaya gerek yok, multi_cell alt satıra geçer.
        
        pdf.ln(5) # Bir sonraki soruya geçmeden önce boşluk bırak

    # --- CEVAP ANAHTARI ---
    pdf.add_page()
    pdf.set_left_margin(10)
    pdf.set_x(10)
    
    pdf.set_font(font_family, 'B', 14)
    pdf.cell(0, 10, 'CEVAP ANAHTARI', 0, 1, 'C')
    pdf.ln(5)
    
    pdf.set_font(font_family, '', 12)
    col_width = 40
    
    # Cevapları tablo nizamında dizelim
    for idx, item in enumerate(questions, 1):
        answer = item.get("correct_answer", "-")
        pdf.cell(col_width, 10, f"{idx}. {answer}", 1, 0, 'C')
        
        # Her 4 cevapta bir alt satıra geç
        if idx % 4 == 0:
            pdf.ln()

    # Kaydetme işlemi
    output_path = os.path.abspath(filename)
    try:
        pdf.output(output_path)
    except OSError:
        import random
        output_path = os.path.abspath(f"PratikAi_Sinavi_{random.randint(1,1000)}.pdf")
        pdf.output(output_path)
        
    return output_path