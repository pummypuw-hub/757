from typing import Optional
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QGridLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from .base_page import BasePage
from src.database.question_dao import QuestionDAO
from src.database.paper_dao import PaperDAO
from src.database.practice_dao import PracticeDAO


class HomePage(BasePage):
    def __init__(self, parent=None):
        super().__init__(parent, "📊 系统概览")
        
        self.question_dao = QuestionDAO()
        self.paper_dao = PaperDAO()
        self.practice_dao = PracticeDAO()
        
        self._setup_content()
    
    def _setup_content(self):
        welcome_frame = QFrame()
        welcome_frame.setObjectName("cardWidget")
        welcome_layout = QVBoxLayout(welcome_frame)
        welcome_layout.setContentsMargins(30, 30, 30, 30)
        
        welcome_label = QLabel("欢迎使用高中数学题库管理系统")
        welcome_label.setFont(QFont("Microsoft YaHei", 20, QFont.Weight.Bold))
        welcome_label.setStyleSheet("color: #1976D2;")
        welcome_layout.addWidget(welcome_label)
        
        desc_label = QLabel(
            "本系统支持题目管理、智能组卷、在线练习、错题记录等功能，"
            "帮助教师和学生高效管理和练习高中数学题目。"
        )
        desc_label.setFont(QFont("Microsoft YaHei", 12))
        desc_label.setStyleSheet("color: #757575; margin-top: 10px;")
        desc_label.setWordWrap(True)
        welcome_layout.addWidget(desc_label)
        
        self.content_layout.addWidget(welcome_frame)
        
        stats_layout = QGridLayout()
        stats_layout.setSpacing(20)
        
        self.question_count_label = self._create_stat_card(
            "题目总数", "0", "📝", "#1976D2"
        )
        stats_layout.addWidget(self.question_count_label, 0, 0)
        
        self.paper_count_label = self._create_stat_card(
            "试卷数量", "0", "📄", "#388E3C"
        )
        stats_layout.addWidget(self.paper_count_label, 0, 1)
        
        self.practice_count_label = self._create_stat_card(
            "练习次数", "0", "📚", "#FF9800"
        )
        stats_layout.addWidget(self.practice_count_label, 0, 2)
        
        self.wrong_count_label = self._create_stat_card(
            "错题数量", "0", "❌", "#F44336"
        )
        stats_layout.addWidget(self.wrong_count_label, 0, 3)
        
        self.content_layout.addLayout(stats_layout)
        
        quick_actions_frame = QFrame()
        quick_actions_frame.setObjectName("cardWidget")
        quick_layout = QVBoxLayout(quick_actions_frame)
        
        quick_title = QLabel("快捷操作")
        quick_title.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        quick_layout.addWidget(quick_title)
        
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(15)
        
        add_question_btn = QPushButton("➕ 添加题目")
        add_question_btn.setObjectName("primaryButton")
        add_question_btn.setMinimumHeight(50)
        add_question_btn.clicked.connect(self._go_to_add_question)
        actions_layout.addWidget(add_question_btn)
        
        start_practice_btn = QPushButton("📚 开始练习")
        start_practice_btn.setObjectName("successButton")
        start_practice_btn.setMinimumHeight(50)
        start_practice_btn.clicked.connect(self._go_to_practice)
        actions_layout.addWidget(start_practice_btn)
        
        create_paper_btn = QPushButton("📄 创建试卷")
        create_paper_btn.setObjectName("secondaryButton")
        create_paper_btn.setMinimumHeight(50)
        create_paper_btn.clicked.connect(self._go_to_paper)
        actions_layout.addWidget(create_paper_btn)
        
        view_stats_btn = QPushButton("📈 查看统计")
        view_stats_btn.setObjectName("secondaryButton")
        view_stats_btn.setMinimumHeight(50)
        view_stats_btn.clicked.connect(self._go_to_statistics)
        actions_layout.addWidget(view_stats_btn)
        
        quick_layout.addLayout(actions_layout)
        
        self.content_layout.addWidget(quick_actions_frame)
        
        self.refresh()
    
    def _create_stat_card(self, label: str, value: str, 
                          icon: str, color: str) -> QFrame:
        frame = QFrame()
        frame.setObjectName("statCard")
        frame.setMinimumHeight(100)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Microsoft YaHei", 24))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)
        
        value_label = QLabel(value)
        value_label.setObjectName("statValue")
        value_label.setFont(QFont("Microsoft YaHei", 28, QFont.Weight.Bold))
        value_label.setStyleSheet(f"color: {color};")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setProperty("statValue", value)
        layout.addWidget(value_label)
        
        label_label = QLabel(label)
        label_label.setObjectName("statLabel")
        label_label.setFont(QFont("Microsoft YaHei", 12))
        label_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label_label)
        
        return frame
    
    def _update_stat_card(self, frame: QFrame, value: str):
        for child in frame.findChildren(QLabel):
            if child.property("statValue"):
                child.setText(value)
                break
    
    def refresh(self):
        try:
            question_count = self.question_dao.get_question_count()
            self._update_stat_card(self.question_count_label, str(question_count))
            
            papers = self.paper_dao.get_all_papers()
            self._update_stat_card(self.paper_count_label, str(len(papers)))
            
            stats = self.practice_dao.get_practice_statistics()
            self._update_stat_card(self.practice_count_label, str(stats['total_practices']))
            self._update_stat_card(self.wrong_count_label, str(stats['wrong_question_count']))
            
        except Exception as e:
            print(f"刷新首页数据失败: {e}")
    
    def _go_to_add_question(self):
        if self.main_window:
            self.main_window.show_page("question")
    
    def _go_to_practice(self):
        if self.main_window:
            self.main_window.show_page("practice")
    
    def _go_to_paper(self):
        if self.main_window:
            self.main_window.show_page("paper")
    
    def _go_to_statistics(self):
        if self.main_window:
            self.main_window.show_page("statistics")
