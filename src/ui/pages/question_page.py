from typing import Optional, List, Dict, Any
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QTextEdit,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QFormLayout, QSpinBox, QCheckBox,
    QSplitter, QScrollArea, QMessageBox, QDialog,
    QDialogButtonBox, QGridLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

import sys
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from .base_page import BasePage
from src.database.question_dao import QuestionDAO
from src.widgets.latex_widget import LatexWidget
from config import QUESTION_TYPES, DIFFICULTY_LEVELS, GRADES, KNOWLEDGE_POINTS


class QuestionPage(BasePage):
    def __init__(self, parent=None):
        super().__init__(parent, "📝 题目管理")
        
        self.question_dao = QuestionDAO()
        self.current_question_id: Optional[int] = None
        self.questions: List[Dict[str, Any]] = []
        
        self._setup_content()
    
    def _setup_content(self):
        filter_group = QGroupBox("搜索筛选")
        filter_layout = QGridLayout(filter_group)
        
        filter_layout.addWidget(QLabel("关键词:"), 0, 0)
        self.keyword_edit = QLineEdit()
        self.keyword_edit.setPlaceholderText("输入关键词搜索...")
        self.keyword_edit.setMinimumWidth(200)
        filter_layout.addWidget(self.keyword_edit, 0, 1)
        
        filter_layout.addWidget(QLabel("题型:"), 0, 2)
        self.type_combo = QComboBox()
        self.type_combo.addItem("全部", None)
        for key, value in QUESTION_TYPES.items():
            self.type_combo.addItem(value, key)
        filter_layout.addWidget(self.type_combo, 0, 3)
        
        filter_layout.addWidget(QLabel("难度:"), 0, 4)
        self.difficulty_combo = QComboBox()
        self.difficulty_combo.addItem("全部", None)
        for key, value in DIFFICULTY_LEVELS.items():
            self.difficulty_combo.addItem(value, key)
        filter_layout.addWidget(self.difficulty_combo, 0, 5)
        
        filter_layout.addWidget(QLabel("知识点:"), 1, 0)
        self.knowledge_combo = QComboBox()
        self.knowledge_combo.addItem("全部", None)
        for key, value in KNOWLEDGE_POINTS.items():
            self.knowledge_combo.addItem(value, key)
        filter_layout.addWidget(self.knowledge_combo, 1, 1)
        
        filter_layout.addWidget(QLabel("年级:"), 1, 2)
        self.grade_combo = QComboBox()
        self.grade_combo.addItem("全部", None)
        for key, value in GRADES.items():
            self.grade_combo.addItem(value, key)
        filter_layout.addWidget(self.grade_combo, 1, 3)
        
        search_btn = QPushButton("🔍 搜索")
        search_btn.setObjectName("primaryButton")
        search_btn.clicked.connect(self._search_questions)
        filter_layout.addWidget(search_btn, 1, 4)
        
        reset_btn = QPushButton("🔄 重置")
        reset_btn.setObjectName("secondaryButton")
        reset_btn.clicked.connect(self._reset_filters)
        filter_layout.addWidget(reset_btn, 1, 5)
        
        self.content_layout.addWidget(filter_group)
        
        action_layout = QHBoxLayout()
        
        add_btn = QPushButton("➕ 添加题目")
        add_btn.setObjectName("primaryButton")
        add_btn.clicked.connect(self._add_question)
        action_layout.addWidget(add_btn)
        
        self.edit_btn = QPushButton("✏️ 编辑")
        self.edit_btn.setObjectName("secondaryButton")
        self.edit_btn.setEnabled(False)
        self.edit_btn.clicked.connect(self._edit_question)
        action_layout.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton("🗑️ 删除")
        self.delete_btn.setObjectName("dangerButton")
        self.delete_btn.setEnabled(False)
        self.delete_btn.clicked.connect(self._delete_question)
        action_layout.addWidget(self.delete_btn)
        
        self.view_btn = QPushButton("👁️ 预览")
        self.view_btn.setObjectName("secondaryButton")
        self.view_btn.setEnabled(False)
        self.view_btn.clicked.connect(self._preview_question)
        action_layout.addWidget(self.view_btn)
        
        action_layout.addStretch()
        
        self.content_layout.addLayout(action_layout)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        table_widget = QWidget()
        table_layout = QVBoxLayout(table_widget)
        table_layout.setContentsMargins(0, 0, 0, 0)
        
        self.question_table = QTableWidget()
        self.question_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.question_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.question_table.setColumnCount(7)
        self.question_table.setHorizontalHeaderLabels([
            "ID", "题型", "难度", "知识点", "年级", "内容预览", "创建时间"
        ])
        self.question_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.question_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.question_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.question_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.question_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.question_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        self.question_table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        
        self.question_table.setColumnWidth(0, 60)
        self.question_table.setColumnWidth(1, 80)
        self.question_table.setColumnWidth(2, 60)
        self.question_table.setColumnWidth(3, 100)
        self.question_table.setColumnWidth(4, 60)
        self.question_table.setColumnWidth(6, 160)
        
        self.question_table.itemClicked.connect(self._on_question_selected)
        self.question_table.itemDoubleClicked.connect(self._on_question_double_clicked)
        
        table_layout.addWidget(self.question_table)
        
        splitter.addWidget(table_widget)
        
        preview_widget = QWidget()
        preview_layout = QVBoxLayout(preview_widget)
        preview_layout.setContentsMargins(0, 0, 0, 0)
        
        preview_title = QLabel("📋 题目详情")
        preview_title.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        preview_layout.addWidget(preview_title)
        
        self.latex_widget = LatexWidget()
        preview_layout.addWidget(self.latex_widget, stretch=1)
        
        splitter.addWidget(preview_widget)
        
        splitter.setSizes([600, 400])
        
        self.content_layout.addWidget(splitter, stretch=1)
        
        self.refresh()
    
    def refresh(self):
        self._search_questions()
    
    def _search_questions(self):
        keyword = self.keyword_edit.text().strip() or None
        question_type = self.type_combo.currentData()
        difficulty = self.difficulty_combo.currentData()
        knowledge_point = self.knowledge_combo.currentData()
        grade = self.grade_combo.currentData()
        
        try:
            self.questions = self.question_dao.search_questions(
                keyword=keyword,
                question_type=question_type,
                difficulty=difficulty,
                knowledge_point=knowledge_point,
                grade=grade
            )
            self._update_table()
        except Exception as e:
            self.show_message(f"搜索题目失败: {str(e)}", "错误", "critical")
    
    def _update_table(self):
        self.question_table.setRowCount(len(self.questions))
        
        for row, question in enumerate(self.questions):
            self.question_table.setItem(row, 0, QTableWidgetItem(str(question['id'])))
            self.question_table.setItem(row, 1, QTableWidgetItem(
                QUESTION_TYPES.get(question['question_type'], question['question_type'])
            ))
            self.question_table.setItem(row, 2, QTableWidgetItem(
                DIFFICULTY_LEVELS.get(question['difficulty'], question['difficulty'])
            ))
            self.question_table.setItem(row, 3, QTableWidgetItem(
                KNOWLEDGE_POINTS.get(question['knowledge_point'], question['knowledge_point'] or '-')
            ))
            self.question_table.setItem(row, 4, QTableWidgetItem(
                GRADES.get(question['grade'], question['grade'] or '-')
            ))
            
            content_preview = question['content'][:50] + "..." if len(question['content']) > 50 else question['content']
            self.question_table.setItem(row, 5, QTableWidgetItem(content_preview))
            self.question_table.setItem(row, 6, QTableWidgetItem(question['created_at']))
        
        self._clear_selection()
    
    def _reset_filters(self):
        self.keyword_edit.clear()
        self.type_combo.setCurrentIndex(0)
        self.difficulty_combo.setCurrentIndex(0)
        self.knowledge_combo.setCurrentIndex(0)
        self.grade_combo.setCurrentIndex(0)
        self._search_questions()
    
    def _clear_selection(self):
        self.question_table.clearSelection()
        self.current_question_id = None
        self.edit_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)
        self.view_btn.setEnabled(False)
        self.latex_widget.clear()
    
    def _on_question_selected(self, item: QTableWidgetItem):
        row = item.row()
        if row >= 0 and row < len(self.questions):
            question = self.questions[row]
            self.current_question_id = question['id']
            
            self.edit_btn.setEnabled(True)
            self.delete_btn.setEnabled(True)
            self.view_btn.setEnabled(True)
            
            self._show_question_detail(question)
    
    def _on_question_double_clicked(self, item: QTableWidgetItem):
        if self.current_question_id:
            self._edit_question()
    
    def _show_question_detail(self, question: Dict[str, Any]):
        html_content = f"""
        <div style="font-family: 'Microsoft YaHei', sans-serif; padding: 10px;">
            <h3 style="color: #1976D2; border-bottom: 2px solid #E3F2FD; padding-bottom: 10px;">
                题目详情
            </h3>
            
            <div style="margin-bottom: 20px;">
                <p><strong>ID:</strong> {question['id']}</p>
                <p><strong>题型:</strong> {QUESTION_TYPES.get(question['question_type'], question['question_type'])}</p>
                <p><strong>难度:</strong> {DIFFICULTY_LEVELS.get(question['difficulty'], question['difficulty'])}</p>
                <p><strong>知识点:</strong> {KNOWLEDGE_POINTS.get(question['knowledge_point'], question['knowledge_point'] or '未设置')}</p>
                <p><strong>年级:</strong> {GRADES.get(question['grade'], question['grade'] or '未设置')}</p>
                <p><strong>章节:</strong> {question['chapter'] or '未设置'}</p>
                <p><strong>来源:</strong> {question['source'] or '未设置'}</p>
            </div>
            
            <h4 style="color: #1976D2; margin-top: 20px;">题目内容</h4>
            <div style="background-color: #F5F5F5; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
                {question['content']}
            </div>
        """
        
        if question.get('options'):
            html_content += "<h4 style='color: #1976D2;'>选项</h4>"
            html_content += "<div style='background-color: #FFF3E0; padding: 15px; border-radius: 5px; margin-bottom: 20px;'>"
            for i, option in enumerate(question['options']):
                label = chr(65 + i)
                html_content += f"<p><strong>{label}.</strong> {option}</p>"
            html_content += "</div>"
        
        html_content += f"""
            <h4 style="color: #388E3C;">参考答案</h4>
            <div style="background-color: #E8F5E9; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
                {question['answer']}
            </div>
        """
        
        if question.get('analysis'):
            html_content += f"""
            <h4 style="color: #FF9800;">题目解析</h4>
            <div style="background-color: #FFF8E1; padding: 15px; border-radius: 5px;">
                {question['analysis']}
            </div>
            """
        
        html_content += "</div>"
        
        self.latex_widget.set_content(html_content)
    
    def _add_question(self):
        dialog = QuestionDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                data = dialog.get_data()
                question_id = self.question_dao.add_question(**data)
                self.show_message(f"题目添加成功！ID: {question_id}", "成功", "information")
                self.refresh()
            except Exception as e:
                self.show_message(f"添加题目失败: {str(e)}", "错误", "critical")
    
    def _edit_question(self):
        if not self.current_question_id:
            return
        
        question = self.question_dao.get_question_by_id(self.current_question_id)
        if not question:
            self.show_message("题目不存在", "错误", "critical")
            return
        
        dialog = QuestionDialog(self, question)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                data = dialog.get_data()
                self.question_dao.update_question(self.current_question_id, **data)
                self.show_message("题目更新成功！", "成功", "information")
                self.refresh()
            except Exception as e:
                self.show_message(f"更新题目失败: {str(e)}", "错误", "critical")
    
    def _delete_question(self):
        if not self.current_question_id:
            return
        
        reply = self.show_message(
            "确定要删除这个题目吗？此操作不可恢复。",
            "确认删除",
            "question"
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                if self.question_dao.delete_question(self.current_question_id):
                    self.show_message("题目删除成功！", "成功", "information")
                    self.refresh()
                else:
                    self.show_message("题目不存在", "错误", "critical")
            except Exception as e:
                self.show_message(f"删除题目失败: {str(e)}", "错误", "critical")
    
    def _preview_question(self):
        if not self.current_question_id:
            return
        
        question = self.question_dao.get_question_by_id(self.current_question_id)
        if not question:
            return
        
        dialog = QuestionPreviewDialog(self, question)
        dialog.exec()


class QuestionDialog(QDialog):
    def __init__(self, parent=None, question: Optional[Dict[str, Any]] = None):
        super().__init__(parent)
        
        self.question = question
        self.is_edit = question is not None
        
        self.setWindowTitle("编辑题目" if self.is_edit else "添加题目")
        self.setMinimumSize(700, 600)
        
        self._setup_ui()
        
        if self.is_edit and self.question:
            self._load_data()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        
        basic_group = QGroupBox("基本信息")
        basic_layout = QFormLayout(basic_group)
        
        self.type_combo = QComboBox()
        for key, value in QUESTION_TYPES.items():
            self.type_combo.addItem(value, key)
        self.type_combo.currentTextChanged.connect(self._on_type_changed)
        basic_layout.addRow("题型:", self.type_combo)
        
        self.difficulty_combo = QComboBox()
        for key, value in DIFFICULTY_LEVELS.items():
            self.difficulty_combo.addItem(value, key)
        basic_layout.addRow("难度:", self.difficulty_combo)
        
        self.knowledge_combo = QComboBox()
        self.knowledge_combo.addItem("请选择", None)
        for key, value in KNOWLEDGE_POINTS.items():
            self.knowledge_combo.addItem(value, key)
        basic_layout.addRow("知识点:", self.knowledge_combo)
        
        self.grade_combo = QComboBox()
        self.grade_combo.addItem("请选择", None)
        for key, value in GRADES.items():
            self.grade_combo.addItem(value, key)
        basic_layout.addRow("年级:", self.grade_combo)
        
        self.chapter_edit = QLineEdit()
        self.chapter_edit.setPlaceholderText("例如：第一章 集合")
        basic_layout.addRow("章节:", self.chapter_edit)
        
        self.source_edit = QLineEdit()
        self.source_edit.setPlaceholderText("例如：2023年高考真题")
        basic_layout.addRow("来源:", self.source_edit)
        
        content_layout.addWidget(basic_group)
        
        content_group = QGroupBox("题目内容 (支持LaTeX公式，如 $x^2 + y^2$)")
        content_layout2 = QVBoxLayout(content_group)
        
        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText("请输入题目内容...\n\n支持LaTeX数学公式：\n- 行内公式：$公式$\n- 块级公式：$$公式$$")
        self.content_edit.setMinimumHeight(120)
        content_layout2.addWidget(self.content_edit)
        
        content_layout.addWidget(content_group)
        
        self.options_group = QGroupBox("选项 (仅选择题)")
        options_layout = QGridLayout(self.options_group)
        
        self.option_edits = []
        labels = ['A', 'B', 'C', 'D']
        for i, label in enumerate(labels):
            options_layout.addWidget(QLabel(f"{label}:"), i, 0)
            edit = QLineEdit()
            edit.setPlaceholderText(f"选项{label}内容")
            options_layout.addWidget(edit, i, 1)
            self.option_edits.append(edit)
        
        content_layout.addWidget(self.options_group)
        
        answer_group = QGroupBox("参考答案 (支持LaTeX公式)")
        answer_layout = QVBoxLayout(answer_group)
        
        self.answer_edit = QTextEdit()
        self.answer_edit.setPlaceholderText("请输入参考答案...")
        self.answer_edit.setMinimumHeight(80)
        answer_layout.addWidget(self.answer_edit)
        
        content_layout.addWidget(answer_group)
        
        analysis_group = QGroupBox("题目解析 (支持LaTeX公式，可选)")
        analysis_layout = QVBoxLayout(analysis_group)
        
        self.analysis_edit = QTextEdit()
        self.analysis_edit.setPlaceholderText("请输入题目解析...")
        self.analysis_edit.setMinimumHeight(80)
        analysis_layout.addWidget(self.analysis_edit)
        
        content_layout.addWidget(analysis_group)
        
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        layout.addWidget(scroll)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addWidget(buttons)
    
    def _on_type_changed(self):
        question_type = self.type_combo.currentData()
        is_choice = question_type == 'choice'
        self.options_group.setEnabled(is_choice)
    
    def _load_data(self):
        if not self.question:
            return
        
        idx = self.type_combo.findData(self.question['question_type'])
        if idx >= 0:
            self.type_combo.setCurrentIndex(idx)
        
        idx = self.difficulty_combo.findData(self.question['difficulty'])
        if idx >= 0:
            self.difficulty_combo.setCurrentIndex(idx)
        
        idx = self.knowledge_combo.findData(self.question['knowledge_point'])
        if idx >= 0:
            self.knowledge_combo.setCurrentIndex(idx)
        
        idx = self.grade_combo.findData(self.question['grade'])
        if idx >= 0:
            self.grade_combo.setCurrentIndex(idx)
        
        if self.question.get('chapter'):
            self.chapter_edit.setText(self.question['chapter'])
        
        if self.question.get('source'):
            self.source_edit.setText(self.question['source'])
        
        self.content_edit.setPlainText(self.question['content'])
        
        options = self.question.get('options') or []
        for i, edit in enumerate(self.option_edits):
            if i < len(options):
                edit.setText(options[i])
        
        self.answer_edit.setPlainText(self.question['answer'])
        
        if self.question.get('analysis'):
            self.analysis_edit.setPlainText(self.question['analysis'])
        
        self._on_type_changed()
    
    def get_data(self) -> Dict[str, Any]:
        data = {
            'content': self.content_edit.toPlainText().strip(),
            'question_type': self.type_combo.currentData(),
            'difficulty': self.difficulty_combo.currentData(),
            'answer': self.answer_edit.toPlainText().strip(),
            'knowledge_point': self.knowledge_combo.currentData(),
            'grade': self.grade_combo.currentData(),
            'chapter': self.chapter_edit.text().strip() or None,
            'source': self.source_edit.text().strip() or None,
            'analysis': self.analysis_edit.toPlainText().strip() or None,
        }
        
        if data['question_type'] == 'choice':
            options = []
            for edit in self.option_edits:
                opt = edit.text().strip()
                if opt:
                    options.append(opt)
            data['options'] = options if options else None
        else:
            data['options'] = None
        
        return data


class QuestionPreviewDialog(QDialog):
    def __init__(self, parent=None, question: Dict[str, Any] = None):
        super().__init__(parent)
        
        self.question = question
        
        self.setWindowTitle("题目预览")
        self.setMinimumSize(600, 500)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        from src.widgets.latex_widget import LatexWidget
        self.latex_widget = LatexWidget()
        layout.addWidget(self.latex_widget, stretch=1)
        
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        if self.question:
            self._show_question()
    
    def _show_question(self):
        if not self.question:
            return
        
        html_content = f"""
        <div style="font-family: 'Microsoft YaHei', sans-serif; padding: 20px;">
            <h2 style="color: #1976D2; text-align: center; border-bottom: 3px solid #E3F2FD; padding-bottom: 15px;">
                题目预览
            </h2>
            
            <div style="background-color: #FAFAFA; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
                <table style="width: 100%; border-collapse: collapse;">
                    <tr>
                        <td style="padding: 8px; border-bottom: 1px solid #E0E0E0;"><strong>题型:</strong></td>
                        <td style="padding: 8px; border-bottom: 1px solid #E0E0E0;">{QUESTION_TYPES.get(self.question['question_type'], '-')}</td>
                        <td style="padding: 8px; border-bottom: 1px solid #E0E0E0;"><strong>难度:</strong></td>
                        <td style="padding: 8px; border-bottom: 1px solid #E0E0E0;">{DIFFICULTY_LEVELS.get(self.question['difficulty'], '-')}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px; border-bottom: 1px solid #E0E0E0;"><strong>知识点:</strong></td>
                        <td style="padding: 8px; border-bottom: 1px solid #E0E0E0;">{KNOWLEDGE_POINTS.get(self.question['knowledge_point'], '-')}</td>
                        <td style="padding: 8px; border-bottom: 1px solid #E0E0E0;"><strong>年级:</strong></td>
                        <td style="padding: 8px; border-bottom: 1px solid #E0E0E0;">{GRADES.get(self.question['grade'], '-')}</td>
                    </tr>
                </table>
            </div>
            
            <h3 style="color: #1976D2;">题目</h3>
            <div style="background-color: #FFFFFF; border: 1px solid #E0E0E0; padding: 20px; border-radius: 8px; margin-bottom: 20px; font-size: 16px; line-height: 1.8;">
                {self.question['content']}
            </div>
        """
        
        if self.question.get('options'):
            html_content += "<h3 style='color: #1976D2;'>选项</h3>"
            html_content += "<div style='background-color: #FFF3E0; border: 1px solid #FFE0B2; padding: 20px; border-radius: 8px; margin-bottom: 20px;'>"
            for i, option in enumerate(self.question['options']):
                label = chr(65 + i)
                html_content += f"<p style='margin: 10px 0; font-size: 16px;'><strong>{label}.</strong> {option}</p>"
            html_content += "</div>"
        
        html_content += f"""
            <h3 style="color: #388E3C;">参考答案</h3>
            <div style="background-color: #E8F5E9; border: 1px solid #A5D6A7; padding: 20px; border-radius: 8px; margin-bottom: 20px; font-size: 16px;">
                {self.question['answer']}
            </div>
        """
        
        if self.question.get('analysis'):
            html_content += f"""
            <h3 style="color: #FF9800;">题目解析</h3>
            <div style="background-color: #FFF8E1; border: 1px solid #FFE082; padding: 20px; border-radius: 8px; font-size: 16px; line-height: 1.8;">
                {self.question['analysis']}
            </div>
            """
        
        html_content += "</div>"
        
        self.latex_widget.set_content(html_content)
