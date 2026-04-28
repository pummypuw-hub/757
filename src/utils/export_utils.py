from typing import List, Dict, Any, Optional
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))

from config import QUESTION_TYPES, DIFFICULTY_LEVELS
from config import EXPORTS_DIR


class PaperExporter:
    def __init__(self):
        EXPORTS_DIR.mkdir(exist_ok=True)
    
    def export_to_word(self, paper: Dict[str, Any], 
                       questions: List[Dict[str, Any]],
                       include_answer: bool = True,
                       include_analysis: bool = True) -> str:
        try:
            from docx import Document
            from docx.shared import Inches, Pt, Cm
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            from docx.enum.style import WD_STYLE_TYPE
            from docx.oxml.ns import qn
            
            doc = Document()
            
            title = doc.add_heading(paper.get('name', '试卷'), level=0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            info_paragraph = doc.add_paragraph()
            info_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            info_run = info_paragraph.add_run(
                f"总分: {paper.get('total_score', 100)}分    "
                f"时长: {paper.get('duration', 120)}分钟"
            )
            info_run.font.size = Pt(12)
            
            if paper.get('description'):
                desc_paragraph = doc.add_paragraph()
                desc_run = desc_paragraph.add_run(f"说明: {paper['description']}")
                desc_run.font.italic = True
            
            doc.add_paragraph()
            
            for i, q in enumerate(questions, 1):
                question_type = QUESTION_TYPES.get(q.get('question_type'), '')
                score = q.get('score', 10)
                
                q_paragraph = doc.add_paragraph()
                q_paragraph.style = 'List Number'
                
                q_text = f"({question_type}, {score}分) {q.get('content', '')}"
                q_run = q_paragraph.add_run(q_text)
                q_run.bold = True
                
                if q.get('options'):
                    options = q['options']
                    for j, opt in enumerate(options):
                        opt_paragraph = doc.add_paragraph()
                        opt_text = f"    {chr(65 + j)}. {opt}"
                        opt_paragraph.add_run(opt_text)
                
                doc.add_paragraph()
            
            if include_answer:
                doc.add_page_break()
                
                answer_title = doc.add_heading("参考答案", level=1)
                
                for i, q in enumerate(questions, 1):
                    ans_paragraph = doc.add_paragraph()
                    ans_paragraph.add_run(f"{i}. ").bold = True
                    ans_paragraph.add_run(q.get('answer', ''))
                    
                    if include_analysis and q.get('analysis'):
                        analysis_paragraph = doc.add_paragraph()
                        analysis_run = analysis_paragraph.add_run(f"解析: {q['analysis']}")
                        analysis_run.font.italic = True
                        analysis_run.font.size = Pt(10)
                    
                    doc.add_paragraph()
            
            file_name = f"{paper.get('name', '试卷')}.docx"
            file_path = EXPORTS_DIR / file_name
            
            counter = 1
            while file_path.exists():
                file_name = f"{paper.get('name', '试卷')}_{counter}.docx"
                file_path = EXPORTS_DIR / file_name
                counter += 1
            
            doc.save(str(file_path))
            
            return str(file_path)
            
        except ImportError:
            raise ImportError("需要安装 python-docx 库: pip install python-docx")
    
    def export_to_pdf(self, paper: Dict[str, Any],
                      questions: List[Dict[str, Any]],
                      include_answer: bool = True,
                      include_analysis: bool = True) -> str:
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import cm
            from reportlab.lib import colors
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            
            file_name = f"{paper.get('name', '试卷')}.pdf"
            file_path = EXPORTS_DIR / file_name
            
            counter = 1
            while file_path.exists():
                file_name = f"{paper.get('name', '试卷')}_{counter}.pdf"
                file_path = EXPORTS_DIR / file_name
                counter += 1
            
            doc = SimpleDocTemplate(
                str(file_path),
                pagesize=A4,
                rightMargin=2*cm,
                leftMargin=2*cm,
                topMargin=2*cm,
                bottomMargin=2*cm
            )
            
            styles = getSampleStyleSheet()
            
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Title'],
                fontSize=24,
                spaceAfter=30,
                alignment=1
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=16,
                spaceAfter=15,
                spaceBefore=20
            )
            
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontSize=12,
                leading=18,
                spaceAfter=10
            )
            
            story = []
            
            title = Paragraph(paper.get('name', '试卷'), title_style)
            story.append(title)
            
            info_text = f"总分: {paper.get('total_score', 100)}分 &nbsp;&nbsp;&nbsp;&nbsp; 时长: {paper.get('duration', 120)}分钟"
            info = Paragraph(info_text, ParagraphStyle(
                'InfoStyle',
                parent=normal_style,
                alignment=1,
                fontSize=14
            ))
            story.append(info)
            
            if paper.get('description'):
                desc = Paragraph(f"<i>说明: {paper['description']}</i>", normal_style)
                story.append(desc)
            
            story.append(Spacer(1, 20))
            
            for i, q in enumerate(questions, 1):
                question_type = QUESTION_TYPES.get(q.get('question_type'), '')
                score = q.get('score', 10)
                
                q_text = f"<b>{i}. ({question_type}, {score}分)</b> {self._escape_html(q.get('content', ''))}"
                story.append(Paragraph(q_text, normal_style))
                
                if q.get('options'):
                    for j, opt in enumerate(q['options']):
                        opt_text = f"&nbsp;&nbsp;&nbsp;&nbsp;{chr(65 + j)}. {self._escape_html(opt)}"
                        story.append(Paragraph(opt_text, normal_style))
                
                story.append(Spacer(1, 15))
            
            if include_answer:
                story.append(PageBreak())
                
                story.append(Paragraph("参考答案", heading_style))
                
                for i, q in enumerate(questions, 1):
                    ans_text = f"<b>{i}.</b> {self._escape_html(q.get('answer', ''))}"
                    story.append(Paragraph(ans_text, normal_style))
                    
                    if include_analysis and q.get('analysis'):
                        analysis_text = f"<i>解析: {self._escape_html(q['analysis'])}</i>"
                        story.append(Paragraph(analysis_text, ParagraphStyle(
                            'AnalysisStyle',
                            parent=normal_style,
                            fontSize=10,
                            textColor=colors.darkblue
                        )))
                    
                    story.append(Spacer(1, 10))
            
            doc.build(story)
            
            return str(file_path)
            
        except ImportError:
            raise ImportError("需要安装 reportlab 库: pip install reportlab")
    
    def _escape_html(self, text: str) -> str:
        if not text:
            return ""
        text = text.replace("&", "&amp;")
        text = text.replace("<", "&lt;")
        text = text.replace(">", "&gt;")
        text = text.replace("\n", "<br/>")
        return text


class QuestionExporter:
    def export_to_word(self, questions: List[Dict[str, Any]],
                       file_path: str,
                       include_answer: bool = True,
                       include_analysis: bool = True):
        try:
            from docx import Document
            from docx.shared import Pt
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            
            doc = Document()
            
            title = doc.add_heading("题目导出", level=0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            info_paragraph = doc.add_paragraph()
            info_run = info_paragraph.add_run(f"共 {len(questions)} 道题目")
            info_run.font.size = Pt(12)
            
            doc.add_paragraph()
            
            for i, q in enumerate(questions, 1):
                question_type = QUESTION_TYPES.get(q.get('question_type'), '')
                difficulty = DIFFICULTY_LEVELS.get(q.get('difficulty'), '')
                
                q_paragraph = doc.add_paragraph()
                q_paragraph.style = 'List Number'
                
                q_text = f"[{question_type} - {difficulty}] {q.get('content', '')}"
                q_run = q_paragraph.add_run(q_text)
                q_run.bold = True
                
                if q.get('options'):
                    for j, opt in enumerate(q['options']):
                        opt_paragraph = doc.add_paragraph()
                        opt_text = f"    {chr(65 + j)}. {opt}"
                        opt_paragraph.add_run(opt_text)
                
                doc.add_paragraph()
            
            if include_answer:
                doc.add_page_break()
                
                answer_title = doc.add_heading("参考答案", level=1)
                
                for i, q in enumerate(questions, 1):
                    ans_paragraph = doc.add_paragraph()
                    ans_paragraph.add_run(f"{i}. ").bold = True
                    ans_paragraph.add_run(q.get('answer', ''))
                    
                    if include_analysis and q.get('analysis'):
                        analysis_paragraph = doc.add_paragraph()
                        analysis_run = analysis_paragraph.add_run(f"解析: {q['analysis']}")
                        analysis_run.font.italic = True
                        analysis_run.font.size = Pt(10)
                    
                    doc.add_paragraph()
            
            doc.save(file_path)
            
        except ImportError:
            raise ImportError("需要安装 python-docx 库: pip install python-docx")
