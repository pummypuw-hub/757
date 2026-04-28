import logging
from typing import Dict
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFrame, QStackedWidget, QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont

from .styles import MATERIAL_STYLE
from src.database.database import init_database

from .pages.home_page import HomePage
from .pages.question_page import QuestionPage
from .pages.category_page import CategoryPage
from .pages.paper_page import PaperPage
from .pages.practice_page import PracticePage
from .pages.exam_page import ExamPage
from .pages.import_export_page import ImportExportPage
from .pages.statistics_page import StatisticsPage

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("高中数学题库管理系统")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        init_database()
        
        self.setStyleSheet(MATERIAL_STYLE)
        
        self.pages: Dict[str, QWidget] = {}
        
        self._init_ui()
        
        self.show_page("home")
    
    def _init_ui(self):
        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        sidebar = self._create_sidebar()
        main_layout.addWidget(sidebar)
        
        content_area = self._create_content_area()
        main_layout.addWidget(content_area, stretch=1)
    
    def _create_sidebar(self) -> QFrame:
        sidebar_frame = QFrame()
        sidebar_frame.setObjectName("sidebarWidget")
        sidebar_frame.setFixedWidth(220)
        
        sidebar_layout = QVBoxLayout(sidebar_frame)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)
        
        logo_label = QLabel("📐 数学题库")
        logo_label.setObjectName("logoLabel")
        logo_label.setFont(QFont("Microsoft YaHei", 16, QFont.Weight.Bold))
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setStyleSheet("""
            QLabel {
                background-color: #1976D2;
                color: white;
                padding: 20px;
            }
        """)
        sidebar_layout.addWidget(logo_label)
        
        nav_spacer = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        sidebar_layout.addItem(nav_spacer)
        
        self.nav_buttons = {}
        
        nav_items = [
            ("home", "🏠 首页", "home"),
            ("question", "📝 题目管理", "question"),
            ("category", "📂 题库分类", "category"),
            ("paper", "📄 组卷管理", "paper"),
            ("practice", "📚 练习模块", "practice"),
            ("exam", "⏱️ 模拟考试", "exam"),
            ("import_export", "📊 导入导出", "import_export"),
            ("statistics", "📈 统计分析", "statistics"),
        ]
        
        for name, text, page_key in nav_items:
            btn = QPushButton(text)
            btn.setObjectName("navButton")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, pk=page_key: self.show_page(pk))
            self.nav_buttons[name] = btn
            sidebar_layout.addWidget(btn)
        
        sidebar_layout.addStretch()
        
        return sidebar_frame
    
    def _create_content_area(self) -> QFrame:
        content_frame = QFrame()
        content_frame.setObjectName("contentWidget")
        
        content_layout = QVBoxLayout(content_frame)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        self.page_stack = QStackedWidget()
        
        self._init_pages()
        
        content_layout.addWidget(self.page_stack)
        
        return content_frame
    
    def _init_pages(self):
        self.pages["home"] = HomePage(self)
        self.page_stack.addWidget(self.pages["home"])
        
        self.pages["question"] = QuestionPage(self)
        self.page_stack.addWidget(self.pages["question"])
        
        self.pages["category"] = CategoryPage(self)
        self.page_stack.addWidget(self.pages["category"])
        
        self.pages["paper"] = PaperPage(self)
        self.page_stack.addWidget(self.pages["paper"])
        
        self.pages["practice"] = PracticePage(self)
        self.page_stack.addWidget(self.pages["practice"])
        
        self.pages["exam"] = ExamPage(self)
        self.page_stack.addWidget(self.pages["exam"])
        
        self.pages["import_export"] = ImportExportPage(self)
        self.page_stack.addWidget(self.pages["import_export"])
        
        self.pages["statistics"] = StatisticsPage(self)
        self.page_stack.addWidget(self.pages["statistics"])
    
    def show_page(self, page_name: str):
        for btn_name, btn in self.nav_buttons.items():
            if btn_name == page_name:
                btn.setChecked(True)
            else:
                btn.setChecked(False)
        
        if page_name in self.pages:
            self.page_stack.setCurrentWidget(self.pages[page_name])
            
            if hasattr(self.pages[page_name], 'refresh'):
                self.pages[page_name].refresh()
        
        logger.info(f"切换到页面: {page_name}")
    
    def closeEvent(self, event):
        from src.database.database import Database
        Database.close_connection()
        logger.info("应用程序关闭")
        event.accept()
