from typing import Optional, List, Dict, Any
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QTextEdit,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QFormLayout, QSpinBox, QDoubleSpinBox,
    QSplitter, QTabWidget, QMessageBox, QDialog,
    QDialogButtonBox, QCheckBox, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from .base_page import BasePage
from src.database.paper_dao import PaperDAO
from src.database.question_dao import QuestionDAO
from config import QUESTION_TYPES, DIFFICULTY_LEVELS, KNOWLEDGE_POINTS


class PaperPage(BasePage):
    def __init__(self, parent=None):
        super().__init__(parent, "📄 组卷管理")
        
        self.paper_dao = PaperDAO()
        self.question_dao = QuestionDAO()
        self.current_paper_id: Optional[int] = None
        self.paper_questions: List[Dict[str, Any]] = []
        
        self._setup_content()
    
    def _setup_content(self):
        tabs = QTabWidget()
        
        list_tab = QWidget()
        list_layout = QVBoxLayout(list_tab)
        
        action_group = QGroupBox("试卷列表")
        action_layout = QHBoxLayout(action_group)
        
        create_btn = QPushButton("➕ 创建新试卷")
        create_btn.setObjectName("primaryButton")
        create_btn.clicked.connect(self._create_new_paper)
        action_layout.addWidget(create_btn)
        
        self.edit_paper_btn = QPushButton("✏️ 编辑试卷")
        self.edit_paper_btn.setObjectName("secondaryButton")
        self.edit_paper_btn.setEnabled(False)
        self.edit_paper_btn.clicked.connect(self._edit_paper_info)
        action_layout.addWidget(self.edit_paper_btn)
        
        self.delete_paper_btn = QPushButton("🗑️ 删除试卷")
        self.delete_paper_btn.setObjectName("dangerButton")
        self.delete_paper_btn.setEnabled(False)
        self.delete_paper_btn.clicked.connect(self._delete_paper)
        action_layout.addWidget(self.delete_paper_btn)
        
        self.export_btn = QPushButton("📤 导出试卷")
        self.export_btn.setObjectName("successButton")
        self.export_btn.setEnabled(False)
        self.export_btn.clicked.connect(self._export_paper)
        action_layout.addWidget(self.export_btn)
        
        action_layout.addStretch()
        
        list_layout.addWidget(action_group)
        
        self.paper_table = QTableWidget()
        self.paper_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.paper_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.paper_table.setColumnCount(5)
        self.paper_table.setHorizontalHeaderLabels(["ID", "试卷名称", "总分", "时长(分钟)", "创建时间"])
        
        header = self.paper_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        
        self.paper_table.setColumnWidth(0, 60)
        self.paper_table.setColumnWidth(2, 80)
        self.paper_table.setColumnWidth(3, 100)
        self.paper_table.setColumnWidth(4, 160)
        
        self.paper_table.itemClicked.connect(self._on_paper_selected)
        self.paper_table.itemDoubleClicked.connect(self._on_paper_double_clicked)
        
        list_layout.addWidget(self.paper_table, stretch=1)
        
        tabs.addTab(list_tab, "📋 试卷列表")
        
        edit_tab = QWidget()
        edit_layout = QVBoxLayout(edit_tab)
        
        info_group = QGroupBox("试卷信息")
        info_layout = QFormLayout(info_group)
        
        self.paper_name_edit = QLineEdit()
        self.paper_name_edit.setPlaceholderText("请输入试卷名称")
        info_layout.addRow("试卷名称:", self.paper_name_edit)
        
        score_layout = QHBoxLayout()
        self.total_score_spin = QDoubleSpinBox()
        self.total_score_spin.setRange(0, 1000)
        self.total_score_spin.setValue(100)
        score_layout.addWidget(self.total_score_spin)
        score_layout.addWidget(QLabel("分"))
        score_layout.addStretch()
        info_layout.addRow("总分:", score_layout)
        
        duration_layout = QHBoxLayout()
        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(1, 480)
        self.duration_spin.setValue(120)
        duration_layout.addWidget(self.duration_spin)
        duration_layout.addWidget(QLabel("分钟"))
        duration_layout.addStretch()
        info_layout.addRow("考试时长:", duration_layout)
        
        self.paper_desc_edit = QTextEdit()
        self.paper_desc_edit.setPlaceholderText("请输入试卷描述（可选）")
        self.paper_desc_edit.setMaximumHeight(80)
        info_layout.addRow("试卷描述:", self.paper_desc_edit)
        
        edit_layout.addWidget(info_group)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        question_browser = QWidget()
        browser_layout = QVBoxLayout(question_browser)
        
        filter_group = QGroupBox("题库筛选")
        filter_layout = QFormLayout(filter_group)
        
        self.filter_type_combo = QComboBox()
        self.filter_type_combo.addItem("全部", None)
        for key, value in QUESTION_TYPES.items():
            self.filter_type_combo.addItem(value, key)
        filter_layout.addRow("题型:", self.filter_type_combo)
        
        self.filter_difficulty_combo = QComboBox()
        self.filter_difficulty_combo.addItem("全部", None)
        for key, value in DIFFICULTY_LEVELS.items():
            self.filter_difficulty_combo.addItem(value, key)
        filter_layout.addRow("难度:", self.filter_difficulty_combo)
        
        self.filter_knowledge_combo = QComboBox()
        self.filter_knowledge_combo.addItem("全部", None)
        for key, value in KNOWLEDGE_POINTS.items():
            self.filter_knowledge_combo.addItem(value, key)
        filter_layout.addRow("知识点:", self.filter_knowledge_combo)
        
        search_btn = QPushButton("🔍 搜索")
        search_btn.setObjectName("primaryButton")
        search_btn.clicked.connect(self._search_questions_for_paper)
        filter_layout.addRow(search_btn)
        
        browser_layout.addWidget(filter_group)
        
        self.available_questions = QTableWidget()
        self.available_questions.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.available_questions.setSelectionMode(QTableWidget.SelectionMode.MultiSelection)
        self.available_questions.setColumnCount(4)
        self.available_questions.setHorizontalHeaderLabels(["ID", "题型", "难度", "内容预览"])
        
        header2 = self.available_questions.horizontalHeader()
        header2.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header2.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header2.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header2.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        
        self.available_questions.setColumnWidth(0, 50)
        self.available_questions.setColumnWidth(1, 70)
        self.available_questions.setColumnWidth(2, 50)
        
        browser_layout.addWidget(self.available_questions, stretch=1)
        
        splitter.addWidget(question_browser)
        
        paper_content = QWidget()
        content_layout = QVBoxLayout(paper_content)
        
        paper_action_layout = QHBoxLayout()
        
        add_selected_btn = QPushButton("➡️ 添加选中")
        add_selected_btn.setObjectName("primaryButton")
        add_selected_btn.clicked.connect(self._add_selected_questions)
        paper_action_layout.addWidget(add_selected_btn)
        
        remove_selected_btn = QPushButton("⬅️ 移除选中")
        remove_selected_btn.setObjectName("dangerButton")
        remove_selected_btn.clicked.connect(self._remove_selected_questions)
        paper_action_layout.addWidget(remove_selected_btn)
        
        paper_action_layout.addStretch()
        
        content_layout.addLayout(paper_action_layout)
        
        self.paper_questions_table = QTableWidget()
        self.paper_questions_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.paper_questions_table.setSelectionMode(QTableWidget.SelectionMode.MultiSelection)
        self.paper_questions_table.setColumnCount(5)
        self.paper_questions_table.setHorizontalHeaderLabels(["序号", "题型", "难度", "分值", "内容预览"])
        
        header3 = self.paper_questions_table.horizontalHeader()
        header3.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header3.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header3.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header3.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header3.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        
        self.paper_questions_table.setColumnWidth(0, 50)
        self.paper_questions_table.setColumnWidth(1, 70)
        self.paper_questions_table.setColumnWidth(2, 50)
        self.paper_questions_table.setColumnWidth(3, 50)
        
        content_layout.addWidget(self.paper_questions_table, stretch=1)
        
        splitter.addWidget(paper_content)
        
        splitter.setSizes([400, 400])
        
        edit_layout.addWidget(splitter, stretch=1)
        
        bottom_action_layout = QHBoxLayout()
        
        save_paper_btn = QPushButton("💾 保存试卷")
        save_paper_btn.setObjectName("primaryButton")
        save_paper_btn.clicked.connect(self._save_paper)
        bottom_action_layout.addWidget(save_paper_btn)
        
        smart_build_btn = QPushButton("🤖 智能组卷")
        smart_build_btn.setObjectName("successButton")
        smart_build_btn.clicked.connect(self._smart_build_paper)
        bottom_action_layout.addWidget(smart_build_btn)
        
        preview_paper_btn = QPushButton("👁️ 预览试卷")
        preview_paper_btn.setObjectName("secondaryButton")
        preview_paper_btn.clicked.connect(self._preview_paper)
        bottom_action_layout.addWidget(preview_paper_btn)
        
        clear_btn = QPushButton("🗑️ 清空题目")
        clear_btn.setObjectName("dangerButton")
        clear_btn.clicked.connect(self._clear_paper_questions)
        bottom_action_layout.addWidget(clear_btn)
        
        bottom_action_layout.addStretch()
        
        edit_layout.addLayout(bottom_action_layout)
        
        tabs.addTab(edit_tab, "✏️ 编辑试卷")
        
        self.content_layout.addWidget(tabs)
        
        self.refresh()
    
    def refresh(self):
        self._load_papers()
        self._search_questions_for_paper()
    
    def _load_papers(self):
        papers = self.paper_dao.get_all_papers()
        
        self.paper_table.setRowCount(len(papers))
        
        for row, paper in enumerate(papers):
            self.paper_table.setItem(row, 0, QTableWidgetItem(str(paper['id'])))
            self.paper_table.setItem(row, 1, QTableWidgetItem(paper['name']))
            self.paper_table.setItem(row, 2, QTableWidgetItem(str(paper['total_score'])))
            self.paper_table.setItem(row, 3, QTableWidgetItem(str(paper['duration'])))
            self.paper_table.setItem(row, 4, QTableWidgetItem(paper['created_at']))
        
        self._clear_paper_selection()
    
    def _clear_paper_selection(self):
        self.paper_table.clearSelection()
        self.current_paper_id = None
        self.edit_paper_btn.setEnabled(False)
        self.delete_paper_btn.setEnabled(False)
        self.export_btn.setEnabled(False)
    
    def _on_paper_selected(self, item: QTableWidgetItem):
        row = item.row()
        id_item = self.paper_table.item(row, 0)
        if id_item:
            self.current_paper_id = int(id_item.text())
            self.edit_paper_btn.setEnabled(True)
            self.delete_paper_btn.setEnabled(True)
            self.export_btn.setEnabled(True)
    
    def _on_paper_double_clicked(self, item: QTableWidgetItem):
        if self.current_paper_id:
            self._load_paper_for_editing(self.current_paper_id)
    
    def _create_new_paper(self):
        self.current_paper_id = None
        self.paper_name_edit.clear()
        self.total_score_spin.setValue(100)
        self.duration_spin.setValue(120)
        self.paper_desc_edit.clear()
        self.paper_questions = []
        self._update_paper_questions_table()
        
        self.show_message("已创建新试卷，请添加题目后保存。", "提示", "information")
    
    def _edit_paper_info(self):
        if self.current_paper_id:
            self._load_paper_for_editing(self.current_paper_id)
    
    def _load_paper_for_editing(self, paper_id: int):
        paper = self.paper_dao.get_paper_by_id(paper_id)
        if not paper:
            self.show_message("试卷不存在", "错误", "critical")
            return
        
        self.paper_name_edit.setText(paper['name'])
        self.total_score_spin.setValue(paper['total_score'])
        self.duration_spin.setValue(paper['duration'])
        self.paper_desc_edit.setPlainText(paper['description'] or '')
        
        self.paper_questions = self.paper_dao.get_paper_questions(paper_id)
        self._update_paper_questions_table()
        
        self.current_paper_id = paper_id
        
        self.show_message(f"已加载试卷: {paper['name']}", "提示", "information")
    
    def _delete_paper(self):
        if not self.current_paper_id:
            return
        
        reply = self.show_message(
            "确定要删除这个试卷吗？此操作不可恢复。",
            "确认删除",
            "question"
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                if self.paper_dao.delete_paper(self.current_paper_id):
                    self.show_message("试卷删除成功！", "成功", "information")
                    self._load_papers()
                else:
                    self.show_message("试卷不存在", "错误", "critical")
            except Exception as e:
                self.show_message(f"删除试卷失败: {str(e)}", "错误", "critical")
    
    def _search_questions_for_paper(self):
        question_type = self.filter_type_combo.currentData()
        difficulty = self.filter_difficulty_combo.currentData()
        knowledge_point = self.filter_knowledge_combo.currentData()
        
        try:
            questions = self.question_dao.search_questions(
                question_type=question_type,
                difficulty=difficulty,
                knowledge_point=knowledge_point
            )
            
            self.available_questions.setRowCount(len(questions))
            
            for row, question in enumerate(questions):
                self.available_questions.setItem(row, 0, QTableWidgetItem(str(question['id'])))
                self.available_questions.setItem(row, 1, QTableWidgetItem(
                    QUESTION_TYPES.get(question['question_type'], question['question_type'])
                ))
                self.available_questions.setItem(row, 2, QTableWidgetItem(
                    DIFFICULTY_LEVELS.get(question['difficulty'], question['difficulty'])
                ))
                
                content_preview = question['content'][:30] + "..." if len(question['content']) > 30 else question['content']
                self.available_questions.setItem(row, 3, QTableWidgetItem(content_preview))
                
                self.available_questions.item(row, 0).setData(Qt.ItemDataRole.UserRole, question)
                
        except Exception as e:
            self.show_message(f"搜索题目失败: {str(e)}", "错误", "critical")
    
    def _add_selected_questions(self):
        selected_rows = self.available_questions.selectedItems()
        if not selected_rows:
            self.show_message("请先选择要添加的题目", "提示", "warning")
            return
        
        selected_question_ids = set()
        for item in selected_rows:
            row = item.row()
            id_item = self.available_questions.item(row, 0)
            if id_item:
                selected_question_ids.add(int(id_item.text()))
        
        existing_ids = set(q['question_id'] for q in self.paper_questions)
        
        questions_to_add = []
        for qid in selected_question_ids:
            if qid not in existing_ids:
                questions_to_add.append(qid)
        
        if not questions_to_add:
            self.show_message("选中的题目已全部在试卷中", "提示", "warning")
            return
        
        question_details = self.question_dao.get_questions_by_ids(list(questions_to_add))
        
        order_index = len(self.paper_questions) + 1
        for question in question_details:
            self.paper_questions.append({
                'question_id': question['id'],
                'content': question['content'],
                'question_type': question['question_type'],
                'difficulty': question['difficulty'],
                'options': question.get('options'),
                'answer': question['answer'],
                'score': 10.0,
                'order_index': order_index
            })
            order_index += 1
        
        self._update_paper_questions_table()
        self.show_message(f"成功添加 {len(question_details)} 道题目", "成功", "information")
    
    def _remove_selected_questions(self):
        selected_rows = set()
        for item in self.paper_questions_table.selectedItems():
            selected_rows.add(item.row())
        
        if not selected_rows:
            self.show_message("请先选择要移除的题目", "提示", "warning")
            return
        
        self.paper_questions = [
            q for i, q in enumerate(self.paper_questions)
            if i not in selected_rows
        ]
        
        for i, q in enumerate(self.paper_questions):
            q['order_index'] = i + 1
        
        self._update_paper_questions_table()
        self.show_message(f"成功移除 {len(selected_rows)} 道题目", "成功", "information")
    
    def _update_paper_questions_table(self):
        self.paper_questions_table.setRowCount(len(self.paper_questions))
        
        for row, question in enumerate(self.paper_questions):
            self.paper_questions_table.setItem(row, 0, QTableWidgetItem(str(question['order_index'])))
            self.paper_questions_table.setItem(row, 1, QTableWidgetItem(
                QUESTION_TYPES.get(question['question_type'], question['question_type'])
            ))
            self.paper_questions_table.setItem(row, 2, QTableWidgetItem(
                DIFFICULTY_LEVELS.get(question['difficulty'], question['difficulty'])
            ))
            self.paper_questions_table.setItem(row, 3, QTableWidgetItem(str(question['score'])))
            
            content_preview = question['content'][:30] + "..." if len(question['content']) > 30 else question['content']
            self.paper_questions_table.setItem(row, 4, QTableWidgetItem(content_preview))
    
    def _save_paper(self):
        name = self.paper_name_edit.text().strip()
        if not name:
            self.show_message("请输入试卷名称", "错误", "warning")
            return
        
        total_score = self.total_score_spin.value()
        duration = self.duration_spin.value()
        description = self.paper_desc_edit.toPlainText().strip() or None
        
        try:
            if self.current_paper_id:
                self.paper_dao.update_paper(
                    self.current_paper_id,
                    name=name,
                    total_score=total_score,
                    duration=duration,
                    description=description
                )
                self.paper_dao.clear_paper_questions(self.current_paper_id)
            else:
                self.current_paper_id = self.paper_dao.add_paper(
                    name=name,
                    total_score=total_score,
                    duration=duration,
                    description=description
                )
            
            for question in self.paper_questions:
                self.paper_dao.add_question_to_paper(
                    self.current_paper_id,
                    question['question_id'],
                    question['score'],
                    question['order_index']
                )
            
            self.show_message("试卷保存成功！", "成功", "information")
            self._load_papers()
            
        except Exception as e:
            self.show_message(f"保存试卷失败: {str(e)}", "错误", "critical")
    
    def _smart_build_paper(self):
        dialog = SmartBuildDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                params = dialog.get_params()
                
                total_count = sum(params.get('type_counts', {}).values())
                if total_count == 0:
                    self.show_message("请至少选择一种题型并设置数量", "提示", "warning")
                    return
                
                questions = self.question_dao.search_questions(
                    difficulty=params.get('difficulty'),
                    knowledge_point=params.get('knowledge_point')
                )
                
                selected_questions = []
                
                for q_type, count in params.get('type_counts', {}).items():
                    if count <= 0:
                        continue
                    
                    type_questions = [q for q in questions if q['question_type'] == q_type]
                    
                    import random
                    selected = random.sample(type_questions, min(count, len(type_questions)))
                    
                    if len(selected) < count:
                        self.show_message(
                            f"题型 {QUESTION_TYPES.get(q_type, q_type)} 只找到 {len(selected)} 道题，需要 {count} 道",
                            "提示",
                            "warning"
                        )
                    
                    selected_questions.extend(selected)
                
                self.paper_questions = []
                for i, question in enumerate(selected_questions):
                    self.paper_questions.append({
                        'question_id': question['id'],
                        'content': question['content'],
                        'question_type': question['question_type'],
                        'difficulty': question['difficulty'],
                        'options': question.get('options'),
                        'answer': question['answer'],
                        'score': 10.0,
                        'order_index': i + 1
                    })
                
                self._update_paper_questions_table()
                self.show_message(f"智能组卷完成，共选择 {len(selected_questions)} 道题目", "成功", "information")
                
            except Exception as e:
                self.show_message(f"智能组卷失败: {str(e)}", "错误", "critical")
    
    def _preview_paper(self):
        if not self.paper_questions:
            self.show_message("试卷为空，请先添加题目", "提示", "warning")
            return
        
        paper_info = {
            'name': self.paper_name_edit.text().strip() or "未命名试卷",
            'total_score': self.total_score_spin.value(),
            'duration': self.duration_spin.value()
        }
        
        dialog = PaperPreviewDialog(self, paper_info, self.paper_questions)
        dialog.exec()
    
    def _clear_paper_questions(self):
        if not self.paper_questions:
            return
        
        reply = self.show_message(
            "确定要清空试卷中的所有题目吗？",
            "确认清空",
            "question"
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.paper_questions = []
            self._update_paper_questions_table()
    
    def _export_paper(self):
        if not self.current_paper_id:
            self.show_message("请先选择要导出的试卷", "提示", "warning")
            return
        
        dialog = ExportPaperDialog(self, self.current_paper_id)
        dialog.exec()


class SmartBuildDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle("智能组卷设置")
        self.setMinimumSize(450, 400)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        filter_group = QGroupBox("筛选条件")
        filter_layout = QFormLayout(filter_group)
        
        self.difficulty_combo = QComboBox()
        self.difficulty_combo.addItem("不限", None)
        for key, value in DIFFICULTY_LEVELS.items():
            self.difficulty_combo.addItem(value, key)
        filter_layout.addRow("难度:", self.difficulty_combo)
        
        self.knowledge_combo = QComboBox()
        self.knowledge_combo.addItem("不限", None)
        for key, value in KNOWLEDGE_POINTS.items():
            self.knowledge_combo.addItem(value, key)
        filter_layout.addRow("知识点:", self.knowledge_combo)
        
        layout.addWidget(filter_group)
        
        type_group = QGroupBox("题型数量设置")
        type_layout = QFormLayout(type_group)
        
        self.type_spins = {}
        
        for key, value in QUESTION_TYPES.items():
            spin = QSpinBox()
            spin.setRange(0, 100)
            spin.setValue(0)
            type_layout.addRow(f"{value}:", spin)
            self.type_spins[key] = spin
        
        layout.addWidget(type_group)
        
        layout.addStretch()
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addWidget(buttons)
    
    def get_params(self) -> dict:
        type_counts = {}
        for key, spin in self.type_spins.items():
            type_counts[key] = spin.value()
        
        return {
            'difficulty': self.difficulty_combo.currentData(),
            'knowledge_point': self.knowledge_combo.currentData(),
            'type_counts': type_counts
        }


class PaperPreviewDialog(QDialog):
    def __init__(self, parent=None, paper_info: dict = None, questions: list = None):
        super().__init__(parent)
        
        self.paper_info = paper_info or {}
        self.questions = questions or []
        
        self.setWindowTitle("试卷预览")
        self.setMinimumSize(700, 600)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        from src.widgets.latex_widget import LatexWidget
        self.latex_widget = LatexWidget()
        layout.addWidget(self.latex_widget, stretch=1)
        
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self._generate_preview()
    
    def _generate_preview(self):
        html = f"""
        <div style="font-family: 'Microsoft YaHei', sans-serif; padding: 40px; max-width: 800px; margin: 0 auto;">
            <h1 style="text-align: center; color: #1976D2; border-bottom: 3px solid #1976D2; padding-bottom: 20px;">
                {self.paper_info.get('name', '试卷')}
            </h1>
            
            <div style="display: flex; justify-content: space-between; margin: 20px 0; padding: 15px; background-color: #FAFAFA; border-radius: 5px;">
                <span><strong>总分:</strong> {self.paper_info.get('total_score', 100)} 分</span>
                <span><strong>时长:</strong> {self.paper_info.get('duration', 120)} 分钟</span>
            </div>
            
            <hr style="border: 1px solid #E0E0E0; margin: 20px 0;">
        """
        
        for i, question in enumerate(self.questions):
            question_num = i + 1
            
            html += f"""
            <div style="margin-bottom: 30px; padding: 20px; border: 1px solid #E0E0E0; border-radius: 8px;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                    <h3 style="color: #1976D2; margin: 0;">
                        {question_num}. ({QUESTION_TYPES.get(question['question_type'], '未知')})
                    </h3>
                    <span style="color: #FF9800; font-weight: bold;">{question['score']} 分</span>
                </div>
                
                <div style="font-size: 16px; line-height: 1.8; margin-bottom: 15px;">
                    {question['content']}
                </div>
            """
            
            if question.get('options'):
                html += "<div style='background-color: #FFF8E1; padding: 15px; border-radius: 5px; margin-bottom: 15px;'>"
                for j, option in enumerate(question['options']):
                    label = chr(65 + j)
                    html += f"<p style='margin: 8px 0;'><strong>{label}.</strong> {option}</p>"
                html += "</div>"
            
            html += "</div>"
        
        html += """
        </div>
        """
        
        self.latex_widget.set_content(html)


class ExportPaperDialog(QDialog):
    def __init__(self, parent=None, paper_id: int = None):
        super().__init__(parent)
        
        self.paper_id = paper_id
        
        self.setWindowTitle("导出试卷")
        self.setMinimumSize(400, 300)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        format_group = QGroupBox("导出格式")
        format_layout = QVBoxLayout(format_group)
        
        self.word_check = QCheckBox("📄 Word 格式 (.docx)")
        self.word_check.setChecked(True)
        format_layout.addWidget(self.word_check)
        
        self.pdf_check = QCheckBox("📑 PDF 格式 (.pdf)")
        format_layout.addWidget(self.pdf_check)
        
        layout.addWidget(format_group)
        
        options_group = QGroupBox("导出选项")
        options_layout = QVBoxLayout(options_group)
        
        self.include_answer_check = QCheckBox("包含参考答案")
        self.include_answer_check.setChecked(True)
        options_layout.addWidget(self.include_answer_check)
        
        self.include_analysis_check = QCheckBox("包含题目解析")
        self.include_analysis_check.setChecked(False)
        options_layout.addWidget(self.include_analysis_check)
        
        layout.addWidget(options_group)
        
        layout.addStretch()
        
        export_btn = QPushButton("📤 开始导出")
        export_btn.setObjectName("primaryButton")
        export_btn.clicked.connect(self._do_export)
        layout.addWidget(export_btn)
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        layout.addWidget(cancel_btn)
    
    def _do_export(self):
        if not self.word_check.isChecked() and not self.pdf_check.isChecked():
            self.show_message("请至少选择一种导出格式", "提示", "warning")
            return
        
        try:
            from src.utils.export_utils import PaperExporter
            from src.database.paper_dao import PaperDAO
            
            paper_dao = PaperDAO()
            paper = paper_dao.get_paper_by_id(self.paper_id)
            questions = paper_dao.get_paper_questions(self.paper_id)
            
            if not paper or not questions:
                self.show_message("试卷数据不完整", "错误", "critical")
                return
            
            exporter = PaperExporter()
            
            include_answer = self.include_answer_check.isChecked()
            include_analysis = self.include_analysis_check.isChecked()
            
            messages = []
            
            if self.word_check.isChecked():
                word_path = exporter.export_to_word(paper, questions, include_answer, include_analysis)
                messages.append(f"Word格式已导出到: {word_path}")
            
            if self.pdf_check.isChecked():
                pdf_path = exporter.export_to_pdf(paper, questions, include_answer, include_analysis)
                messages.append(f"PDF格式已导出到: {pdf_path}")
            
            self.show_message("\n".join(messages), "导出成功", "information")
            self.accept()
            
        except ImportError as e:
            self.show_message(
                f"导出功能需要额外的依赖包。请运行: pip install python-docx reportlab\n\n错误: {str(e)}",
                "缺少依赖",
                "warning"
            )
        except Exception as e:
            self.show_message(f"导出失败: {str(e)}", "错误", "critical")
