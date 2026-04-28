from typing import Optional, List, Dict, Any
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QTextEdit,
    QGroupBox, QFormLayout, QSpinBox, QCheckBox,
    QButtonGroup, QRadioButton, QSplitter, QMessageBox,
    QDialog, QDialogButtonBox, QScrollArea, QFrame,
    QListWidget, QListWidgetItem, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont

from .base_page import BasePage
from src.database.question_dao import QuestionDAO
from src.database.paper_dao import PaperDAO
from src.database.practice_dao import PracticeDAO
from src.widgets.latex_widget import LatexWidget
from config import QUESTION_TYPES, DIFFICULTY_LEVELS


class ExamPage(BasePage):
    def __init__(self, parent=None):
        super().__init__(parent, "⏱️ 模拟考试")
        
        self.question_dao = QuestionDAO()
        self.paper_dao = PaperDAO()
        self.practice_dao = PracticeDAO()
        
        self._setup_content()
    
    def _setup_content(self):
        tabs = QWidget()
        tabs_layout = QVBoxLayout(tabs)
        
        mode_group = QGroupBox("考试模式选择")
        mode_layout = QHBoxLayout(mode_group)
        
        self.mode_button_group = QButtonGroup(self)
        
        self.paper_radio = QRadioButton("📄 使用已有试卷")
        self.paper_radio.setChecked(True)
        self.mode_button_group.addButton(self.paper_radio)
        mode_layout.addWidget(self.paper_radio)
        
        self.custom_radio = QRadioButton("🎲 自定义考试")
        self.mode_button_group.addButton(self.custom_radio)
        mode_layout.addWidget(self.custom_radio)
        
        mode_layout.addStretch()
        
        tabs_layout.addWidget(mode_group)
        
        paper_group = QGroupBox("选择试卷")
        paper_layout = QFormLayout(paper_group)
        
        self.paper_combo = QComboBox()
        self._load_papers()
        paper_layout.addRow("试卷:", self.paper_combo)
        
        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.setObjectName("secondaryButton")
        refresh_btn.clicked.connect(self._load_papers)
        paper_layout.addRow(refresh_btn)
        
        tabs_layout.addWidget(paper_group)
        
        custom_group = QGroupBox("自定义考试设置")
        custom_layout = QFormLayout(custom_group)
        
        self.question_count_spin = QSpinBox()
        self.question_count_spin.setRange(1, 50)
        self.question_count_spin.setValue(10)
        custom_layout.addRow("题目数量:", self.question_count_spin)
        
        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(10, 300)
        self.duration_spin.setValue(120)
        self.duration_spin.setSuffix(" 分钟")
        custom_layout.addRow("考试时长:", self.duration_spin)
        
        self.type_combo = QComboBox()
        self.type_combo.addItem("全部题型", None)
        for key, value in QUESTION_TYPES.items():
            self.type_combo.addItem(value, key)
        custom_layout.addRow("题型:", self.type_combo)
        
        self.difficulty_combo = QComboBox()
        self.difficulty_combo.addItem("全部难度", None)
        for key, value in DIFFICULTY_LEVELS.items():
            self.difficulty_combo.addItem(value, key)
        custom_layout.addRow("难度:", self.difficulty_combo)
        
        tabs_layout.addWidget(custom_group)
        
        start_layout = QHBoxLayout()
        
        start_btn = QPushButton("▶️ 开始考试")
        start_btn.setObjectName("primaryButton")
        start_btn.setMinimumHeight(50)
        start_btn.clicked.connect(self._start_exam)
        start_layout.addWidget(start_btn)
        
        tabs_layout.addLayout(start_layout)
        
        history_group = QGroupBox("考试记录")
        history_layout = QVBoxLayout(history_group)
        
        self.history_table = QTableWidget()
        self.history_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels(["ID", "试卷", "得分", "总分", "考试时间"])
        
        header = self.history_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        
        self.history_table.setColumnWidth(0, 60)
        self.history_table.setColumnWidth(2, 80)
        self.history_table.setColumnWidth(3, 80)
        self.history_table.setColumnWidth(4, 160)
        
        history_layout.addWidget(self.history_table)
        
        view_detail_btn = QPushButton("📋 查看详情")
        view_detail_btn.setObjectName("secondaryButton")
        view_detail_btn.clicked.connect(self._view_exam_detail)
        history_layout.addWidget(view_detail_btn)
        
        tabs_layout.addWidget(history_group, stretch=1)
        
        self.content_layout.addWidget(tabs_layout)
        
        self.refresh()
    
    def refresh(self):
        self._load_exam_history()
    
    def _load_papers(self):
        self.paper_combo.clear()
        
        try:
            papers = self.paper_dao.get_all_papers()
            
            for paper in papers:
                self.paper_combo.addItem(
                    f"{paper['name']} ({paper['total_score']}分, {paper['duration']}分钟)",
                    paper['id']
                )
            
            if not papers:
                self.paper_combo.addItem("暂无试卷", None)
                
        except Exception as e:
            print(f"加载试卷列表失败: {e}")
    
    def _load_exam_history(self):
        try:
            records = self.practice_dao.get_exam_records()
            
            self.history_table.setRowCount(len(records))
            
            for row, record in enumerate(records):
                self.history_table.setItem(row, 0, QTableWidgetItem(str(record['id'])))
                self.history_table.setItem(row, 1, QTableWidgetItem(record.get('paper_name', '自定义考试') or '自定义考试'))
                self.history_table.setItem(row, 2, QTableWidgetItem(str(record.get('score', 0))))
                self.history_table.setItem(row, 3, QTableWidgetItem(str(record.get('total_score', 0))))
                self.history_table.setItem(row, 4, QTableWidgetItem(record.get('start_time', '')))
                
        except Exception as e:
            print(f"加载考试记录失败: {e}")
    
    def _start_exam(self):
        if self.paper_radio.isChecked():
            paper_id = self.paper_combo.currentData()
            if not paper_id:
                self.show_message("请选择一个有效的试卷", "提示", "warning")
                return
            
            questions = self.paper_dao.get_paper_questions(paper_id)
            if not questions:
                self.show_message("该试卷没有题目", "提示", "warning")
                return
            
            paper = self.paper_dao.get_paper_by_id(paper_id)
            duration = paper['duration'] if paper else 120
            
            exam_questions = []
            for q in questions:
                exam_questions.append({
                    'id': q['question_id'],
                    'content': q['content'],
                    'question_type': q['question_type'],
                    'difficulty': q['difficulty'],
                    'options': q.get('options'),
                    'answer': q['answer'],
                    'score': q.get('score', 10)
                })
            
        else:
            question_count = self.question_count_spin.value()
            question_type = self.type_combo.currentData()
            difficulty = self.difficulty_combo.currentData()
            duration = self.duration_spin.value()
            paper_id = None
            
            questions = self.question_dao.get_random_questions(
                question_count,
                question_type=question_type,
                difficulty=difficulty
            )
            
            if not questions:
                self.show_message("没有找到符合条件的题目", "提示", "warning")
                return
            
            exam_questions = []
            for q in questions:
                exam_questions.append({
                    'id': q['id'],
                    'content': q['content'],
                    'question_type': q['question_type'],
                    'difficulty': q['difficulty'],
                    'options': q.get('options'),
                    'answer': q['answer'],
                    'score': 10
                })
        
        dialog = ExamDialog(self, exam_questions, duration, paper_id)
        dialog.exec()
        
        self.refresh()
    
    def _view_exam_detail(self):
        selected_rows = self.history_table.selectedItems()
        if not selected_rows:
            self.show_message("请先选择一条考试记录", "提示", "warning")
            return
        
        row = selected_rows[0].row()
        id_item = self.history_table.item(row, 0)
        if not id_item:
            return
        
        exam_record_id = int(id_item.text())
        
        try:
            answers = self.practice_dao.get_exam_answers(exam_record_id)
            
            dialog = ExamResultDetailDialog(self, answers)
            dialog.exec()
            
        except Exception as e:
            self.show_message(f"加载考试详情失败: {str(e)}", "错误", "critical")


class ExamDialog(QDialog):
    def __init__(self, parent=None, questions: List[Dict] = None, 
                 duration: int = 120, paper_id: Optional[int] = None):
        super().__init__(parent)
        
        self.questions = questions or []
        self.duration = duration
        self.paper_id = paper_id
        self.current_index: int = 0
        self.answers: Dict[int, Dict] = {}
        
        self.remaining_time = duration * 60
        self.exam_record_id: Optional[int] = None
        
        self.setWindowTitle("模拟考试 - 剩余时间: --:--")
        self.setMinimumSize(1000, 750)
        self.setModal(True)
        
        self._setup_ui()
        
        self._start_timer()
        
        self._start_exam_record()
        
        if self.questions:
            self._show_question(0)
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        header_layout = QHBoxLayout()
        
        self.progress_label = QLabel(f"题目 1 / {len(self.questions)}")
        self.progress_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        header_layout.addWidget(self.progress_label)
        
        header_layout.addStretch()
        
        self.time_label = QLabel("⏱️ 剩余时间: --:--")
        self.time_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        self.time_label.setStyleSheet("color: #F44336;")
        header_layout.addWidget(self.time_label)
        
        layout.addLayout(header_layout)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(len(self.questions))
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat(f"已完成: 0/%{len(self.questions)}d")
        layout.addWidget(self.progress_bar)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        nav_widget = QWidget()
        nav_layout = QVBoxLayout(nav_widget)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        
        nav_label = QLabel("📋 题目导航")
        nav_label.setFont(QFont("Microsoft YaHei", 10, QFont.Weight.Bold))
        nav_layout.addWidget(nav_label)
        
        self.question_list = QListWidget()
        self.question_list.setMaximumWidth(150)
        
        for i in range(len(self.questions)):
            item = QListWidgetItem(f"{i + 1}")
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item.setData(Qt.ItemDataRole.UserRole, i)
            self.question_list.addItem(item)
        
        self.question_list.itemClicked.connect(self._on_nav_item_clicked)
        
        nav_layout.addWidget(self.question_list, stretch=1)
        
        splitter.addWidget(nav_widget)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        self.question_display = LatexWidget()
        content_layout.addWidget(self.question_display, stretch=1)
        
        answer_group = QGroupBox("✏️ 您的答案")
        answer_layout = QVBoxLayout(answer_group)
        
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
        
        self.answer_widget = QWidget()
        answer_text_layout = QVBoxLayout(self.answer_widget)
        
        answer_text_label = QLabel("请输入答案（支持多行）：")
        answer_text_layout.addWidget(answer_text_label)
        
        self.answer_text_edit = QTextEdit()
        self.answer_text_edit.setPlaceholderText("输入您的答案...")
        answer_text_layout.addWidget(self.answer_text_edit, stretch=1)
        
        self.answer_input_widget.addWidget(self.choice_widget)
        self.answer_input_widget.addWidget(self.fill_widget)
        self.answer_input_widget.addWidget(self.answer_widget)
        
        answer_layout.addWidget(self.answer_input_widget, stretch=1)
        
        content_layout.addWidget(answer_group)
        
        splitter.addWidget(content_widget)
        
        splitter.setSizes([150, 800])
        
        layout.addWidget(splitter, stretch=1)
        
        nav_buttons_layout = QHBoxLayout()
        
        self.prev_btn = QPushButton("⬅️ 上一题")
        self.prev_btn.setObjectName("secondaryButton")
        self.prev_btn.setEnabled(False)
        self.prev_btn.clicked.connect(self._prev_question)
        nav_buttons_layout.addWidget(self.prev_btn)
        
        self.save_btn = QPushButton("💾 保存答案")
        self.save_btn.setObjectName("successButton")
        self.save_btn.clicked.connect(self._save_current_answer)
        nav_buttons_layout.addWidget(self.save_btn)
        
        self.next_btn = QPushButton("下一题 ➡️")
        self.next_btn.setObjectName("primaryButton")
        self.next_btn.clicked.connect(self._next_question)
        nav_buttons_layout.addWidget(self.next_btn)
        
        self.submit_btn = QPushButton("🏁 交卷")
        self.submit_btn.setObjectName("dangerButton")
        self.submit_btn.clicked.connect(self._submit_exam)
        nav_buttons_layout.addWidget(self.submit_btn)
        
        layout.addLayout(nav_buttons_layout)
    
    def _start_timer(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_time)
        self.timer.start(1000)
    
    def _update_time(self):
        self.remaining_time -= 1
        
        minutes = self.remaining_time // 60
        seconds = self.remaining_time % 60
        
        self.time_label.setText(f"⏱️ 剩余时间: {minutes:02d}:{seconds:02d}")
        self.setWindowTitle(f"模拟考试 - 剩余时间: {minutes:02d}:{seconds:02d}")
        
        if self.remaining_time <= 300:
            self.time_label.setStyleSheet("color: #F44336; font-weight: bold;")
        
        if self.remaining_time <= 0:
            self.timer.stop()
            self._time_up()
    
    def _start_exam_record(self):
        try:
            self.exam_record_id = self.practice_dao.start_exam(self.paper_id)
        except Exception as e:
            print(f"创建考试记录失败: {e}")
    
    def _show_question(self, index: int):
        if index < 0 or index >= len(self.questions):
            return
        
        self.current_index = index
        question = self.questions[index]
        
        self.progress_label.setText(f"题目 {index + 1} / {len(self.questions)}")
        self.progress_bar.setValue(index + 1)
        
        self.prev_btn.setEnabled(index > 0)
        
        if index == len(self.questions) - 1:
            self.next_btn.setEnabled(False)
        else:
            self.next_btn.setEnabled(True)
        
        self.question_list.setCurrentRow(index)
        
        self.question_display.set_question(question, show_answer=False, show_analysis=False)
        
        q_type = question['question_type']
        
        for btn in self.choice_buttons:
            btn.setParent(None)
        self.choice_buttons.clear()
        
        while self.choice_button_group.buttons():
            btn = self.choice_button_group.buttons()[0]
            self.choice_button_group.removeButton(btn)
        
        if q_type == 'choice':
            self.answer_input_widget.setCurrentWidget(self.choice_widget)
            
            options = question.get('options') or []
            
            for i, option in enumerate(options):
                label = chr(65 + i)
                btn = QRadioButton(f"{label}. {option}")
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                self.choice_button_group.addButton(btn, i)
                self.choice_widget.layout().addWidget(btn)
                self.choice_buttons.append(btn)
            
            self.choice_widget.layout().addStretch()
            
            if self.current_index in self.answers:
                ans = self.answers[self.current_index].get('answer', '')
                for btn in self.choice_buttons:
                    if btn.text().startswith(ans + '.'):
                        btn.setChecked(True)
                        break
        
        elif q_type == 'fill':
            self.answer_input_widget.setCurrentWidget(self.fill_widget)
            
            if self.current_index in self.answers:
                self.fill_answer_edit.setText(self.answers[self.current_index].get('answer', ''))
            else:
                self.fill_answer_edit.clear()
        
        else:
            self.answer_input_widget.setCurrentWidget(self.answer_widget)
            
            if self.current_index in self.answers:
                self.answer_text_edit.setPlainText(self.answers[self.current_index].get('answer', ''))
            else:
                self.answer_text_edit.clear()
    
    def _get_current_answer(self) -> str:
        question = self.questions[self.current_index]
        q_type = question['question_type']
        
        if q_type == 'choice':
            checked_btn = self.choice_button_group.checkedButton()
            if checked_btn:
                text = checked_btn.text()
                return text.split('.')[0] if '.' in text else ''
            return ""
        
        elif q_type == 'fill':
            return self.fill_answer_edit.text().strip()
        
        else:
            return self.answer_text_edit.toPlainText().strip()
    
    def _save_current_answer(self):
        question = self.questions[self.current_index]
        user_answer = self._get_current_answer()
        
        correct_answer = question.get('answer', '')
        is_correct = self._check_answer(user_answer, correct_answer, question['question_type'])
        
        self.answers[self.current_index] = {
            'question_id': question['id'],
            'answer': user_answer,
            'correct_answer': correct_answer,
            'is_correct': is_correct,
            'score': question.get('score', 10) if is_correct else 0
        }
        
        item = self.question_list.item(self.current_index)
        if item:
            if user_answer:
                item.setBackground(Qt.GlobalColor.lightGreen)
            else:
                item.setBackground(Qt.GlobalColor.white)
        
        self._show_message_box("答案已保存", "保存成功", "information")
    
    def _check_answer(self, user_answer: str, correct_answer: str, q_type: str) -> bool:
        if not user_answer:
            return False
        
        user = user_answer.strip().lower()
        correct = correct_answer.strip().lower()
        
        if q_type == 'choice':
            return user == correct
        
        return user == correct
    
    def _on_nav_item_clicked(self, item: QListWidgetItem):
        index = item.data(Qt.ItemDataRole.UserRole)
        self._show_question(index)
    
    def _prev_question(self):
        if self.current_index > 0:
            self._show_question(self.current_index - 1)
    
    def _next_question(self):
        if self.current_index < len(self.questions) - 1:
            self._show_question(self.current_index + 1)
    
    def _time_up(self):
        reply = self._show_message_box(
            "考试时间已到！是否立即交卷？",
            "时间到",
            "question"
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self._final_submit()
    
    def _submit_exam(self):
        unanswered = sum(1 for i in range(len(self.questions)) if i not in self.answers)
        
        if unanswered > 0:
            reply = self._show_message_box(
                f"还有 {unanswered} 道题未作答。确定要交卷吗？",
                "确认交卷",
                "question"
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                return
        
        self._final_submit()
    
    def _final_submit(self):
        self.timer.stop()
        
        total_score = sum(q.get('score', 10) for q in self.questions)
        score = sum(
            a.get('score', 0)
            for a in self.answers.values()
            if a.get('is_correct', False)
        )
        
        duration_used = self.duration * 60 - self.remaining_time
        
        try:
            if self.exam_record_id:
                self.practice_dao.end_exam(
                    self.exam_record_id,
                    total_score=total_score,
                    score=score,
                    duration_used=duration_used
                )
                
                for answer_data in self.answers.values():
                    self.practice_dao.add_exam_answer(
                        exam_record_id=self.exam_record_id,
                        question_id=answer_data['question_id'],
                        user_answer=answer_data['answer'],
                        is_correct=answer_data['is_correct'],
                        score=answer_data.get('score', 0)
                    )
        
        except Exception as e:
            print(f"保存考试结果失败: {e}")
        
        dialog = ExamResultDialog(
            self,
            total=len(self.questions),
            correct=sum(1 for a in self.answers.values() if a.get('is_correct', False)),
            wrong=len(self.answers) - sum(1 for a in self.answers.values() if a.get('is_correct', False)),
            score=score,
            total_score=total_score,
            answers=self.answers,
            questions=self.questions
        )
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


class ExamResultDialog(QDialog):
    def __init__(self, parent=None, total: int = 0, correct: int = 0,
                 wrong: int = 0, score: float = 0, total_score: float = 100,
                 answers: Dict = None, questions: List = None):
        super().__init__(parent)
        
        self.total = total
        self.correct = correct
        self.wrong = wrong
        self.score = score
        self.total_score = total_score
        self.answers = answers or {}
        self.questions = questions or []
        
        self.setWindowTitle("考试结果")
        self.setMinimumSize(600, 500)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        score_group = QGroupBox("考试成绩")
        score_layout = QVBoxLayout(score_group)
        
        score_text = f"{self.score:.1f} / {self.total_score:.1f}"
        score_label = QLabel(score_text)
        score_label.setFont(QFont("Microsoft YaHei", 36, QFont.Weight.Bold))
        score_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        percentage = self.score / self.total_score * 100 if self.total_score > 0 else 0
        
        if percentage >= 90:
            score_label.setStyleSheet("color: #4CAF50;")
        elif percentage >= 60:
            score_label.setStyleSheet("color: #FF9800;")
        else:
            score_label.setStyleSheet("color: #F44336;")
        
        score_layout.addWidget(score_label)
        
        percentage_label = QLabel(f"得分率: {percentage:.1f}%")
        percentage_label.setFont(QFont("Microsoft YaHei", 14))
        percentage_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        score_layout.addWidget(percentage_label)
        
        layout.addWidget(score_group)
        
        stats_group = QGroupBox("答题统计")
        stats_layout = QGridLayout(stats_group)
        
        stats_layout.addWidget(QLabel("总题数:"), 0, 0)
        total_label = QLabel(str(self.total))
        total_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        stats_layout.addWidget(total_label, 0, 1)
        
        stats_layout.addWidget(QLabel("正确:"), 0, 2)
        correct_label = QLabel(str(self.correct))
        correct_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #388E3C;")
        stats_layout.addWidget(correct_label, 0, 3)
        
        stats_layout.addWidget(QLabel("错误:"), 1, 0)
        wrong_label = QLabel(str(self.wrong))
        wrong_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #F44336;")
        stats_layout.addWidget(wrong_label, 1, 1)
        
        unanswered = self.total - len(self.answers)
        stats_layout.addWidget(QLabel("未答:"), 1, 2)
        unanswered_label = QLabel(str(unanswered))
        unanswered_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #757575;")
        stats_layout.addWidget(unanswered_label, 1, 3)
        
        layout.addWidget(stats_group)
        
        if self.wrong > 0:
            wrong_group = QGroupBox("错题回顾")
            wrong_layout = QVBoxLayout(wrong_group)
            
            wrong_text = QTextEdit()
            wrong_text.setReadOnly(True)
            
            html_content = """
            <style>
                body { font-family: 'Microsoft YaHei', sans-serif; padding: 10px; }
                .wrong-item { margin-bottom: 20px; padding: 15px; border: 1px solid #FFCDD2; border-radius: 5px; background-color: #FFEBEE; }
                .question { font-weight: bold; margin-bottom: 10px; }
                .user-answer { color: #F44336; }
                .correct-answer { color: #388E3C; }
            </style>
            <body>
            """
            
            for idx, answer_data in self.answers.items():
                if not answer_data.get('is_correct', False):
                    question = self.questions[idx] if idx < len(self.questions) else None
                    if question:
                        html_content += f"""
                        <div class="wrong-item">
                            <div class="question">第 {idx + 1} 题: {question['content'][:50]}...</div>
                            <p class="user-answer">❌ 您的答案: {answer_data.get('answer', '未作答')}</p>
                            <p class="correct-answer">✅ 正确答案: {answer_data.get('correct_answer', '')}</p>
                        </div>
                        """
            
            html_content += "</body>"
            
            wrong_text.setHtml(html_content)
            wrong_layout.addWidget(wrong_text)
            
            layout.addWidget(wrong_group, stretch=1)
        
        close_btn = QPushButton("关闭")
        close_btn.setObjectName("primaryButton")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)


class ExamResultDetailDialog(QDialog):
    def __init__(self, parent=None, answers: List[Dict] = None):
        super().__init__(parent)
        
        self.answers = answers or []
        
        self.setWindowTitle("考试详情")
        self.setMinimumSize(700, 500)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        detail_text = QTextEdit()
        detail_text.setReadOnly(True)
        
        html_content = """
        <style>
            body { font-family: 'Microsoft YaHei', sans-serif; padding: 15px; }
            .item { margin-bottom: 20px; padding: 15px; border: 1px solid #E0E0E0; border-radius: 5px; }
            .correct { background-color: #E8F5E9; border-color: #A5D6A7; }
            .wrong { background-color: #FFEBEE; border-color: #FFCDD2; }
            .user-answer { color: #F44336; }
            .correct-answer { color: #388E3C; }
        </style>
        <body>
        <h2 style="text-align: center; color: #1976D2;">考试答题详情</h2>
        """
        
        for i, answer in enumerate(self.answers):
            is_correct = answer.get('is_correct', 0) == 1
            css_class = "correct" if is_correct else "wrong"
            status = "✅ 正确" if is_correct else "❌ 错误"
            
            html_content += f"""
            <div class="item {css_class}">
                <h3>第 {i + 1} 题 - {status} (得分: {answer.get('score', 0)})</h3>
                <p><strong>您的答案:</strong> <span class="user-answer">{answer.get('user_answer', '未作答')}</span></p>
                <p><strong>正确答案:</strong> <span class="correct-answer">{answer.get('answer', '')}</span></p>
            </div>
            """
        
        html_content += "</body>"
        
        detail_text.setHtml(html_content)
        layout.addWidget(detail_text, stretch=1)
        
        close_btn = QPushButton("关闭")
        close_btn.setObjectName("primaryButton")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
