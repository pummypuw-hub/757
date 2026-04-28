import tkinter as tk
from tkinter import ttk
from typing import Optional
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from .base_page import BasePage
from ..styles import Styles
from src.database.question_dao import QuestionDAO
from src.database.paper_dao import PaperDAO
from src.database.practice_dao import PracticeDAO


class HomePage(BasePage):
    def __init__(self, parent: tk.Widget = None):
        super().__init__(parent, "📊 系统概览")
        
        self.question_dao = QuestionDAO()
        self.paper_dao = PaperDAO()
        self.practice_dao = PracticeDAO()
        
        self._setup_content()
    
    def _setup_content(self):
        content_layout = tk.Frame(self.content_frame, bg=Styles.SURFACE_COLOR)
        content_layout.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        welcome_frame = tk.Frame(
            content_layout,
            **Styles.get_frame_style("card")
        )
        welcome_frame.pack(fill=tk.X, pady=(0, 20))
        
        welcome_inner = tk.Frame(welcome_frame, bg=Styles.SURFACE_COLOR)
        welcome_inner.pack(fill=tk.BOTH, padx=30, pady=30)
        
        welcome_label = tk.Label(
            welcome_inner,
            text="欢迎使用高中数学题库管理系统",
            font=(Styles.FONT_FAMILY, 20, "bold"),
            fg=Styles.PRIMARY_COLOR,
            bg=Styles.SURFACE_COLOR
        )
        welcome_label.pack(anchor=tk.W)
        
        desc_label = tk.Label(
            welcome_inner,
            text="本系统支持题目管理、智能组卷、在线练习、错题记录等功能，\n帮助教师和学生高效管理和练习高中数学题目。",
            font=(Styles.FONT_FAMILY, 12),
            fg=Styles.TEXT_SECONDARY,
            bg=Styles.SURFACE_COLOR,
            justify=tk.LEFT
        )
        desc_label.pack(anchor=tk.W, pady=(10, 0))
        
        stats_frame = tk.Frame(content_layout, bg=Styles.BACKGROUND_COLOR)
        stats_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.stat_frames = {}
        
        stats_config = [
            ("question", "题目总数", "📝", Styles.PRIMARY_COLOR),
            ("paper", "试卷数量", "📄", Styles.SUCCESS_COLOR),
            ("practice", "练习次数", "📚", Styles.WARNING_COLOR),
            ("wrong", "错题数量", "❌", Styles.DANGER_COLOR),
        ]
        
        for i, (key, label, icon, color) in enumerate(stats_config):
            stat_frame = tk.Frame(
                stats_frame,
                bg=Styles.SURFACE_COLOR,
                relief=tk.SOLID,
                bd=1,
                highlightbackground=Styles.DIVIDER_COLOR
            )
            if i < len(stats_config) - 1:
                stat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
            else:
                stat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            
            inner = tk.Frame(stat_frame, bg=Styles.SURFACE_COLOR)
            inner.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
            
            icon_label = tk.Label(
                inner,
                text=icon,
                font=(Styles.FONT_FAMILY, 24),
                bg=Styles.SURFACE_COLOR
            )
            icon_label.pack()
            
            value_label = tk.Label(
                inner,
                text="0",
                font=(Styles.FONT_FAMILY, 28, "bold"),
                fg=color,
                bg=Styles.SURFACE_COLOR
            )
            value_label.pack(pady=(5, 0))
            
            label_text = tk.Label(
                inner,
                text=label,
                font=(Styles.FONT_FAMILY, 12),
                fg=Styles.TEXT_SECONDARY,
                bg=Styles.SURFACE_COLOR
            )
            label_text.pack()
            
            self.stat_frames[key] = {
                "frame": stat_frame,
                "value_label": value_label
            }
        
        quick_frame = tk.Frame(
            content_layout,
            **Styles.get_frame_style("card")
        )
        quick_frame.pack(fill=tk.X)
        
        quick_inner = tk.Frame(quick_frame, bg=Styles.SURFACE_COLOR)
        quick_inner.pack(fill=tk.BOTH, padx=20, pady=20)
        
        quick_title = tk.Label(
            quick_inner,
            text="快捷操作",
            font=(Styles.FONT_FAMILY, 14, "bold"),
            fg=Styles.TEXT_PRIMARY,
            bg=Styles.SURFACE_COLOR
        )
        quick_title.pack(anchor=tk.W, pady=(0, 15))
        
        buttons_frame = tk.Frame(quick_inner, bg=Styles.SURFACE_COLOR)
        buttons_frame.pack(fill=tk.X)
        
        self._create_button(
            buttons_frame,
            "➕ 添加题目",
            self._go_to_add_question,
            "primary"
        ).pack(side=tk.LEFT, padx=(0, 15))
        
        self._create_button(
            buttons_frame,
            "📚 开始练习",
            self._go_to_practice,
            "success"
        ).pack(side=tk.LEFT, padx=(0, 15))
        
        self._create_button(
            buttons_frame,
            "📄 创建试卷",
            self._go_to_paper,
            "secondary"
        ).pack(side=tk.LEFT, padx=(0, 15))
        
        self._create_button(
            buttons_frame,
            "📈 查看统计",
            self._go_to_statistics,
            "secondary"
        ).pack(side=tk.LEFT)
        
        self.refresh()
    
    def _update_stat(self, key: str, value: str):
        if key in self.stat_frames:
            self.stat_frames[key]["value_label"].config(text=value)
    
    def refresh(self):
        try:
            question_count = self.question_dao.get_question_count()
            self._update_stat("question", str(question_count))
            
            papers = self.paper_dao.get_all_papers()
            self._update_stat("paper", str(len(papers)))
            
            stats = self.practice_dao.get_practice_statistics()
            self._update_stat("practice", str(stats.get('total_practices', 0)))
            self._update_stat("wrong", str(stats.get('wrong_question_count', 0)))
            
        except Exception as e:
            print(f"刷新首页数据失败: {e}")
    
    def _go_to_add_question(self):
        if self.main_window and hasattr(self.main_window, 'show_page'):
            self.main_window.show_page("question")
    
    def _go_to_practice(self):
        if self.main_window and hasattr(self.main_window, 'show_page'):
            self.main_window.show_page("practice")
    
    def _go_to_paper(self):
        if self.main_window and hasattr(self.main_window, 'show_page'):
            self.main_window.show_page("paper")
    
    def _go_to_statistics(self):
        if self.main_window and hasattr(self.main_window, 'show_page'):
            self.main_window.show_page("statistics")
