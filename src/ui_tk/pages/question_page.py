import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, List, Dict, Any
from pathlib import Path
import json

import sys
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from .base_page import BasePage
from ..styles import Styles
from src.database.question_dao import QuestionDAO
from config import QUESTION_TYPES, DIFFICULTY_LEVELS, GRADES, KNOWLEDGE_POINTS


class QuestionPage(BasePage):
    def __init__(self, parent: tk.Widget = None):
        super().__init__(parent, "📝 题目管理")
        
        self.question_dao = QuestionDAO()
        self.current_question_id: Optional[int] = None
        self.questions: List[Dict[str, Any]] = []
        
        self._setup_content()
    
    def _setup_content(self):
        content_layout = tk.Frame(self.content_frame, bg=Styles.SURFACE_COLOR)
        content_layout.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        filter_frame = tk.LabelFrame(
            content_layout,
            text="搜索筛选",
            font=(Styles.FONT_FAMILY, 10, "bold"),
            bg=Styles.SURFACE_COLOR,
            padx=10,
            pady=10
        )
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        filter_grid = tk.Frame(filter_frame, bg=Styles.SURFACE_COLOR)
        filter_grid.pack(fill=tk.X)
        
        tk.Label(filter_grid, text="关键词:", bg=Styles.SURFACE_COLOR).grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.keyword_edit = tk.Entry(filter_grid, width=30)
        self.keyword_edit.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        tk.Label(filter_grid, text="题型:", bg=Styles.SURFACE_COLOR).grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        self.type_combo = ttk.Combobox(filter_grid, state="readonly", width=15)
        self.type_combo['values'] = ["全部"] + list(QUESTION_TYPES.values())
        self.type_combo.current(0)
        self.type_combo.grid(row=0, column=3, sticky=tk.W, padx=5, pady=5)
        
        tk.Label(filter_grid, text="难度:", bg=Styles.SURFACE_COLOR).grid(row=0, column=4, sticky=tk.W, padx=5, pady=5)
        self.difficulty_combo = ttk.Combobox(filter_grid, state="readonly", width=15)
        self.difficulty_combo['values'] = ["全部"] + list(DIFFICULTY_LEVELS.values())
        self.difficulty_combo.current(0)
        self.difficulty_combo.grid(row=0, column=5, sticky=tk.W, padx=5, pady=5)
        
        tk.Label(filter_grid, text="知识点:", bg=Styles.SURFACE_COLOR).grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.knowledge_combo = ttk.Combobox(filter_grid, state="readonly", width=15)
        self.knowledge_combo['values'] = ["全部"] + list(KNOWLEDGE_POINTS.values())
        self.knowledge_combo.current(0)
        self.knowledge_combo.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        tk.Label(filter_grid, text="年级:", bg=Styles.SURFACE_COLOR).grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        self.grade_combo = ttk.Combobox(filter_grid, state="readonly", width=15)
        self.grade_combo['values'] = ["全部"] + list(GRADES.values())
        self.grade_combo.current(0)
        self.grade_combo.grid(row=1, column=3, sticky=tk.W, padx=5, pady=5)
        
        button_frame = tk.Frame(filter_grid, bg=Styles.SURFACE_COLOR)
        button_frame.grid(row=1, column=4, columnspan=3, sticky=tk.W, padx=5, pady=5)
        
        self._create_button(
            button_frame,
            "🔍 搜索",
            self._search_questions,
            "primary"
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self._create_button(
            button_frame,
            "🔄 重置",
            self._reset_filters,
            "secondary"
        ).pack(side=tk.LEFT)
        
        action_frame = tk.Frame(content_layout, bg=Styles.SURFACE_COLOR)
        action_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.add_btn = self._create_button(
            action_frame,
            "➕ 添加题目",
            self._add_question,
            "primary"
        )
        self.add_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.edit_btn = self._create_button(
            action_frame,
            "✏️ 编辑",
            self._edit_question,
            "secondary"
        )
        self.edit_btn.pack(side=tk.LEFT, padx=(0, 10))
        self.edit_btn.config(state=tk.DISABLED)
        
        self.delete_btn = self._create_button(
            action_frame,
            "🗑️ 删除",
            self._delete_question,
            "danger"
        )
        self.delete_btn.pack(side=tk.LEFT, padx=(0, 10))
        self.delete_btn.config(state=tk.DISABLED)
        
        self.view_btn = self._create_button(
            action_frame,
            "👁️ 预览",
            self._preview_question,
            "secondary"
        )
        self.view_btn.pack(side=tk.LEFT)
        self.view_btn.config(state=tk.DISABLED)
        
        paned_window = tk.PanedWindow(content_layout, orient=tk.HORIZONTAL, bg=Styles.BACKGROUND_COLOR)
        paned_window.pack(fill=tk.BOTH, expand=True)
        
        left_frame = tk.Frame(paned_window, bg=Styles.SURFACE_COLOR)
        paned_window.add(left_frame, minsize=500)
        
        columns = ("ID", "题型", "难度", "知识点", "年级", "内容预览", "创建时间")
        self.question_tree = ttk.Treeview(left_frame, columns=columns, show="headings", selectmode="browse")
        
        self.question_tree.heading("ID", text="ID")
        self.question_tree.heading("题型", text="题型")
        self.question_tree.heading("难度", text="难度")
        self.question_tree.heading("知识点", text="知识点")
        self.question_tree.heading("年级", text="年级")
        self.question_tree.heading("内容预览", text="内容预览")
        self.question_tree.heading("创建时间", text="创建时间")
        
        self.question_tree.column("ID", width=60)
        self.question_tree.column("题型", width=80)
        self.question_tree.column("难度", width=60)
        self.question_tree.column("知识点", width=100)
        self.question_tree.column("年级", width=60)
        self.question_tree.column("内容预览", width=300)
        self.question_tree.column("创建时间", width=150)
        
        tree_scroll = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.question_tree.yview)
        self.question_tree.configure(yscrollcommand=tree_scroll.set)
        
        self.question_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.question_tree.bind("<<TreeviewSelect>>", self._on_question_selected)
        self.question_tree.bind("<Double-1>", self._on_question_double_clicked)
        
        right_frame = tk.Frame(paned_window, bg=Styles.SURFACE_COLOR)
        paned_window.add(right_frame, minsize=400)
        
        preview_label = tk.Label(
            right_frame,
            text="📋 题目详情",
            font=(Styles.FONT_FAMILY, 12, "bold"),
            bg=Styles.SURFACE_COLOR
        )
        preview_label.pack(anchor=tk.W, padx=10, pady=10)
        
        preview_inner, canvas, scrollbar = self._create_scrollable_frame(right_frame)
        
        self.preview_text = tk.Text(
            preview_inner,
            font=(Styles.FONT_FAMILY, 11),
            bg=Styles.SURFACE_COLOR,
            wrap=tk.WORD,
            padx=10,
            pady=10,
            relief=tk.FLAT
        )
        self.preview_text.pack(fill=tk.BOTH, expand=True)
        self.preview_text.config(state=tk.DISABLED)
        
        self.refresh()
    
    def _get_key_from_value(self, value: str, dictionary: Dict) -> Optional[str]:
        for k, v in dictionary.items():
            if v == value:
                return k
        return None
    
    def _search_questions(self):
        keyword = self.keyword_edit.get().strip() or None
        
        type_value = self.type_combo.get()
        question_type = self._get_key_from_value(type_value, QUESTION_TYPES) if type_value != "全部" else None
        
        difficulty_value = self.difficulty_combo.get()
        difficulty = self._get_key_from_value(difficulty_value, DIFFICULTY_LEVELS) if difficulty_value != "全部" else None
        
        knowledge_value = self.knowledge_combo.get()
        knowledge_point = self._get_key_from_value(knowledge_value, KNOWLEDGE_POINTS) if knowledge_value != "全部" else None
        
        grade_value = self.grade_combo.get()
        grade = self._get_key_from_value(grade_value, GRADES) if grade_value != "全部" else None
        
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
        for item in self.question_tree.get_children():
            self.question_tree.delete(item)
        
        for question in self.questions:
            content_preview = question['content'][:50] + "..." if len(question['content']) > 50 else question['content']
            
            self.question_tree.insert("", tk.END, values=(
                question['id'],
                QUESTION_TYPES.get(question['question_type'], question['question_type']),
                DIFFICULTY_LEVELS.get(question['difficulty'], question['difficulty']),
                KNOWLEDGE_POINTS.get(question['knowledge_point'], question['knowledge_point'] or '-'),
                GRADES.get(question['grade'], question['grade'] or '-'),
                content_preview,
                question['created_at']
            ))
        
        self._clear_selection()
    
    def _reset_filters(self):
        self.keyword_edit.delete(0, tk.END)
        self.type_combo.current(0)
        self.difficulty_combo.current(0)
        self.knowledge_combo.current(0)
        self.grade_combo.current(0)
        self._search_questions()
    
    def _clear_selection(self):
        self.question_tree.selection_remove(self.question_tree.selection())
        self.current_question_id = None
        self.edit_btn.config(state=tk.DISABLED)
        self.delete_btn.config(state=tk.DISABLED)
        self.view_btn.config(state=tk.DISABLED)
        
        self.preview_text.config(state=tk.NORMAL)
        self.preview_text.delete(1.0, tk.END)
        self.preview_text.config(state=tk.DISABLED)
    
    def _on_question_selected(self, event=None):
        selection = self.question_tree.selection()
        if not selection:
            return
        
        item = selection[0]
        values = self.question_tree.item(item, 'values')
        if not values:
            return
        
        question_id = int(values[0])
        self.current_question_id = question_id
        
        self.edit_btn.config(state=tk.NORMAL)
        self.delete_btn.config(state=tk.NORMAL)
        self.view_btn.config(state=tk.NORMAL)
        
        for q in self.questions:
            if q['id'] == question_id:
                self._show_question_detail(q)
                break
    
    def _on_question_double_clicked(self, event=None):
        if self.current_question_id:
            self._edit_question()
    
    def _show_question_detail(self, question: Dict[str, Any]):
        self.preview_text.config(state=tk.NORMAL)
        self.preview_text.delete(1.0, tk.END)
        
        detail_text = f"""=== 题目详情 ===
ID: {question['id']}
题型: {QUESTION_TYPES.get(question['question_type'], question['question_type'])}
难度: {DIFFICULTY_LEVELS.get(question['difficulty'], question['difficulty'])}
知识点: {KNOWLEDGE_POINTS.get(question['knowledge_point'], question['knowledge_point'] or '未设置')}
年级: {GRADES.get(question['grade'], question['grade'] or '未设置')}
章节: {question['chapter'] or '未设置'}
来源: {question['source'] or '未设置'}

=== 题目内容 ===
{question['content']}
"""
        
        if question.get('options'):
            detail_text += "\n=== 选项 ===\n"
            for i, option in enumerate(question['options']):
                label = chr(65 + i)
                detail_text += f"{label}. {option}\n"
        
        detail_text += f"\n=== 参考答案 ===\n{question['answer']}\n"
        
        if question.get('analysis'):
            detail_text += f"\n=== 题目解析 ===\n{question['analysis']}\n"
        
        self.preview_text.insert(tk.END, detail_text)
        self.preview_text.config(state=tk.DISABLED)
    
    def _add_question(self):
        dialog = QuestionDialog(self)
        if dialog.result:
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
        if dialog.result:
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
        
        if self.show_confirm_dialog("确定要删除这个题目吗？此操作不可恢复。"):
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
        dialog.wait_window()
    
    def refresh(self):
        self._search_questions()


class QuestionDialog:
    def __init__(self, parent: tk.Widget, question: Optional[Dict[str, Any]] = None):
        self.parent = parent
        self.question = question
        self.is_edit = question is not None
        self.result = False
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("编辑题目" if self.is_edit else "添加题目")
        self.dialog.geometry("700x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self._setup_ui()
        
        if self.is_edit and self.question:
            self._load_data()
        
        self.dialog.wait_window()
    
    def _setup_ui(self):
        main_frame = tk.Frame(self.dialog, bg=Styles.SURFACE_COLOR)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        canvas = tk.Canvas(main_frame, bg=Styles.SURFACE_COLOR, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Styles.SURFACE_COLOR)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        basic_frame = tk.LabelFrame(
            scrollable_frame,
            text="基本信息",
            font=(Styles.FONT_FAMILY, 10, "bold"),
            bg=Styles.SURFACE_COLOR,
            padx=10,
            pady=10
        )
        basic_frame.pack(fill=tk.X, pady=5)
        
        form_frame = tk.Frame(basic_frame, bg=Styles.SURFACE_COLOR)
        form_frame.pack(fill=tk.X)
        
        tk.Label(form_frame, text="题型:", bg=Styles.SURFACE_COLOR).grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.type_combo = ttk.Combobox(form_frame, state="readonly", width=20)
        self.type_combo['values'] = list(QUESTION_TYPES.values())
        self.type_combo.bind("<<ComboboxSelected>>", self._on_type_changed)
        self.type_combo.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        tk.Label(form_frame, text="难度:", bg=Styles.SURFACE_COLOR).grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        self.difficulty_combo = ttk.Combobox(form_frame, state="readonly", width=20)
        self.difficulty_combo['values'] = list(DIFFICULTY_LEVELS.values())
        self.difficulty_combo.grid(row=0, column=3, sticky=tk.W, padx=5, pady=5)
        
        tk.Label(form_frame, text="知识点:", bg=Styles.SURFACE_COLOR).grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.knowledge_combo = ttk.Combobox(form_frame, state="readonly", width=20)
        self.knowledge_combo['values'] = ["请选择"] + list(KNOWLEDGE_POINTS.values())
        self.knowledge_combo.current(0)
        self.knowledge_combo.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        tk.Label(form_frame, text="年级:", bg=Styles.SURFACE_COLOR).grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        self.grade_combo = ttk.Combobox(form_frame, state="readonly", width=20)
        self.grade_combo['values'] = ["请选择"] + list(GRADES.values())
        self.grade_combo.current(0)
        self.grade_combo.grid(row=1, column=3, sticky=tk.W, padx=5, pady=5)
        
        tk.Label(form_frame, text="章节:", bg=Styles.SURFACE_COLOR).grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.chapter_edit = tk.Entry(form_frame, width=23)
        self.chapter_edit.grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        
        tk.Label(form_frame, text="来源:", bg=Styles.SURFACE_COLOR).grid(row=2, column=2, sticky=tk.W, padx=5, pady=5)
        self.source_edit = tk.Entry(form_frame, width=23)
        self.source_edit.grid(row=2, column=3, sticky=tk.W, padx=5, pady=5)
        
        content_frame = tk.LabelFrame(
            scrollable_frame,
            text="题目内容 (支持LaTeX公式，如 $x^2 + y^2$)",
            font=(Styles.FONT_FAMILY, 10, "bold"),
            bg=Styles.SURFACE_COLOR,
            padx=10,
            pady=10
        )
        content_frame.pack(fill=tk.X, pady=5)
        
        self.content_edit = tk.Text(content_frame, height=5, font=(Styles.FONT_FAMILY, 10))
        self.content_edit.pack(fill=tk.X)
        
        self.options_frame = tk.LabelFrame(
            scrollable_frame,
            text="选项 (仅选择题)",
            font=(Styles.FONT_FAMILY, 10, "bold"),
            bg=Styles.SURFACE_COLOR,
            padx=10,
            pady=10
        )
        self.options_frame.pack(fill=tk.X, pady=5)
        
        options_grid = tk.Frame(self.options_frame, bg=Styles.SURFACE_COLOR)
        options_grid.pack(fill=tk.X)
        
        self.option_edits = []
        labels = ['A', 'B', 'C', 'D']
        for i, label in enumerate(labels):
            tk.Label(options_grid, text=f"{label}:", bg=Styles.SURFACE_COLOR).grid(row=i, column=0, sticky=tk.W, padx=5, pady=3)
            edit = tk.Entry(options_grid, width=50)
            edit.grid(row=i, column=1, sticky=tk.W, padx=5, pady=3)
            self.option_edits.append(edit)
        
        answer_frame = tk.LabelFrame(
            scrollable_frame,
            text="参考答案 (支持LaTeX公式)",
            font=(Styles.FONT_FAMILY, 10, "bold"),
            bg=Styles.SURFACE_COLOR,
            padx=10,
            pady=10
        )
        answer_frame.pack(fill=tk.X, pady=5)
        
        self.answer_edit = tk.Text(answer_frame, height=3, font=(Styles.FONT_FAMILY, 10))
        self.answer_edit.pack(fill=tk.X)
        
        analysis_frame = tk.LabelFrame(
            scrollable_frame,
            text="题目解析 (支持LaTeX公式，可选)",
            font=(Styles.FONT_FAMILY, 10, "bold"),
            bg=Styles.SURFACE_COLOR,
            padx=10,
            pady=10
        )
        analysis_frame.pack(fill=tk.X, pady=5)
        
        self.analysis_edit = tk.Text(analysis_frame, height=3, font=(Styles.FONT_FAMILY, 10))
        self.analysis_edit.pack(fill=tk.X)
        
        button_frame = tk.Frame(self.dialog, bg=Styles.SURFACE_COLOR)
        button_frame.pack(fill=tk.X, pady=10, padx=10)
        
        ok_btn = tk.Button(
            button_frame,
            text="确定",
            command=self._on_ok,
            **Styles.get_button_style("primary")
        )
        ok_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        cancel_btn = tk.Button(
            button_frame,
            text="取消",
            command=self._on_cancel,
            **Styles.get_button_style("secondary")
        )
        cancel_btn.pack(side=tk.RIGHT)
    
    def _on_type_changed(self, event=None):
        type_value = self.type_combo.get()
        type_key = self._get_key_from_value(type_value, QUESTION_TYPES)
        is_choice = type_key == 'choice'
        
        for edit in self.option_edits:
            if is_choice:
                edit.config(state=tk.NORMAL)
            else:
                edit.config(state=tk.DISABLED)
    
    def _get_key_from_value(self, value: str, dictionary: Dict) -> Optional[str]:
        for k, v in dictionary.items():
            if v == value:
                return k
        return None
    
    def _load_data(self):
        if not self.question:
            return
        
        type_text = QUESTION_TYPES.get(self.question['question_type'], '')
        if type_text:
            self.type_combo.set(type_text)
        
        difficulty_text = DIFFICULTY_LEVELS.get(self.question['difficulty'], '')
        if difficulty_text:
            self.difficulty_combo.set(difficulty_text)
        
        knowledge_text = KNOWLEDGE_POINTS.get(self.question['knowledge_point'], '')
        if knowledge_text:
            self.knowledge_combo.set(knowledge_text)
        
        grade_text = GRADES.get(self.question['grade'], '')
        if grade_text:
            self.grade_combo.set(grade_text)
        
        if self.question.get('chapter'):
            self.chapter_edit.insert(0, self.question['chapter'])
        
        if self.question.get('source'):
            self.source_edit.insert(0, self.question['source'])
        
        self.content_edit.insert(tk.END, self.question['content'])
        
        options = self.question.get('options') or []
        for i, edit in enumerate(self.option_edits):
            if i < len(options):
                edit.insert(0, options[i])
        
        self.answer_edit.insert(tk.END, self.question['answer'])
        
        if self.question.get('analysis'):
            self.analysis_edit.insert(tk.END, self.question['analysis'])
        
        self._on_type_changed()
    
    def get_data(self) -> Dict[str, Any]:
        type_value = self.type_combo.get()
        question_type = self._get_key_from_value(type_value, QUESTION_TYPES)
        
        difficulty_value = self.difficulty_combo.get()
        difficulty = self._get_key_from_value(difficulty_value, DIFFICULTY_LEVELS)
        
        knowledge_value = self.knowledge_combo.get()
        knowledge_point = self._get_key_from_value(knowledge_value, KNOWLEDGE_POINTS) if knowledge_value != "请选择" else None
        
        grade_value = self.grade_combo.get()
        grade = self._get_key_from_value(grade_value, GRADES) if grade_value != "请选择" else None
        
        data = {
            'content': self.content_edit.get(1.0, tk.END).strip(),
            'question_type': question_type,
            'difficulty': difficulty,
            'answer': self.answer_edit.get(1.0, tk.END).strip(),
            'knowledge_point': knowledge_point,
            'grade': grade,
            'chapter': self.chapter_edit.get().strip() or None,
            'source': self.source_edit.get().strip() or None,
            'analysis': self.analysis_edit.get(1.0, tk.END).strip() or None,
        }
        
        if question_type == 'choice':
            options = []
            for edit in self.option_edits:
                opt = edit.get().strip()
                if opt:
                    options.append(opt)
            data['options'] = options if options else None
        else:
            data['options'] = None
        
        return data
    
    def _on_ok(self):
        if not self.type_combo.get():
            messagebox.showwarning("警告", "请选择题型")
            return
        
        if not self.difficulty_combo.get():
            messagebox.showwarning("警告", "请选择难度")
            return
        
        if not self.content_edit.get(1.0, tk.END).strip():
            messagebox.showwarning("警告", "请输入题目内容")
            return
        
        if not self.answer_edit.get(1.0, tk.END).strip():
            messagebox.showwarning("警告", "请输入参考答案")
            return
        
        self.result = True
        self.dialog.destroy()
    
    def _on_cancel(self):
        self.result = False
        self.dialog.destroy()


class QuestionPreviewDialog:
    def __init__(self, parent: tk.Widget, question: Dict[str, Any]):
        self.parent = parent
        self.question = question
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("题目预览")
        self.dialog.geometry("600x500")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self._setup_ui()
        
        self.dialog.wait_window()
    
    def _setup_ui(self):
        main_frame = tk.Frame(self.dialog, bg=Styles.SURFACE_COLOR)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_frame = tk.Frame(main_frame, bg=Styles.SURFACE_COLOR)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        self.preview_text = tk.Text(
            text_frame,
            font=(Styles.FONT_FAMILY, 11),
            bg=Styles.SURFACE_COLOR,
            wrap=tk.WORD,
            padx=15,
            pady=15
        )
        
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.preview_text.yview)
        self.preview_text.configure(yscrollcommand=scrollbar.set)
        
        self.preview_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self._show_question()
        
        button_frame = tk.Frame(self.dialog, bg=Styles.SURFACE_COLOR)
        button_frame.pack(fill=tk.X, pady=10)
        
        close_btn = tk.Button(
            button_frame,
            text="关闭",
            command=self.dialog.destroy,
            **Styles.get_button_style("secondary")
        )
        close_btn.pack(side=tk.RIGHT, padx=10)
    
    def _show_question(self):
        if not self.question:
            return
        
        preview_text = f"""
=== 题目预览 ===

【基本信息】
题型：{QUESTION_TYPES.get(self.question['question_type'], '-')}
难度：{DIFFICULTY_LEVELS.get(self.question['difficulty'], '-')}
知识点：{KNOWLEDGE_POINTS.get(self.question['knowledge_point'], self.question['knowledge_point'] or '未设置')}
年级：{GRADES.get(self.question['grade'], self.question['grade'] or '未设置')}

【题目内容】
{self.question['content']}

"""
        
        if self.question.get('options'):
            preview_text += "【选项】\n"
            for i, option in enumerate(self.question['options']):
                label = chr(65 + i)
                preview_text += f"{label}. {option}\n"
            preview_text += "\n"
        
        preview_text += f"""【参考答案】
{self.question['answer']}

"""
        
        if self.question.get('analysis'):
            preview_text += f"""【题目解析】
{self.question['analysis']}
"""
        
        self.preview_text.insert(tk.END, preview_text)
        self.preview_text.config(state=tk.DISABLED)
