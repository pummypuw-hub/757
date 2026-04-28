from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineSettings
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from config import LATEX_TEMPLATE


class LatexWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self._setup_ui()
        
        self._current_content = ""
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.web_view = QWebEngineView()
        self.web_view.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        
        settings = self.web_view.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        
        self.web_view.setHtml(self._get_empty_html())
        
        layout.addWidget(self.web_view)
    
    def _get_empty_html(self) -> str:
        return LATEX_TEMPLATE.format(content="""
        <div style="text-align: center; color: #9E9E9E; margin-top: 50px;">
            <p style="font-size: 18px;">暂无内容</p>
            <p style="font-size: 14px;">选择题目后在此处查看详情</p>
        </div>
        """)
    
    def set_content(self, html_content: str):
        self._current_content = html_content
        full_html = LATEX_TEMPLATE.format(content=html_content)
        self.web_view.setHtml(full_html)
    
    def clear(self):
        self._current_content = ""
        self.web_view.setHtml(self._get_empty_html())
    
    def set_question(self, question_data: dict, show_answer: bool = True, show_analysis: bool = True):
        from config import QUESTION_TYPES, DIFFICULTY_LEVELS
        
        html = f"""
        <div style="font-family: 'Microsoft YaHei', sans-serif; padding: 15px;">
            <div style="background-color: #FAFAFA; padding: 10px; border-radius: 5px; margin-bottom: 15px;">
                <span style="color: #1976D2; font-weight: bold;">
                    {QUESTION_TYPES.get(question_data.get('question_type'), '未知题型')}
                </span>
                <span style="margin-left: 20px; color: #757575;">
                    难度: {DIFFICULTY_LEVELS.get(question_data.get('difficulty'), '未知')}
                </span>
            </div>
            
            <div style="font-size: 16px; line-height: 1.8; margin-bottom: 20px;">
                {question_data.get('content', '')}
            </div>
        """
        
        if question_data.get('options'):
            html += "<div style='background-color: #FFF8E1; padding: 15px; border-radius: 5px; margin-bottom: 20px;'>"
            html += "<p style='font-weight: bold; margin-top: 0;'>选项:</p>"
            for i, option in enumerate(question_data['options']):
                label = chr(65 + i)
                html += f"<p style='margin: 8px 0;'><strong>{label}.</strong> {option}</p>"
            html += "</div>"
        
        if show_answer and question_data.get('answer'):
            html += f"""
            <div style='background-color: #E8F5E9; padding: 15px; border-radius: 5px; margin-bottom: 20px;'>
                <p style='font-weight: bold; color: #388E3C; margin-top: 0;'>参考答案:</p>
                <div style='font-size: 16px; line-height: 1.8;'>
                    {question_data['answer']}
                </div>
            </div>
            """
        
        if show_analysis and question_data.get('analysis'):
            html += f"""
            <div style='background-color: #FFF3E0; padding: 15px; border-radius: 5px;'>
                <p style='font-weight: bold; color: #FF9800; margin-top: 0;'>题目解析:</p>
                <div style='font-size: 16px; line-height: 1.8;'>
                    {question_data['analysis']}
                </div>
            </div>
            """
        
        html += "</div>"
        
        self.set_content(html)
