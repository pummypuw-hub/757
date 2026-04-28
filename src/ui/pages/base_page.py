from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class BasePage(QWidget):
    def __init__(self, parent=None, title: str = ""):
        super().__init__(parent)
        self.title = title
        self.main_window = parent
        
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        if self.title:
            title_label = QLabel(self.title)
            title_label.setObjectName("pageTitle")
            title_label.setFont(QFont("Microsoft YaHei", 18, QFont.Weight.Bold))
            layout.addWidget(title_label)
        
        self.content_frame = QFrame()
        self.content_frame.setObjectName("cardWidget")
        self.content_layout = QVBoxLayout(self.content_frame)
        self.content_layout.setContentsMargins(20, 20, 20, 20)
        self.content_layout.setSpacing(15)
        
        layout.addWidget(self.content_frame)
    
    def show_message(self, message: str, title: str = "提示", 
                     msg_type: str = "information"):
        if msg_type == "information":
            QMessageBox.information(self, title, message)
        elif msg_type == "warning":
            QMessageBox.warning(self, title, message)
        elif msg_type == "critical":
            QMessageBox.critical(self, title, message)
        elif msg_type == "question":
            return QMessageBox.question(self, title, message)
    
    def refresh(self):
        pass
