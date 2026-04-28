from typing import Optional, List, Dict, Any
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QTextEdit,
    QGroupBox, QFormLayout, QSpinBox, QCheckBox,
    QFileDialog, QMessageBox, QProgressBar, QTableWidget,
    QTableWidgetItem, QHeaderView, QSplitter, QScrollArea
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont

from .base_page import BasePage
from src.database.question_dao import QuestionDAO
from config import QUESTION_TYPES, DIFFICULTY_LEVELS, KNOWLEDGE_POINTS, GRADES


class ImportExportPage(BasePage):
    def __init__(self, parent=None):
        super().__init__(parent, "📊 导入导出")
        
        self.question_dao = QuestionDAO()
        
        self._setup_content()
    
    def _setup_content(self):
        tabs = QWidget()
        tabs_layout = QVBoxLayout(tabs)
        
        import_group = QGroupBox("📥 Excel 导入")
        import_layout = QVBoxLayout(import_group)
        
        path_layout = QHBoxLayout()
        
        self.import_path_edit = QLineEdit()
        self.import_path_edit.setPlaceholderText("请选择Excel文件...")
        self.import_path_edit.setReadOnly(True)
        path_layout.addWidget(self.import_path_edit)
        
        browse_btn = QPushButton("📂 浏览...")
        browse_btn.setObjectName("secondaryButton")
        browse_btn.clicked.connect(self._browse_import_file)
        path_layout.addWidget(browse_btn)
        
        import_layout.addLayout(path_layout)
        
        settings_group = QGroupBox("导入设置")
        settings_layout = QFormLayout(settings_group)
        
        self.import_sheet_spin = QSpinBox()
        self.import_sheet_spin.setRange(1, 100)
        self.import_sheet_spin.setValue(1)
        settings_layout.addRow("工作表:", self.import_sheet_spin)
        
        self.import_header_check = QCheckBox("第一行为表头")
        self.import_header_check.setChecked(True)
        settings_layout.addRow(self.import_header_check)
        
        import_layout.addWidget(settings_group)
        
        template_layout = QHBoxLayout()
        
        template_label = QLabel("需要模板？")
        template_layout.addWidget(template_label)
        
        download_template_btn = QPushButton("📄 下载导入模板")
        download_template_btn.setObjectName("secondaryButton")
        download_template_btn.clicked.connect(self._download_template)
        template_layout.addWidget(download_template_btn)
        
        template_layout.addStretch()
        
        import_layout.addLayout(template_layout)
        
        import_btn = QPushButton("📥 开始导入")
        import_btn.setObjectName("primaryButton")
        import_btn.setMinimumHeight(40)
        import_btn.clicked.connect(self._start_import)
        import_layout.addWidget(import_btn)
        
        self.import_progress = QProgressBar()
        self.import_progress.setVisible(False)
        import_layout.addWidget(self.import_progress)
        
        tabs_layout.addWidget(import_group)
        
        export_group = QGroupBox("📤 数据导出")
        export_layout = QVBoxLayout(export_group)
        
        format_group = QGroupBox("导出格式")
        format_layout = QHBoxLayout(format_group)
        
        self.export_format_combo = QComboBox()
        self.export_format_combo.addItem("Excel 格式 (.xlsx)", "excel")
        self.export_format_combo.addItem("Word 格式 (.docx)", "word")
        format_layout.addWidget(self.export_format_combo)
        
        export_layout.addWidget(format_group)
        
        filter_group = QGroupBox("筛选条件")
        filter_layout = QFormLayout(filter_group)
        
        self.export_type_combo = QComboBox()
        self.export_type_combo.addItem("全部题型", None)
        for key, value in QUESTION_TYPES.items():
            self.export_type_combo.addItem(value, key)
        filter_layout.addRow("题型:", self.export_type_combo)
        
        self.export_difficulty_combo = QComboBox()
        self.export_difficulty_combo.addItem("全部难度", None)
        for key, value in DIFFICULTY_LEVELS.items():
            self.export_difficulty_combo.addItem(value, key)
        filter_layout.addRow("难度:", self.export_difficulty_combo)
        
        self.export_knowledge_combo = QComboBox()
        self.export_knowledge_combo.addItem("全部知识点", None)
        for key, value in KNOWLEDGE_POINTS.items():
            self.export_knowledge_combo.addItem(value, key)
        filter_layout.addRow("知识点:", self.export_knowledge_combo)
        
        export_layout.addWidget(filter_group)
        
        options_group = QGroupBox("导出选项")
        options_layout = QVBoxLayout(options_group)
        
        self.export_answer_check = QCheckBox("包含参考答案")
        self.export_answer_check.setChecked(True)
        options_layout.addWidget(self.export_answer_check)
        
        self.export_analysis_check = QCheckBox("包含题目解析")
        self.export_analysis_check.setChecked(True)
        options_layout.addWidget(self.export_analysis_check)
        
        export_layout.addWidget(options_group)
        
        export_path_layout = QHBoxLayout()
        
        self.export_path_edit = QLineEdit()
        self.export_path_edit.setPlaceholderText("选择保存位置...")
        self.export_path_edit.setReadOnly(True)
        export_path_layout.addWidget(self.export_path_edit)
        
        save_browse_btn = QPushButton("📂 浏览...")
        save_browse_btn.setObjectName("secondaryButton")
        save_browse_btn.clicked.connect(self._browse_export_path)
        export_path_layout.addWidget(save_browse_btn)
        
        export_layout.addLayout(export_path_layout)
        
        export_btn = QPushButton("📤 开始导出")
        export_btn.setObjectName("primaryButton")
        export_btn.setMinimumHeight(40)
        export_btn.clicked.connect(self._start_export)
        export_layout.addWidget(export_btn)
        
        self.export_progress = QProgressBar()
        self.export_progress.setVisible(False)
        export_layout.addWidget(self.export_progress)
        
        tabs_layout.addWidget(export_group)
        
        tabs_layout.addStretch()
        
        self.content_layout.addWidget(tabs_layout)
    
    def _browse_import_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择Excel文件",
            "",
            "Excel文件 (*.xlsx *.xls);;所有文件 (*.*)"
        )
        
        if file_path:
            self.import_path_edit.setText(file_path)
    
    def _browse_export_path(self):
        export_format = self.export_format_combo.currentData()
        if export_format == "excel":
            default_filter = "Excel文件 (*.xlsx)"
            default_suffix = ".xlsx"
        else:
            default_filter = "Word文件 (*.docx)"
            default_suffix = ".docx"
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存文件",
            f"questions_export{default_suffix}",
            f"{default_filter};;所有文件 (*.*)"
        )
        
        if file_path:
            self.export_path_edit.setText(file_path)
    
    def _download_template(self):
        try:
            from src.utils.import_export_utils import ExcelImporter
            
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "保存模板",
                "import_template.xlsx",
                "Excel文件 (*.xlsx)"
            )
            
            if file_path:
                ExcelImporter.create_template(file_path)
                self.show_message(f"模板已保存到: {file_path}", "成功", "information")
                
        except ImportError:
            self.show_message(
                "需要安装 openpyxl 库。请运行: pip install openpyxl",
                "缺少依赖",
                "warning"
            )
        except Exception as e:
            self.show_message(f"创建模板失败: {str(e)}", "错误", "critical")
    
    def _start_import(self):
        file_path = self.import_path_edit.text().strip()
        if not file_path:
            self.show_message("请先选择Excel文件", "提示", "warning")
            return
        
        sheet_index = self.import_sheet_spin.value() - 1
        has_header = self.import_header_check.isChecked()
        
        try:
            from src.utils.import_export_utils import ExcelImporter
            
            self.import_progress.setVisible(True)
            self.import_progress.setRange(0, 100)
            self.import_progress.setValue(0)
            
            importer = ExcelImporter()
            questions = importer.import_from_excel(file_path, sheet_index, has_header)
            
            if not questions:
                self.show_message("没有找到有效的题目数据", "提示", "warning")
                self.import_progress.setVisible(False)
                return
            
            total = len(questions)
            success = 0
            failed = 0
            
            for i, q_data in enumerate(questions):
                try:
                    self.question_dao.add_question(**q_data)
                    success += 1
                except Exception as e:
                    failed += 1
                    print(f"导入失败: {e}")
                
                progress = int((i + 1) / total * 100)
                self.import_progress.setValue(progress)
            
            self.import_progress.setVisible(False)
            
            self.show_message(
                f"导入完成！\n成功: {success} 道\n失败: {failed} 道",
                "导入结果",
                "information"
            )
            
        except ImportError:
            self.show_message(
                "需要安装 openpyxl 库。请运行: pip install openpyxl",
                "缺少依赖",
                "warning"
            )
            self.import_progress.setVisible(False)
        except Exception as e:
            self.show_message(f"导入失败: {str(e)}", "错误", "critical")
            self.import_progress.setVisible(False)
    
    def _start_export(self):
        file_path = self.export_path_edit.text().strip()
        if not file_path:
            self.show_message("请先选择保存位置", "提示", "warning")
            return
        
        export_format = self.export_format_combo.currentData()
        question_type = self.export_type_combo.currentData()
        difficulty = self.export_difficulty_combo.currentData()
        knowledge_point = self.export_knowledge_combo.currentData()
        
        include_answer = self.export_answer_check.isChecked()
        include_analysis = self.export_analysis_check.isChecked()
        
        try:
            questions = self.question_dao.search_questions(
                question_type=question_type,
                difficulty=difficulty,
                knowledge_point=knowledge_point
            )
            
            if not questions:
                self.show_message("没有找到符合条件的题目", "提示", "warning")
                return
            
            self.export_progress.setVisible(True)
            self.export_progress.setRange(0, 100)
            self.export_progress.setValue(50)
            
            if export_format == "excel":
                from src.utils.import_export_utils import ExcelExporter
                exporter = ExcelExporter()
                exporter.export_to_excel(questions, file_path, include_answer, include_analysis)
            else:
                from src.utils.export_utils import QuestionExporter
                exporter = QuestionExporter()
                exporter.export_to_word(questions, file_path, include_answer, include_analysis)
            
            self.export_progress.setValue(100)
            self.export_progress.setVisible(False)
            
            self.show_message(
                f"导出成功！\n共导出 {len(questions)} 道题目\n保存位置: {file_path}",
                "导出成功",
                "information"
            )
            
        except ImportError as e:
            self.show_message(
                f"缺少依赖库。请安装相应的库。\n\n错误: {str(e)}",
                "缺少依赖",
                "warning"
            )
            self.export_progress.setVisible(False)
        except Exception as e:
            self.show_message(f"导出失败: {str(e)}", "错误", "critical")
            self.export_progress.setVisible(False)
