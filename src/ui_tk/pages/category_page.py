import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, List, Dict, Any
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from .base_page import BasePage
from ..styles import Styles
from src.database.category_dao import CategoryDAO
from config import KNOWLEDGE_POINTS, GRADES, DIFFICULTY_LEVELS


class CategoryPage(BasePage):
    def __init__(self, parent: tk.Widget = None):
        super().__init__(parent, "📂 题库分类")
        
        self.category_dao = CategoryDAO()
        
        self._setup_content()
    
    def _setup_content(self):
        content_layout = tk.Frame(self.content_frame, bg=Styles.SURFACE_COLOR)
        content_layout.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        paned_window = tk.PanedWindow(content_layout, orient=tk.HORIZONTAL, bg=Styles.BACKGROUND_COLOR)
        paned_window.pack(fill=tk.BOTH, expand=True)
        
        left_frame = tk.Frame(paned_window, bg=Styles.SURFACE_COLOR)
        paned_window.add(left_frame, minsize=250)
        
        type_label = tk.Label(
            left_frame,
            text="分类类型",
            font=(Styles.FONT_FAMILY, 10, "bold"),
            bg=Styles.SURFACE_COLOR
        )
        type_label.pack(anchor=tk.W, padx=5, pady=(5, 0))
        
        self.type_combo = ttk.Combobox(left_frame, state="readonly")
        self.type_combo['values'] = ["知识点", "年级", "难度"]
        self.type_combo.current(0)
        self.type_combo.bind("<<ComboboxSelected>>", self._on_type_changed)
        self.type_combo.pack(fill=tk.X, padx=5, pady=5)
        
        tree_label = tk.Label(
            left_frame,
            text="分类列表",
            font=(Styles.FONT_FAMILY, 10, "bold"),
            bg=Styles.SURFACE_COLOR
        )
        tree_label.pack(anchor=tk.W, padx=5, pady=(10, 0))
        
        columns = ("ID", "名称", "类型")
        self.category_tree = ttk.Treeview(left_frame, columns=columns, show="headings", selectmode="browse")
        
        self.category_tree.heading("ID", text="ID")
        self.category_tree.heading("名称", text="名称")
        self.category_tree.heading("类型", text="类型")
        
        self.category_tree.column("ID", width=50)
        self.category_tree.column("名称", width=150)
        self.category_tree.column("类型", width=80)
        
        tree_scroll = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.category_tree.yview)
        self.category_tree.configure(yscrollcommand=tree_scroll.set)
        
        self.category_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.category_tree.bind("<<TreeviewSelect>>", self._on_category_selected)
        
        right_frame = tk.Frame(paned_window, bg=Styles.SURFACE_COLOR)
        paned_window.add(right_frame, minsize=350)
        
        action_frame = tk.Frame(right_frame, bg=Styles.SURFACE_COLOR)
        action_frame.pack(fill=tk.X, pady=5)
        
        self._create_button(
            action_frame,
            "➕ 添加分类",
            self._add_category,
            "primary"
        ).pack(side=tk.LEFT, padx=5)
        
        self.edit_btn = self._create_button(
            action_frame,
            "✏️ 编辑",
            self._edit_category,
            "secondary"
        )
        self.edit_btn.pack(side=tk.LEFT, padx=5)
        self.edit_btn.config(state=tk.DISABLED)
        
        self.delete_btn = self._create_button(
            action_frame,
            "🗑️ 删除",
            self._delete_category,
            "danger"
        )
        self.delete_btn.pack(side=tk.LEFT, padx=5)
        self.delete_btn.config(state=tk.DISABLED)
        
        detail_frame = tk.LabelFrame(
            right_frame,
            text="分类详情",
            font=(Styles.FONT_FAMILY, 10, "bold"),
            bg=Styles.SURFACE_COLOR,
            padx=10,
            pady=10
        )
        detail_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        form_frame = tk.Frame(detail_frame, bg=Styles.SURFACE_COLOR)
        form_frame.pack(fill=tk.X)
        
        tk.Label(form_frame, text="ID:", bg=Styles.SURFACE_COLOR).grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.id_label = tk.Label(form_frame, text="-", bg=Styles.SURFACE_COLOR)
        self.id_label.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        tk.Label(form_frame, text="名称:", bg=Styles.SURFACE_COLOR).grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.name_label = tk.Label(form_frame, text="-", bg=Styles.SURFACE_COLOR)
        self.name_label.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        tk.Label(form_frame, text="类型:", bg=Styles.SURFACE_COLOR).grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.type_label = tk.Label(form_frame, text="-", bg=Styles.SURFACE_COLOR)
        self.type_label.grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        
        tk.Label(form_frame, text="父分类:", bg=Styles.SURFACE_COLOR).grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        self.parent_label = tk.Label(form_frame, text="-", bg=Styles.SURFACE_COLOR)
        self.parent_label.grid(row=3, column=1, sticky=tk.W, padx=5, pady=5)
        
        self.refresh()
    
    def _get_type_from_display(self, display: str) -> str:
        type_map = {"知识点": "knowledge", "年级": "grade", "难度": "difficulty"}
        return type_map.get(display, "knowledge")
    
    def _get_display_from_type(self, type_value: str) -> str:
        type_map = {"knowledge": "知识点", "grade": "年级", "difficulty": "难度"}
        return type_map.get(type_value, type_value)
    
    def _on_type_changed(self, event=None):
        self.refresh()
    
    def _update_tree(self):
        for item in self.category_tree.get_children():
            self.category_tree.delete(item)
        
        display_type = self.type_combo.get()
        type_value = self._get_type_from_display(display_type)
        
        try:
            categories = self.category_dao.get_categories_by_type(type_value)
            
            for category in categories:
                self.category_tree.insert("", tk.END, values=(
                    category['id'],
                    category['name'],
                    self._get_display_from_type(category['category_type'])
                ))
        except Exception as e:
            print(f"加载分类失败: {e}")
    
    def _on_category_selected(self, event=None):
        selection = self.category_tree.selection()
        if not selection:
            return
        
        item = selection[0]
        values = self.category_tree.item(item, 'values')
        if not values:
            return
        
        category_id = int(values[0])
        self.current_category_id = category_id
        
        self.edit_btn.config(state=tk.NORMAL)
        self.delete_btn.config(state=tk.NORMAL)
        
        try:
            category = self.category_dao.get_category_by_id(category_id)
            if category:
                self.id_label.config(text=str(category['id']))
                self.name_label.config(text=category['name'])
                self.type_label.config(text=self._get_display_from_type(category['category_type']))
                self.parent_label.config(text=str(category['parent_id']) if category['parent_id'] else "无")
        except Exception as e:
            print(f"加载分类详情失败: {e}")
    
    def _add_category(self):
        dialog = CategoryDialog(self, is_edit=False)
        if dialog.result:
            try:
                data = dialog.get_data()
                category_id = self.category_dao.add_category(**data)
                self.show_message(f"分类添加成功！ID: {category_id}", "成功", "information")
                self.refresh()
            except Exception as e:
                self.show_message(f"添加分类失败: {str(e)}", "错误", "critical")
    
    def _edit_category(self):
        if not hasattr(self, 'current_category_id') or not self.current_category_id:
            return
        
        try:
            category = self.category_dao.get_category_by_id(self.current_category_id)
            if not category:
                self.show_message("分类不存在", "错误", "critical")
                return
            
            dialog = CategoryDialog(self, is_edit=True, category=category)
            if dialog.result:
                data = dialog.get_data()
                self.category_dao.update_category(self.current_category_id, **data)
                self.show_message("分类更新成功！", "成功", "information")
                self.refresh()
        except Exception as e:
            self.show_message(f"更新分类失败: {str(e)}", "错误", "critical")
    
    def _delete_category(self):
        if not hasattr(self, 'current_category_id') or not self.current_category_id:
            return
        
        if self.show_confirm_dialog("确定要删除这个分类吗？此操作不可恢复。"):
            try:
                if self.category_dao.delete_category(self.current_category_id):
                    self.show_message("分类删除成功！", "成功", "information")
                    self.refresh()
                else:
                    self.show_message("分类不存在", "错误", "critical")
            except Exception as e:
                self.show_message(f"删除分类失败: {str(e)}", "错误", "critical")
    
    def refresh(self):
        self._update_tree()
        self.edit_btn.config(state=tk.DISABLED)
        self.delete_btn.config(state=tk.DISABLED)
        self.id_label.config(text="-")
        self.name_label.config(text="-")
        self.type_label.config(text="-")
        self.parent_label.config(text="-")


class CategoryDialog:
    def __init__(self, parent: tk.Widget, is_edit: bool = False, category: Optional[Dict[str, Any]] = None):
        self.parent = parent
        self.is_edit = is_edit
        self.category = category
        self.result = False
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("编辑分类" if is_edit else "添加分类")
        self.dialog.geometry("400x250")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self._setup_ui()
        
        if is_edit and category:
            self._load_data()
        
        self.dialog.wait_window()
    
    def _setup_ui(self):
        main_frame = tk.Frame(self.dialog, bg=Styles.SURFACE_COLOR)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        form_frame = tk.Frame(main_frame, bg=Styles.SURFACE_COLOR)
        form_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(form_frame, text="分类名称:", bg=Styles.SURFACE_COLOR).grid(row=0, column=0, sticky=tk.W, padx=5, pady=10)
        self.name_edit = tk.Entry(form_frame, width=30)
        self.name_edit.grid(row=0, column=1, sticky=tk.W, padx=5, pady=10)
        
        tk.Label(form_frame, text="分类类型:", bg=Styles.SURFACE_COLOR).grid(row=1, column=0, sticky=tk.W, padx=5, pady=10)
        self.type_combo = ttk.Combobox(form_frame, state="readonly", width=27)
        self.type_combo['values'] = ["知识点", "年级", "难度"]
        self.type_combo.current(0)
        self.type_combo.grid(row=1, column=1, sticky=tk.W, padx=5, pady=10)
        
        button_frame = tk.Frame(main_frame, bg=Styles.SURFACE_COLOR)
        button_frame.pack(fill=tk.X, pady=20)
        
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
    
    def _get_type_from_display(self, display: str) -> str:
        type_map = {"知识点": "knowledge", "年级": "grade", "难度": "difficulty"}
        return type_map.get(display, "knowledge")
    
    def _get_display_from_type(self, type_value: str) -> str:
        type_map = {"knowledge": "知识点", "grade": "年级", "difficulty": "难度"}
        return type_map.get(type_value, type_value)
    
    def _load_data(self):
        if not self.category:
            return
        
        if self.category.get('name'):
            self.name_edit.insert(0, self.category['name'])
        
        if self.category.get('category_type'):
            display_type = self._get_display_from_type(self.category['category_type'])
            self.type_combo.set(display_type)
    
    def get_data(self) -> Dict[str, Any]:
        return {
            'name': self.name_edit.get().strip(),
            'category_type': self._get_type_from_display(self.type_combo.get()),
            'parent_id': None
        }
    
    def _on_ok(self):
        if not self.name_edit.get().strip():
            messagebox.showwarning("警告", "请输入分类名称")
            return
        
        self.result = True
        self.dialog.destroy()
    
    def _on_cancel(self):
        self.result = False
        self.dialog.destroy()
