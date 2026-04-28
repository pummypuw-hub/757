from typing import Optional, List, Dict, Any
from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QTextEdit,
    QGroupBox, QFormLayout, QSpinBox, QCheckBox,
    QButtonGroup, QRadioButton, QSplitter, QMessageBox,
    QDialog, QDialogButtonBox, QScrollArea, QFrame,
    QStackedWidget, QTabWidget
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from .base_page import BasePage
from src.database.question_dao import QuestionDAO
from src.database.practice_dao import PracticeDAO
from src.widgets.latex_widget import LatexWidget
from config import QUESTION_TYPES, DIFFICULTY_LEVELS, KNOWLEDGE_POINTS


class PracticePage(BasePage):
    def __init__(self, parent=None):
        super().__init__(parent, "📚 练习模块")
        
        self.question_dao = QuestionDAO()
        self.practice_dao = PracticeDAO()
        
        self.current_questions: List[Dict[str, Any]] = []
        self.current_index: int = 0
        self.practice_mode: str = "random"
        
        self._setup_content()
    
    def _setup_content(self):
        tabs = QTabWidget()
        
        main_tab = QWidget()
        main_layout = QVBoxLayout(main_tab)
        
        mode_group = QGroupBox("练习模式选择")
        mode_layout = QHBoxLayout(mode_group)
        
        self.mode_button_group = QButtonGroup(self)
        
        self.random_radio = QRadioButton("🎲 随机练习")
        self.random_radio.setChecked(True)
        self.mode_button_group.addButton(self.random_radio)
        mode_layout.addWidget(self.random_radio)
        
        self.knowledge_radio = QRadioButton("📖 章节练习")
        self.mode_button_group.addButton(self.knowledge_radio)
        mode_layout.addWidget(self.knowledge_radio)
        
        self.wrong_radio = QRadioButton("❌ 错题练习")
        self.mode_button_group.addButton(self.wrong_radio)
        mode_layout.addWidget(self.wrong_radio)
        
        mode_layout.addStretch()
        
        main_layout.addWidget(mode_group)
        
        settings_group = QGroupBox("练习设置")
        settings_layout = QFormLayout(settings_group)
        
        self.question_count_spin = QSpinBox()
        self.question_count_spin.setRange(1, 100)
        self.question_count_spin.setValue(10)
        settings_layout.addRow("题目数量:", self.question_count_spin)
        
        self.type_combo = QComboBox()
        self.type_combo.addItem("全部题型", None)
        for key, value in QUESTION_TYPES.items():
            self.type_combo.addItem(value, key)
        settings_layout.addRow("题型:", self.type_combo)
        
        self.difficulty_combo = QComboBox()
        self.difficulty_combo.addItem("全部难度", None)
        for key, value in DIFFICULTY_LEVELS.items():
            self.difficulty_combo.addItem(value, key)
        settings_layout.addRow("难度:", self.difficulty_combo)
        
        self.knowledge_combo = QComboBox()
        self.knowledge_combo.addItem("全部知识点", None)
        for key, value in KNOWLEDGE_POINTS.items():
            self.knowledge_combo.addItem(value, key)
        settings_layout.addRow("知识点:", self.knowledge_combo)
        
        start_btn = QPushButton("▶️ 开始练习")
        start_btn.setObjectName("primaryButton")
        start_btn.clicked.connect(self._start_practice)
        settings_layout.addRow(start_btn)
        
        main_layout.addWidget(settings_group)
        
        stats_group = QGroupBox("练习统计")
        stats_layout = QFormLayout(stats_group)
        
        self.total_label = QLabel("0")
        stats_layout.addRow("总练习次数:", self.total_label)
        
        self.correct_label = QLabel("0")
        stats_layout.addRow("正确次数:", self.correct_label)
        
        self.accuracy_label = QLabel("0%")
        stats_layout.addRow("正确率:", self.accuracy_label)
        
        self.wrong_count_label = QLabel("0")
        stats_layout.addRow("错题数量:", self.wrong_count_label)
        
        clear_wrong_btn = QPushButton("🗑️ 清空错题本")
        clear_wrong_btn.setObjectName("dangerButton")
        clear_wrong_btn.clicked.connect(self._clear_wrong_questions)
        stats_layout.addRow(clear_wrong_btn)
        
        main_layout.addWidget(stats_group)
        
        main_layout.addStretch()
        
        tabs.addTab(main_tab, "🎯 练习设置")
        
        history_group = QGroupBox("最近练习记录")
        history_layout = QVBoxLayout(history_group)
        
        self.history_table = QTableWidget()
        self.history_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["题目", "题型", "结果", "时间"])
        
        header = self.history_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        
        self.history_table.setColumnWidth(1, 80)
        self.history_table.setColumnWidth(2, 80)
        self.history_table.setColumnWidth(3, 160)
        
        history_layout.addWidget(self.history_table)
        
        tabs.addTab(history_group, "📋 练习记录")
        
        self.content_layout.addWidget(tabs)
        
        self.refresh()
    
    def refresh(self):
        self._load_statistics()
        self._load_history()
    
    def _load_statistics(self):
        try:
            stats = self.practice_dao.get_practice_statistics()
            
            self.total_label.setText(str(stats['total_practices']))
            self.correct_label.setText(str(stats['correct_practices']))
            self.accuracy_label.setText(f"{stats['accuracy'] * 100:.1f}%")
            self.wrong_count_label.setText(str(stats['wrong_question_count']))
            
        except Exception as e:
            print(f"加载统计数据失败: {e}")
    
    def _load_history(self):
        try:
            from src.database.database import Database
            db = Database()
            
            sql = """
                SELECT q.content, q.question_type, pr.is_correct, pr.practice_time
                FROM practice_records pr
                JOIN questions q ON pr.question_id = q.id
                ORDER BY pr.practice_time DESC
                LIMIT 50
            """
            
            rows = db.query_all(sql)
            
            self.history_table.setRowCount(len(rows))
            
            for row_idx, row in enumerate(rows):
                content_preview = row['content'][:40] + "..." if len(row['content']) > 40 else row['content']
                self.history_table.setItem(row_idx, 0, QTableWidgetItem(content_preview))
                self.history_table.setItem(row_idx, 1, QTableWidgetItem(
                    QUESTION_TYPES.get(row['question_type'], row['question_type'])
                ))
                
                result_item = QTableWidgetItem("✅ 正确" if row['is_correct'] else "❌ 错误")
                result_item.setForeground(Qt.GlobalColor.darkGreen if row['is_correct'] else Qt.GlobalColor.red)
                self.history_table.setItem(row_idx, 2, result_item)
                
                self.history_table.setItem(row_idx, 3, QTableWidgetItem(str(row['practice_time'])))
                
        except Exception as e:
            print(f"加载练习记录失败: {e}")
    
    def _start_practice(self):
        question_count = self.question_count_spin.value()
        question_type = self.type_combo.currentData()
        difficulty = self.difficulty_combo.currentData()
        knowledge_point = self.knowledge_combo.currentData()
        
        if self.wrong_radio.isChecked():
            wrong_questions = self.practice_dao.get_wrong_questions()
            if not wrong_questions:
                self.show_message("错题本为空，请先完成一些练习", "提示", "warning")
                return
            
            question_ids = [q['question_id'] for q in wrong_questions]
            self.current_questions = self.question_dao.get_questions_by_ids(question_ids)
            self.practice_mode = "wrong"
            
        elif self.knowledge_radio.isChecked():
            if not knowledge_point:
                self.show_message("请选择知识点", "提示", "warning")
                return
            
            self.current_questions = self.question_dao.search_questions(
                question_type=question_type,
                difficulty=difficulty,
                knowledge_point=knowledge_point
            )
            self.practice_mode = "knowledge"
            
        else:
            self.current_questions = self.question_dao.get_random_questions(
                question_count,
                question_type=question_type,
                difficulty=difficulty,
                knowledge_point=knowledge_point
            )
            self.practice_mode = "random"
        
        if not self.current_questions:
            self.show_message("没有找到符合条件的题目", "提示", "warning")
            return
        
        self.current_index = 0
        
        dialog = PracticeDialog(self, self.current_questions)
        dialog.exec()
        
        self.refresh()
    
    def _clear_wrong_questions(self):
        reply = self.show_message(
            "确定要清空所有错题吗？此操作不可恢复。",
            "确认清空",
            "question"
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.practice_dao.clear_wrong_questions()
                self.show_message("错题本已清空", "成功", "information")
                self.refresh()
            except Exception as e:
                self.show_message(f"清空失败: {str(e)}", "错误", "critical")


class PracticeDialog(QDialog):
    def __init__(self, parent=None, questions: List[Dict[str, Any]] = None):
        super().__init__(parent)
        
        self.questions = questions or []
        self.current_index: int = 0
        self.answers: Dict[int, Dict] = {}
        self.submitted_questions: set = set()
        
        self.setWindowTitle("练习模式")
        self.setMinimumSize(950, 750)
        
        self._setup_ui()
        
        if self.questions:
            self._show_question(0)
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        progress_layout = QHBoxLayout()
        
        self.progress_label = QLabel(f"题目 1 / {len(self.questions)}")
        self.progress_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        progress_layout.addWidget(self.progress_label)
        
        progress_layout.addStretch()
        
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("font-weight: bold;")
        progress_layout.addWidget(self.status_label)
        
        layout.addLayout(progress_layout)
        
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        question_widget = QWidget()
        question_layout = QVBoxLayout(question_widget)
        question_layout.setContentsMargins(0, 0, 0, 0)
        
        question_title = QLabel("📋 题目内容")
        question_title.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        question_layout.addWidget(question_title)
        
        self.question_display = LatexWidget()
        question_layout.addWidget(self.question_display, stretch=1)
        
        splitter.addWidget(question_widget)
        
        answer_widget = QWidget()
        answer_layout = QVBoxLayout(answer_widget)
        answer_layout.setContentsMargins(0, 0, 0, 0)
        
        answer_title = QLabel("✏️ 您的答案")
        answer_title.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        answer_layout.addWidget(answer_title)
        
        self.answer_input_widget = QStackedWidget()
        
        self.choice_widget = QWidget()
        choice_layout = QVBoxLayout(self.choice_widget)
        
        self.choice_button_group = QButtonGroup(self)
        self.choice_buttons: List[QRadioButton] = []
        
        self.fill_widget = QWidget()
        fill_layout = QVBoxLayout(self.fill_widget)
        
        fill_label = QLabel("请输入答案：")
        fill_layout.addWidget(fill_label)
        
        self.fill_answer_edit = QLineEdit()
        self.fill_answer_edit.setPlaceholderText("输入您的答案...")
        fill_layout.addWidget(self.fill_answer_edit)
        
        fill_layout.addStretch()
        
        self.answer_text_widget = QWidget()
        answer_text_layout = QVBoxLayout(self.answer_text_widget)
        
        answer_text_label = QLabel("请输入答案（支持多行）：")
        answer_text_layout.addWidget(answer_text_label)
        
        self.answer_text_edit = QTextEdit()
        self.answer_text_edit.setPlaceholderText("输入您的答案...")
        answer_text_layout.addWidget(self.answer_text_edit, stretch=1)
        
        self.answer_input_widget.addWidget(self.choice_widget)
        self.answer_input_widget.addWidget(self.fill_widget)
        self.answer_input_widget.addWidget(self.answer_text_widget)
        
        answer_layout.addWidget(self.answer_input_widget, stretch=1)
        
        self.result_widget = QFrame()
        self.result_widget.setStyleSheet("""
            QFrame {
                background-color: #FFF8E1;
                border: 1px solid #FFE082;
                border-radius: 5px;
            }
        """)
        result_layout = QVBoxLayout(self.result_widget)
        
        result_title = QLabel("📊 提交结果")
        result_title.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        result_layout.addWidget(result_title)
        
        self.result_label = QLabel("")
        self.result_label.setStyleSheet("font-size: 14px;")
        result_layout.addWidget(self.result_label)
        
        self.result_detail = LatexWidget()
        result_layout.addWidget(self.result_detail, stretch=1)
        
        answer_layout.addWidget(self.result_widget)
        self.result_widget.hide()
        
        splitter.addWidget(answer_widget)
        
        splitter.setSizes([350, 350])
        
        layout.addWidget(splitter, stretch=1)
        
        nav_layout = QHBoxLayout()
        
        self.prev_btn = QPushButton("⬅️ 上一题")
        self.prev_btn.setObjectName("secondaryButton")
        self.prev_btn.setEnabled(False)
        self.prev_btn.clicked.connect(self._prev_question)
        nav_layout.addWidget(self.prev_btn)
        
        self.submit_btn = QPushButton("✓ 提交答案")
        self.submit_btn.setObjectName("successButton")
        self.submit_btn.clicked.connect(self._submit_answer)
        nav_layout.addWidget(self.submit_btn)
        
        self.next_btn = QPushButton("下一题 ➡️")
        self.next_btn.setObjectName("primaryButton")
        self.next_btn.clicked.connect(self._next_question)
        nav_layout.addWidget(self.next_btn)
        
        self.finish_btn = QPushButton("🏁 结束练习")
        self.finish_btn.setObjectName("dangerButton")
        self.finish_btn.clicked.connect(self._finish_practice)
        nav_layout.addWidget(self.finish_btn)
        
        layout.addLayout(nav_layout)
    
    def _show_question(self, index: int):
        if index < 0 or index >= len(self.questions):
            return
        
        self.current_index = index
        question = self.questions[index]
        
        self.progress_label.setText(f"题目 {index + 1} / {len(self.questions)}")
        
        self.prev_btn.setEnabled(index > 0)
        
        if index == len(self.questions) - 1:
            self.next_btn.setText("查看结果 🏆")
        else:
            self.next_btn.setText("下一题 ➡️")
        
        is_submitted = index in self.submitted_questions
        
        if is_submitted:
            self.submit_btn.setEnabled(False)
            self.submit_btn.setText("已提交")
            self._show_submitted_result(index)
        else:
            self.submit_btn.setEnabled(True)
            self.submit_btn.setText("✓ 提交答案")
            self.result_widget.hide()
            self.status_label.setText("")
        
        self.question_display.set_question(question, show_answer=False, show_analysis=False)
        
        q_type = question['question_type']
        
        self._clear_choice_buttons()
        
        if q_type == 'choice':
            self.answer_input_widget.setCurrentWidget(self.choice_widget)
            self._setup_choice_buttons(question)
            
            if index in self.answers:
                ans = self.answers[index].get('answer', '')
                self._restore_choice_answer(ans)
        
        elif q_type == 'fill':
            self.answer_input_widget.setCurrentWidget(self.fill_widget)
            
            if index in self.answers:
                self.fill_answer_edit.setText(self.answers[index].get('answer', ''))
            else:
                self.fill_answer_edit.clear()
        
        else:
            self.answer_input_widget.setCurrentWidget(self.answer_text_widget)
            
            if index in self.answers:
                self.answer_text_edit.setPlainText(self.answers[index].get('answer', ''))
            else:
                self.answer_text_edit.clear()
    
    def _clear_choice_buttons(self):
        while self.choice_button_group.buttons():
            btn = self.choice_button_group.buttons()[0]
            self.choice_button_group.removeButton(btn)
            btn.setParent(None)
            btn.deleteLater()
        
        self.choice_buttons.clear()
    
    def _setup_choice_buttons(self, question: Dict[str, Any]):
        options = question.get('options') or []
        
        layout = self.choice_widget.layout()
        
        while layout.count() > 0:
            item = layout.takeAt(0)
            if item.widget():
                item.widget().setParent(None)
        
        self.choice_buttons.clear()
        
        for i, option in enumerate(options):
            label = chr(65 + i)
            btn = QRadioButton(f"{label}. {option}")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self.choice_button_group.addButton(btn, i)
            layout.addWidget(btn)
            self.choice_buttons.append(btn)
        
        layout.addStretch()
    
    def _restore_choice_answer(self, answer: str):
        if not answer:
            return
        
        answer_char = answer.upper()
        
        for btn in self.choice_buttons:
            btn_text = btn.text()
            if btn_text.startswith(answer_char + '.'):
                btn.setChecked(True)
                break
    
    def _get_current_answer(self) -> str:
        question = self.questions[self.current_index]
        q_type = question['question_type']
        
        if q_type == 'choice':
            checked_btn = self.choice_button_group.checkedButton()
            if checked_btn:
                btn_text = checked_btn.text()
                if '.' in btn_text:
                    return btn_text.split('.')[0].strip()
            return ""
        
        elif q_type == 'fill':
            return self.fill_answer_edit.text().strip()
        
        else:
            return self.answer_text_edit.toPlainText().strip()
    
    def _submit_answer(self):
        question = self.questions[self.current_index]
        user_answer = self._get_current_answer()
        
        if not user_answer:
            self._show_message_box("请先输入答案", "提示", "warning")
            return
        
        correct_answer = question.get('answer', '')
        
        is_correct = self._check_answer(user_answer, correct_answer, question['question_type'])
        
        self.answers[self.current_index] = {
            'question_id': question['id'],
            'answer': user_answer,
            'correct_answer': correct_answer,
            'is_correct': is_correct,
            'analysis': question.get('analysis', '')
        }
        
        self.submitted_questions.add(self.current_index)
        
        self.submit_btn.setEnabled(False)
        self.submit_btn.setText("已提交")
        
        self._show_submitted_result(self.current_index)
    
    def _show_submitted_result(self, index: int):
        if index not in self.answers:
            return
        
        answer_data = self.answers[index]
        is_correct = answer_data.get('is_correct', False)
        user_answer = answer_data.get('answer', '')
        correct_answer = answer_data.get('correct_answer', '')
        analysis = answer_data.get('analysis', '')
        
        if is_correct:
            self.status_label.setText("✅ 回答正确")
            self.status_label.setStyleSheet("color: #388E3C; font-weight: bold;")
            self.result_widget.setStyleSheet("""
                QFrame {
                    background-color: #E8F5E9;
                    border: 1px solid #A5D6A7;
                    border-radius: 5px;
                }
            """)
        else:
            self.status_label.setText("❌ 回答错误")
            self.status_label.setStyleSheet("color: #F44336; font-weight: bold;")
            self.result_widget.setStyleSheet("""
                QFrame {
                    background-color: #FFEBEE;
                    border: 1px solid #FFCDD2;
                    border-radius: 5px;
                }
            """)
        
        self.result_label.setText(f"您的答案: {user_answer} | 正确答案: {correct_answer}")
        
        html_content = ""
        if analysis:
            html_content = f"""
            <div style="font-family: 'Microsoft YaHei', sans-serif; padding: 10px;">
                <h4 style="color: #FF9800; margin-top: 0;">题目解析:</h4>
                <div style="font-size: 14px; line-height: 1.8;">
                    {analysis}
                </div>
            </div>
            """
            self.result_detail.set_content(html_content)
            self.result_detail.setVisible(True)
        else:
            self.result_detail.setVisible(False)
        
        self.result_widget.show()
    
    def _check_answer(self, user_answer: str, correct_answer: str, q_type: str) -> bool:
        if not user_answer or not correct_answer:
            return False
        
        user = user_answer.strip().lower()
        correct = correct_answer.strip().lower()
        
        if q_type == 'choice':
            return user == correct
        
        return user == correct
    
    def _prev_question(self):
        if self.current_index > 0:
            self._show_question(self.current_index - 1)
    
    def _next_question(self):
        if self.current_index < len(self.questions) - 1:
            self._show_question(self.current_index + 1)
        else:
            self._show_result()
    
    def _finish_practice(self):
        reply = self._show_message_box(
            "确定要结束练习吗？已提交的答案将保存。",
            "确认结束",
            "question"
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self._save_answers()
            self._show_result()
    
    def _save_answers(self):
        practice_dao = PracticeDAO()
        
        for idx, answer_data in self.answers.items():
            try:
                practice_dao.add_practice_record(
                    question_id=answer_data['question_id'],
                    user_answer=answer_data['answer'],
                    is_correct=answer_data['is_correct']
                )
            except Exception as e:
                print(f"保存练习记录失败: {e}")
    
    def _show_result(self):
        total = len(self.questions)
        answered = len(self.answers)
        correct = sum(1 for a in self.answers.values() if a.get('is_correct', False))
        wrong = answered - correct
        
        self._save_answers()
        
        dialog = PracticeResultDialog(self, total, answered, correct, wrong, self.answers, self.questions)
        dialog.exec()
        
        self.accept()
    
    def _show_message_box(self, message: str, title: str, msg_type: str):
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        
        if msg_type == "warning":
            msg_box.setIcon(QMessageBox.Icon.Warning)
        elif msg_type == "question":
            msg_box.setIcon(QMessageBox.Icon.Question)
            msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        else:
            msg_box.setIcon(QMessageBox.Icon.Information)
        
        return msg_box.exec()


class PracticeResultDialog(QDialog):
    def __init__(self, parent=None, total: int = 0, answered: int = 0,
                 correct: int = 0, wrong: int = 0,
                 answers: Dict = None, questions: List = None):
        super().__init__(parent)
        
        self.total = total
        self.answered = answered
        self.correct = correct
        self.wrong = wrong
        self.answers = answers or {}
        self.questions = questions or []
        
        self.setWindowTitle("练习结果")
        self.setMinimumSize(750, 600)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        stats_group = QGroupBox("练习统计")
        stats_layout = QGridLayout(stats_group)
        
        stats_layout.addWidget(QLabel("总题目数:"), 0, 0)
        total_label = QLabel(str(self.total))
        total_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #1976D2;")
        stats_layout.addWidget(total_label, 0, 1)
        
        stats_layout.addWidget(QLabel("已回答:"), 0, 2)
        answered_label = QLabel(str(self.answered))
        answered_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #FF9800;")
        stats_layout.addWidget(answered_label, 0, 3)
        
        stats_layout.addWidget(QLabel("正确:"), 1, 0)
        correct_label = QLabel(str(self.correct))
        correct_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #388E3C;")
        stats_layout.addWidget(correct_label, 1, 1)
        
        stats_layout.addWidget(QLabel("错误:"), 1, 2)
        wrong_label = QLabel(str(self.wrong))
        wrong_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #F44336;")
        stats_layout.addWidget(wrong_label, 1, 3)
        
        accuracy = self.correct / self.answered * 100 if self.answered > 0 else 0
        stats_layout.addWidget(QLabel("正确率:"), 2, 0)
        accuracy_label = QLabel(f"{accuracy:.1f}%")
        accuracy_color = '#388E3C' if accuracy >= 60 else '#F44336'
        accuracy_label.setStyleSheet(f"font-size: 28px; font-weight: bold; color: {accuracy_color};")
        stats_layout.addWidget(accuracy_label, 2, 1, 1, 3)
        
        layout.addWidget(stats_group)
        
        if self.wrong > 0:
            wrong_group = QGroupBox("错题回顾")
            wrong_layout = QVBoxLayout(wrong_group)
            
            wrong_text = QTextEdit()
            wrong_text.setReadOnly(True)
            
            html_content = """
            <style>
                body { font-family: 'Microsoft YaHei', sans-serif; padding: 15px; }
                .wrong-item { margin-bottom: 20px; padding: 15px; border: 1px solid #FFCDD2; border-radius: 8px; background-color: #FFEBEE; }
                .question { font-weight: bold; margin-bottom: 10px; color: #333; }
                .user-answer { color: #F44336; font-weight: 500; }
                .correct-answer { color: #388E3C; font-weight: 500; }
                .analysis { color: #FF9800; font-style: italic; margin-top: 10px; padding-top: 10px; border-top: 1px dashed #FFE082; }
            </style>
            <body>
            <h3 style="color: #F44336; margin-top: 0;">以下是您答错的题目：</h3>
            """
            
            for idx, answer_data in self.answers.items():
                if not answer_data.get('is_correct', False):
                    question = self.questions[idx] if idx < len(self.questions) else None
                    if question:
                        analysis = answer_data.get('analysis', '') or question.get('analysis', '')
                        html_content += f"""
                        <div class="wrong-item">
                            <div class="question">📝 第 {idx + 1} 题: {question['content'][:80]}...</div>
                            <p class="user-answer">❌ 您的答案: {answer_data.get('answer', '未作答')}</p>
                            <p class="correct-answer">✅ 正确答案: {answer_data.get('correct_answer', '')}</p>
                            {f'<p class="analysis">💡 解析: {analysis}</p>' if analysis else ''}
                        </div>
                        """
            
            html_content += "</body>"
            
            wrong_text.setHtml(html_content)
            wrong_layout.addWidget(wrong_text)
            
            layout.addWidget(wrong_group, stretch=1)
        
        encouragement = ""
        if accuracy >= 80:
            encouragement = "🎉 太棒了！你的正确率很高，继续保持！"
        elif accuracy >= 60:
            encouragement = "💪 不错！多练习错题会更好。"
        else:
            encouragement = "📚 需要加强练习！建议多复习基础知识。"
        
        encouragement_label = QLabel(encouragement)
        encouragement_label.setStyleSheet("""
            font-size: 14px; 
            font-weight: bold; 
            color: #1976D2; 
            background-color: #E3F2FD; 
            padding: 15px; 
            border-radius: 5px;
        """)
        encouragement_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(encouragement_label)
        
        close_btn = QPushButton("关闭")
        close_btn.setObjectName("primaryButton")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
