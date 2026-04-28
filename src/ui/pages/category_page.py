from typing import Optional, List, Dict, Any
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTreeWidget, QTreeWidgetItem,
    QLineEdit, QComboBox, QGroupBox, QFormLayout,
    QSplitter, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QDialog, QDialogButtonBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from .base_page import BasePage
from src.database.category_dao import CategoryDAO
from src.database.question_dao import QuestionDAO
from config import KNOWLEDGE_POINTS, GRADES, DIFFICULTY_LEVELS


class CategoryPage(BasePage):
    def __init__(self, parent=None):
        super().__init__(parent, "📂 题库分类")
        
        self.category_dao = CategoryDAO()
        self.question_dao = QuestionDAO()
        
        self._setup_content()
    
    def _setup_content(self):
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        tree_widget = QWidget()
        tree_layout = QVBoxLayout(tree_widget)
        tree_layout.setContentsMargins(0, 0, 0, 0)
        
        tree_label = QLabel("分类树")
        tree_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        tree_layout.addWidget(tree_label)
        
        self.category_tree = QTreeWidget()
        self.category_tree.setHeaderLabel("分类")
        self.category_tree.itemClicked.connect(self._on_category_clicked)
        tree_layout.addWidget(self.category_tree)
        
        splitter.addWidget(tree_widget)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        info_group = QGroupBox("分类信息")
        info_layout = QFormLayout(info_group)
        
        self.category_name_label = QLabel("-")
        self.category_name_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        info_layout.addRow("分类名称:", self.category_name_label)
        
        self.category_type_label = QLabel("-")
        info_layout.addRow("分类类型:", self.category_type_label)
        
        self.question_count_label = QLabel("-")
        info_layout.addRow("题目数量:", self.question_count_label)
        
        content_layout.addWidget(info_group)
        
        table_group = QGroupBox("该分类下的题目")
        table_layout = QVBoxLayout(table_group)
        
        self.question_table = QTableWidget()
        self.question_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.question_table.setColumnCount(5)
        self.question_table.setHorizontalHeaderLabels(["ID", "题型", "难度", "内容预览", "创建时间"])
        
        header = self.question_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        
        self.question_table.setColumnWidth(0, 60)
        self.question_table.setColumnWidth(1, 80)
        self.question_table.setColumnWidth(2, 60)
        self.question_table.setColumnWidth(4, 160)
        
        table_layout.addWidget(self.question_table)
        
        content_layout.addWidget(table_group, stretch=1)
        
        splitter.addWidget(content_widget)
        
        splitter.setSizes([250, 450])
        
        self.content_layout.addWidget(splitter)
        
        self.refresh()
    
    def refresh(self):
        self._load_category_tree()
    
    def _load_category_tree(self):
        self.category_tree.clear()
        
        categories = self.category_dao.get_category_tree()
        
        for category in categories:
            parent_item = QTreeWidgetItem(self.category_tree)
            parent_item.setText(0, category['name'])
            parent_item.setData(0, Qt.ItemDataRole.UserRole, category['id'])
            
            for child in category.get('children', []):
                child_item = QTreeWidgetItem(parent_item)
                child_item.setText(0, child['name'])
                child_item.setData(0, Qt.ItemDataRole.UserRole, child['id'])
        
        self.category_tree.expandAll()
    
    def _on_category_clicked(self, item: QTreeWidgetItem, column: int):
        category_id = item.data(0, Qt.ItemDataRole.UserRole)
        self._load_category_info(category_id)
    
    def _load_category_info(self, category_id: int):
        category = self.category_dao.get_category_by_id(category_id)
        if not category:
            return
        
        self.category_name_label.setText(category['name'])
        
        type_names = {
            'knowledge': '知识点',
            'grade': '年级',
            'difficulty': '难度'
        }
        self.category_type_label.setText(type_names.get(category['category_type'], category['category_type']))
        
        questions = []
        
        if category['category_type'] == 'knowledge':
            knowledge_key = self._get_knowledge_key(category['name'])
            if knowledge_key:
                questions = self.question_dao.search_questions(knowledge_point=knowledge_key)
        
        elif category['category_type'] == 'grade':
            grade_key = self._get_grade_key(category['name'])
            if grade_key:
                questions = self.question_dao.search_questions(grade=grade_key)
        
        elif category['category_type'] == 'difficulty':
            difficulty_key = self._get_difficulty_key(category['name'])
            if difficulty_key:
                questions = self.question_dao.search_questions(difficulty=difficulty_key)
        
        self.question_count_label.setText(str(len(questions)))
        self._update_question_table(questions)
    
    def _get_knowledge_key(self, name: str) -> Optional[str]:
        for key, value in KNOWLEDGE_POINTS.items():
            if value == name:
                return key
        return None
    
    def _get_grade_key(self, name: str) -> Optional[str]:
        for key, value in GRADES.items():
            if value == name:
                return key
        return None
    
    def _get_difficulty_key(self, name: str) -> Optional[str]:
        for key, value in DIFFICULTY_LEVELS.items():
            if value == name:
                return key
        return None
    
    def _update_question_table(self, questions: List[Dict[str, Any]]):
        self.question_table.setRowCount(len(questions))
        
        for row, question in enumerate(questions):
            self.question_table.setItem(row, 0, QTableWidgetItem(str(question['id'])))
            self.question_table.setItem(row, 1, QTableWidgetItem(
                self._get_type_name(question['question_type'])
            ))
            self.question_table.setItem(row, 2, QTableWidgetItem(
                self._get_difficulty_name(question['difficulty'])
            ))
            
            content_preview = question['content'][:40] + "..." if len(question['content']) > 40 else question['content']
            self.question_table.setItem(row, 3, QTableWidgetItem(content_preview))
            self.question_table.setItem(row, 4, QTableWidgetItem(question['created_at']))
    
    def _get_type_name(self, q_type: str) -> str:
        from config import QUESTION_TYPES
        return QUESTION_TYPES.get(q_type, q_type)
    
    def _get_difficulty_name(self, difficulty: str) -> str:
        from config import DIFFICULTY_LEVELS
        return DIFFICULTY_LEVELS.get(difficulty, difficulty)
