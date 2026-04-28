import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Dict, Any
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from ..styles import Styles


class BasePage(tk.Frame):
    def __init__(self, parent: tk.Widget = None, title: str = ""):
        super().__init__(parent)
        self.title = title
        self.main_window = parent
        self.current_page = None
        
        self._init_ui()
    
    def _init_ui(self):
        self.configure(bg=Styles.BACKGROUND_COLOR)
        
        main_layout = tk.Frame(self, bg=Styles.BACKGROUND_COLOR)
        main_layout.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        if self.title:
            title_frame = tk.Frame(main_layout, bg=Styles.BACKGROUND_COLOR)
            title_frame.pack(fill=tk.X, pady=(0, 15))
            
            title_label = tk.Label(
                title_frame,
                text=self.title,
                **Styles.get_label_style("title")
            )
            title_label.pack(side=tk.LEFT)
        
        content_frame = tk.Frame(
            main_layout,
            **Styles.get_frame_style("card")
        )
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        self.content_frame = content_frame
    
    def show_message(self, message: str, title: str = "提示",
                     msg_type: str = "information"):
        if msg_type == "information":
            messagebox.showinfo(title, message)
        elif msg_type == "warning":
            messagebox.showwarning(title, message)
        elif msg_type == "critical":
            messagebox.showerror(title, message)
        elif msg_type == "question":
            return messagebox.askyesno(title, message)
    
    def show_confirm_dialog(self, message: str, title: str = "确认") -> bool:
        return messagebox.askyesno(title, message)
    
    def refresh(self):
        pass
    
    def _create_scrollable_frame(self, parent: tk.Widget) -> tuple:
        canvas = tk.Canvas(parent, bg=Styles.SURFACE_COLOR, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Styles.SURFACE_COLOR)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        return scrollable_frame, canvas, scrollbar
    
    def _create_button(self, parent: tk.Widget, text: str, command: callable,
                       btn_type: str = "primary", **kwargs) -> tk.Button:
        style = Styles.get_button_style(btn_type)
        style.update(kwargs)
        
        btn = tk.Button(parent, text=text, command=command, **style)
        
        if btn_type == "primary":
            btn.bind("<Enter>", lambda e: btn.configure(bg=Styles.PRIMARY_DARK))
            btn.bind("<Leave>", lambda e: btn.configure(bg=Styles.PRIMARY_COLOR))
        elif btn_type == "danger":
            btn.bind("<Enter>", lambda e: btn.configure(bg="#C62828"))
            btn.bind("<Leave>", lambda e: btn.configure(bg=Styles.DANGER_COLOR))
        elif btn_type == "success":
            btn.bind("<Enter>", lambda e: btn.configure(bg="#2E7D32"))
            btn.bind("<Leave>", lambda e: btn.configure(bg=Styles.SUCCESS_COLOR))
        
        return btn
