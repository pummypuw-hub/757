import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, Optional
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from .styles import Styles
from src.database.database import init_database

from .pages.home_page import HomePage
from .pages.question_page import QuestionPage
from .pages.category_page import CategoryPage


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("高中数学题库管理系统")
        self.geometry("1400x900")
        self.minsize(1200, 800)
        
        self.configure(bg=Styles.BACKGROUND_COLOR)
        
        init_database()
        
        self.pages: Dict[str, tk.Frame] = {}
        self.nav_buttons: Dict[str, tk.Button] = {}
        self.current_page_name: Optional[str] = None
        
        self._init_ui()
        
        self.show_page("home")
    
    def _init_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        sidebar = self._create_sidebar()
        sidebar.grid(row=0, column=0, sticky=tk.NS)
        
        self.content_frame = tk.Frame(self, bg=Styles.BACKGROUND_COLOR)
        self.content_frame.grid(row=0, column=1, sticky=tk.NSEW)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        self.page_container = tk.Frame(self.content_frame, bg=Styles.BACKGROUND_COLOR)
        self.page_container.grid(row=0, column=0, sticky=tk.NSEW, padx=20, pady=20)
        self.page_container.grid_columnconfigure(0, weight=1)
        self.page_container.grid_rowconfigure(0, weight=1)
    
    def _create_sidebar(self) -> tk.Frame:
        sidebar_frame = tk.Frame(self, bg=Styles.SURFACE_COLOR, width=220)
        sidebar_frame.grid_propagate(False)
        
        logo_frame = tk.Frame(sidebar_frame, bg=Styles.PRIMARY_COLOR)
        logo_frame.pack(fill=tk.X)
        
        logo_label = tk.Label(
            logo_frame,
            text="📐 数学题库",
            font=(Styles.FONT_FAMILY, 16, "bold"),
            fg="white",
            bg=Styles.PRIMARY_COLOR,
            pady=20
        )
        logo_label.pack()
        
        spacer = tk.Frame(sidebar_frame, bg=Styles.SURFACE_COLOR, height=20)
        spacer.pack()
        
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
            btn = tk.Button(
                sidebar_frame,
                text=text,
                font=(Styles.FONT_FAMILY, 11),
                bg=Styles.SURFACE_COLOR,
                fg=Styles.TEXT_PRIMARY,
                anchor=tk.W,
                padx=20,
                pady=12,
                relief=tk.FLAT,
                cursor="hand2",
                command=lambda pk=page_key: self.show_page(pk)
            )
            btn.pack(fill=tk.X)
            
            btn.bind("<Enter>", lambda e, b=btn: self._on_nav_hover(b, True))
            btn.bind("<Leave>", lambda e, b=btn: self._on_nav_hover(b, False))
            
            self.nav_buttons[name] = btn
        
        return sidebar_frame
    
    def _on_nav_hover(self, button: tk.Button, is_hover: bool):
        page_key = None
        for key, btn in self.nav_buttons.items():
            if btn == button:
                page_key = key
                break
        
        if page_key == self.current_page_name:
            return
        
        if is_hover:
            button.config(bg=Styles.PRIMARY_LIGHT)
        else:
            button.config(bg=Styles.SURFACE_COLOR)
    
    def _get_or_create_page(self, page_name: str) -> Optional[tk.Frame]:
        if page_name in self.pages:
            return self.pages[page_name]
        
        try:
            if page_name == "home":
                page = HomePage(self.page_container)
            elif page_name == "question":
                page = QuestionPage(self.page_container)
            elif page_name == "category":
                page = CategoryPage(self.page_container)
            else:
                page = self._create_placeholder_page(page_name)
            
            self.pages[page_name] = page
            page.grid(row=0, column=0, sticky=tk.NSEW)
            
            return page
        except Exception as e:
            print(f"创建页面失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _create_placeholder_page(self, page_name: str) -> tk.Frame:
        page = tk.Frame(self.page_container, bg=Styles.BACKGROUND_COLOR)
        
        content_frame = tk.Frame(page, bg=Styles.SURFACE_COLOR, relief=tk.SOLID, bd=1)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        inner = tk.Frame(content_frame, bg=Styles.SURFACE_COLOR)
        inner.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        page_names = {
            "paper": "📄 组卷管理",
            "practice": "📚 练习模块",
            "exam": "⏱️ 模拟考试",
            "import_export": "📊 导入导出",
            "statistics": "📈 统计分析"
        }
        
        title_label = tk.Label(
            inner,
            text=page_names.get(page_name, page_name),
            font=(Styles.FONT_FAMILY, 18, "bold"),
            fg=Styles.PRIMARY_COLOR,
            bg=Styles.SURFACE_COLOR
        )
        title_label.pack(anchor=tk.W)
        
        desc_label = tk.Label(
            inner,
            text="该功能正在开发中，敬请期待...",
            font=(Styles.FONT_FAMILY, 12),
            fg=Styles.TEXT_SECONDARY,
            bg=Styles.SURFACE_COLOR
        )
        desc_label.pack(anchor=tk.W, pady=(20, 0))
        
        return page
    
    def show_page(self, page_name: str):
        for name, btn in self.nav_buttons.items():
            if name == page_name:
                btn.config(
                    bg=Styles.PRIMARY_LIGHT,
                    fg=Styles.PRIMARY_COLOR,
                    font=(Styles.FONT_FAMILY, 11, "bold")
                )
            else:
                btn.config(
                    bg=Styles.SURFACE_COLOR,
                    fg=Styles.TEXT_PRIMARY,
                    font=(Styles.FONT_FAMILY, 11)
                )
        
        page = self._get_or_create_page(page_name)
        if page:
            page.tkraise()
            self.current_page_name = page_name
            
            if hasattr(page, 'refresh'):
                try:
                    page.refresh()
                except Exception as e:
                    print(f"刷新页面失败: {e}")
        
        print(f"切换到页面: {page_name}")
    
    def on_closing(self):
        from src.database.database import Database
        try:
            Database.close_connection()
        except:
            pass
        print("应用程序关闭")
        self.destroy()
