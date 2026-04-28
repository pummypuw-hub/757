from typing import Optional, List, Dict, Any
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QTextEdit,
    QGroupBox, QFormLayout, QSpinBox, QCheckBox,
    QScrollArea, QFrame, QGridLayout, QSplitter
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from .base_page import BasePage
from src.database.question_dao import QuestionDAO
from src.database.paper_dao import PaperDAO
from src.database.practice_dao import PracticeDAO
from config import QUESTION_TYPES, DIFFICULTY_LEVELS, KNOWLEDGE_POINTS, GRADES


class StatisticsPage(BasePage):
    def __init__(self, parent=None):
        super().__init__(parent, "📈 统计分析")
        
        self.question_dao = QuestionDAO()
        self.paper_dao = PaperDAO()
        self.practice_dao = PracticeDAO()
        
        self._setup_content()
    
    def _setup_content(self):
        tabs = QWidget()
        tabs_layout = QVBoxLayout(tabs)
        
        overview_group = QGroupBox("📊 系统概览")
        overview_layout = QGridLayout(overview_group)
        
        self.question_stat = self._create_stat_card(
            "题目总数", "0", "📝", "#1976D2"
        )
        overview_layout.addWidget(self.question_stat, 0, 0)
        
        self.paper_stat = self._create_stat_card(
            "试卷数量", "0", "📄", "#388E3C"
        )
        overview_layout.addWidget(self.paper_stat, 0, 1)
        
        self.practice_stat = self._create_stat_card(
            "练习次数", "0", "📚", "#FF9800"
        )
        overview_layout.addWidget(self.practice_stat, 0, 2)
        
        self.accuracy_stat = self._create_stat_card(
            "正确率", "0%", "✅", "#9C27B0"
        )
        overview_layout.addWidget(self.accuracy_stat, 0, 3)
        
        tabs_layout.addWidget(overview_group)
        
        question_stats_group = QGroupBox("📝 题目统计")
        question_stats_layout = QVBoxLayout(question_stats_group)
        
        type_group = QGroupBox("按题型分布")
        type_layout = QVBoxLayout(type_group)
        
        self.type_stats_label = QLabel("加载中...")
        self.type_stats_label.setStyleSheet("font-size: 14px; padding: 10px;")
        type_layout.addWidget(self.type_stats_label)
        
        question_stats_layout.addWidget(type_group)
        
        difficulty_group = QGroupBox("按难度分布")
        difficulty_layout = QVBoxLayout(difficulty_group)
        
        self.difficulty_stats_label = QLabel("加载中...")
        self.difficulty_stats_label.setStyleSheet("font-size: 14px; padding: 10px;")
        difficulty_layout.addWidget(self.difficulty_stats_label)
        
        question_stats_layout.addWidget(difficulty_group)
        
        knowledge_group = QGroupBox("按知识点分布")
        knowledge_layout = QVBoxLayout(knowledge_group)
        
        self.knowledge_stats_label = QLabel("加载中...")
        self.knowledge_stats_label.setStyleSheet("font-size: 14px; padding: 10px;")
        knowledge_layout.addWidget(self.knowledge_stats_label)
        
        question_stats_layout.addWidget(knowledge_group)
        
        grade_group = QGroupBox("按年级分布")
        grade_layout = QVBoxLayout(grade_group)
        
        self.grade_stats_label = QLabel("加载中...")
        self.grade_stats_label.setStyleSheet("font-size: 14px; padding: 10px;")
        grade_layout.addWidget(self.grade_stats_label)
        
        question_stats_layout.addWidget(grade_group)
        
        tabs_layout.addWidget(question_stats_group)
        
        practice_stats_group = QGroupBox("📚 练习统计")
        practice_stats_layout = QVBoxLayout(practice_stats_group)
        
        self.practice_details_label = QLabel("加载中...")
        self.practice_details_label.setStyleSheet("font-size: 14px; padding: 10px; line-height: 1.8;")
        practice_stats_layout.addWidget(self.practice_details_label)
        
        tabs_layout.addWidget(practice_stats_group)
        
        refresh_btn = QPushButton("🔄 刷新统计数据")
        refresh_btn.setObjectName("primaryButton")
        refresh_btn.setMinimumHeight(40)
        refresh_btn.clicked.connect(self.refresh)
        tabs_layout.addWidget(refresh_btn)
        
        tabs_layout.addStretch()
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(tabs)
        
        self.content_layout.addWidget(scroll)
        
        self.refresh()
    
    def _create_stat_card(self, label: str, value: str, icon: str, color: str) -> QFrame:
        frame = QFrame()
        frame.setObjectName("statCard")
        frame.setMinimumHeight(100)
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: #FFFFFF;
                border: 2px solid {color};
                border-radius: 8px;
            }}
        """)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Microsoft YaHei", 20))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)
        
        value_label = QLabel(value)
        value_label.setObjectName("statValue")
        value_label.setFont(QFont("Microsoft YaHei", 24, QFont.Weight.Bold))
        value_label.setStyleSheet(f"color: {color};")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(value_label)
        
        label_label = QLabel(label)
        label_label.setObjectName("statLabel")
        label_label.setFont(QFont("Microsoft YaHei", 12))
        label_label.setStyleSheet("color: #757575;")
        label_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label_label)
        
        return frame
    
    def _update_stat_card(self, frame: QFrame, value: str):
        for child in frame.findChildren(QLabel):
            if child.objectName() == "statValue":
                child.setText(value)
                break
    
    def refresh(self):
        try:
            question_count = self.question_dao.get_question_count()
            self._update_stat_card(self.question_stat, str(question_count))
            
            papers = self.paper_dao.get_all_papers()
            self._update_stat_card(self.paper_stat, str(len(papers)))
            
            stats = self.practice_dao.get_practice_statistics()
            self._update_stat_card(self.practice_stat, str(stats['total_practices']))
            self._update_stat_card(self.accuracy_stat, f"{stats['accuracy'] * 100:.1f}%")
            
            self._load_type_stats()
            self._load_difficulty_stats()
            self._load_knowledge_stats()
            self._load_grade_stats()
            self._load_practice_details(stats)
            
        except Exception as e:
            print(f"刷新统计数据失败: {e}")
    
    def _load_type_stats(self):
        type_counts = {}
        all_questions = self.question_dao.get_all_questions()
        
        for q in all_questions:
            q_type = q['question_type']
            type_counts[q_type] = type_counts.get(q_type, 0) + 1
        
        total = len(all_questions)
        
        html = "<table style='width: 100%; border-collapse: collapse;'>"
        html += "<tr style='background-color: #F5F5F5;'><th style='padding: 10px; text-align: left;'>题型</th><th style='padding: 10px; text-align: center;'>数量</th><th style='padding: 10px; text-align: center;'>占比</th></tr>"
        
        for key, name in QUESTION_TYPES.items():
            count = type_counts.get(key, 0)
            percentage = count / total * 100 if total > 0 else 0
            html += f"<tr><td style='padding: 8px; border-bottom: 1px solid #E0E0E0;'>{name}</td><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; text-align: center;'>{count}</td><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; text-align: center;'>{percentage:.1f}%</td></tr>"
        
        html += f"<tr style='font-weight: bold;'><td style='padding: 8px;'>总计</td><td style='padding: 8px; text-align: center;'>{total}</td><td style='padding: 8px; text-align: center;'>100%</td></tr>"
        html += "</table>"
        
        self.type_stats_label.setText(html)
        self.type_stats_label.setTextFormat(Qt.TextFormat.RichText)
    
    def _load_difficulty_stats(self):
        diff_counts = {}
        all_questions = self.question_dao.get_all_questions()
        
        for q in all_questions:
            diff = q['difficulty']
            diff_counts[diff] = diff_counts.get(diff, 0) + 1
        
        total = len(all_questions)
        
        html = "<table style='width: 100%; border-collapse: collapse;'>"
        html += "<tr style='background-color: #F5F5F5;'><th style='padding: 10px; text-align: left;'>难度</th><th style='padding: 10px; text-align: center;'>数量</th><th style='padding: 10px; text-align: center;'>占比</th></tr>"
        
        colors = {
            'easy': '#4CAF50',
            'medium': '#FF9800',
            'hard': '#F44336'
        }
        
        for key, name in DIFFICULTY_LEVELS.items():
            count = diff_counts.get(key, 0)
            percentage = count / total * 100 if total > 0 else 0
            color = colors.get(key, '#757575')
            html += f"<tr><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; color: {color};'>{name}</td><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; text-align: center;'>{count}</td><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; text-align: center;'>{percentage:.1f}%</td></tr>"
        
        html += f"<tr style='font-weight: bold;'><td style='padding: 8px;'>总计</td><td style='padding: 8px; text-align: center;'>{total}</td><td style='padding: 8px; text-align: center;'>100%</td></tr>"
        html += "</table>"
        
        self.difficulty_stats_label.setText(html)
        self.difficulty_stats_label.setTextFormat(Qt.TextFormat.RichText)
    
    def _load_knowledge_stats(self):
        knowledge_counts = {}
        all_questions = self.question_dao.get_all_questions()
        
        for q in all_questions:
            kp = q['knowledge_point']
            if kp:
                knowledge_counts[kp] = knowledge_counts.get(kp, 0) + 1
        
        total = len(all_questions)
        
        html = "<table style='width: 100%; border-collapse: collapse;'>"
        html += "<tr style='background-color: #F5F5F5;'><th style='padding: 10px; text-align: left;'>知识点</th><th style='padding: 10px; text-align: center;'>数量</th><th style='padding: 10px; text-align: center;'>占比</th></tr>"
        
        for key, name in KNOWLEDGE_POINTS.items():
            count = knowledge_counts.get(key, 0)
            percentage = count / total * 100 if total > 0 else 0
            html += f"<tr><td style='padding: 8px; border-bottom: 1px solid #E0E0E0;'>{name}</td><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; text-align: center;'>{count}</td><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; text-align: center;'>{percentage:.1f}%</td></tr>"
        
        uncategorized = total - sum(knowledge_counts.values())
        if uncategorized > 0:
            percentage = uncategorized / total * 100 if total > 0 else 0
            html += f"<tr><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; color: #757575;'>未分类</td><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; text-align: center;'>{uncategorized}</td><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; text-align: center;'>{percentage:.1f}%</td></tr>"
        
        html += f"<tr style='font-weight: bold;'><td style='padding: 8px;'>总计</td><td style='padding: 8px; text-align: center;'>{total}</td><td style='padding: 8px; text-align: center;'>100%</td></tr>"
        html += "</table>"
        
        self.knowledge_stats_label.setText(html)
        self.knowledge_stats_label.setTextFormat(Qt.TextFormat.RichText)
    
    def _load_grade_stats(self):
        grade_counts = {}
        all_questions = self.question_dao.get_all_questions()
        
        for q in all_questions:
            grade = q['grade']
            if grade:
                grade_counts[grade] = grade_counts.get(grade, 0) + 1
        
        total = len(all_questions)
        
        html = "<table style='width: 100%; border-collapse: collapse;'>"
        html += "<tr style='background-color: #F5F5F5;'><th style='padding: 10px; text-align: left;'>年级</th><th style='padding: 10px; text-align: center;'>数量</th><th style='padding: 10px; text-align: center;'>占比</th></tr>"
        
        for key, name in GRADES.items():
            count = grade_counts.get(key, 0)
            percentage = count / total * 100 if total > 0 else 0
            html += f"<tr><td style='padding: 8px; border-bottom: 1px solid #E0E0E0;'>{name}</td><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; text-align: center;'>{count}</td><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; text-align: center;'>{percentage:.1f}%</td></tr>"
        
        uncategorized = total - sum(grade_counts.values())
        if uncategorized > 0:
            percentage = uncategorized / total * 100 if total > 0 else 0
            html += f"<tr><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; color: #757575;'>未指定</td><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; text-align: center;'>{uncategorized}</td><td style='padding: 8px; border-bottom: 1px solid #E0E0E0; text-align: center;'>{percentage:.1f}%</td></tr>"
        
        html += f"<tr style='font-weight: bold;'><td style='padding: 8px;'>总计</td><td style='padding: 8px; text-align: center;'>{total}</td><td style='padding: 8px; text-align: center;'>100%</td></tr>"
        html += "</table>"
        
        self.grade_stats_label.setText(html)
        self.grade_stats_label.setTextFormat(Qt.TextFormat.RichText)
    
    def _load_practice_details(self, stats: Dict):
        html = f"""
        <div style="line-height: 2;">
            <p><strong>📊 练习总览:</strong></p>
            <ul>
                <li>总练习次数: <span style="color: #1976D2; font-weight: bold;">{stats['total_practices']}</span> 次</li>
                <li>正确次数: <span style="color: #388E3C; font-weight: bold;">{stats['correct_practices']}</span> 次</li>
                <li>错误次数: <span style="color: #F44336; font-weight: bold;">{stats['wrong_practices']}</span> 次</li>
                <li>正确率: <span style="color: {'#388E3C' if stats['accuracy'] >= 0.6 else '#F44336'}; font-weight: bold;">{stats['accuracy'] * 100:.1f}%</span></li>
                <li>错题数量: <span style="color: #FF9800; font-weight: bold;">{stats['wrong_question_count']}</span> 道</li>
            </ul>
        """
        
        if stats['accuracy'] >= 0.8:
            html += """
            <div style="background-color: #E8F5E9; padding: 15px; border-radius: 5px; margin-top: 15px;">
                <p style="color: #388E3C; font-weight: bold; margin: 0;">🎉 优秀！你的正确率很高，继续保持！</p>
            </div>
            """
        elif stats['accuracy'] >= 0.6:
            html += """
            <div style="background-color: #FFF8E1; padding: 15px; border-radius: 5px; margin-top: 15px;">
                <p style="color: #FF9800; font-weight: bold; margin: 0;">💪 不错！继续努力，多练习错题会更好。</p>
            </div>
            """
        else:
            html += """
            <div style="background-color: #FFEBEE; padding: 15px; border-radius: 5px; margin-top: 15px;">
                <p style="color: #F44336; font-weight: bold; margin: 0;">📚 需要加强练习！建议多复习基础知识和错题。</p>
            </div>
            """
        
        html += "</div>"
        
        self.practice_details_label.setText(html)
        self.practice_details_label.setTextFormat(Qt.TextFormat.RichText)
