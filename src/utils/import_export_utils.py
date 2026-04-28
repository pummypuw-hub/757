from typing import List, Dict, Any, Optional
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))

from config import QUESTION_TYPES, DIFFICULTY_LEVELS, KNOWLEDGE_POINTS, GRADES


class ExcelImporter:
    @staticmethod
    def create_template(file_path: str):
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
            
            wb = Workbook()
            ws = wb.active
            ws.title = "题目导入模板"
            
            headers = [
                "序号", "题型*", "难度*", "题目内容*", "选项A", "选项B", 
                "选项C", "选项D", "参考答案*", "题目解析", "知识点", 
                "年级", "章节", "来源"
            ]
            
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            header_fill = PatternFill(start_color="1976D2", end_color="1976D2", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=11)
            header_alignment = Alignment(horizontal='center', vertical='center')
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = thin_border
                
                if header in ["题目内容*", "选项A", "选项B", "选项C", "选项D", "题目解析"]:
                    ws.column_dimensions[chr(64 + col)].width = 40
                elif header in ["参考答案*"]:
                    ws.column_dimensions[chr(64 + col)].width = 30
                else:
                    ws.column_dimensions[chr(64 + col)].width = 15
            
            examples = [
                [
                    1, "选择题", "易", "求解方程 $x^2 - 5x + 6 = 0$ 的根。",
                    "$x=1$ 或 $x=5$", "$x=2$ 或 $x=3$", "$x=-2$ 或 $x=-3$", "$x=1$ 或 $x=6$",
                    "B", "使用因式分解法：$x^2 - 5x + 6 = (x-2)(x-3) = 0$，所以根为 $x=2$ 或 $x=3$。",
                    "函数", "高一", "第一章 集合与函数", "2023年期中测试"
                ],
                [
                    2, "填空题", "中", "计算：$\\int_{0}^{1} x^2 dx = $______。",
                    "", "", "", "",
                    "$\\frac{1}{3}$", "根据定积分基本公式：$\\int_{0}^{1} x^2 dx = \\frac{1}{3}x^3\\bigg|_{0}^{1} = \\frac{1}{3}$。",
                    "微积分", "高三", "第三章 导数与积分", "高考真题"
                ],
                [
                    3, "解答题", "难", "已知函数 $f(x) = x^3 - 3x^2 + 2$，求：\n(1) 函数的极值点；\n(2) 函数在区间 $[0, 3]$ 上的最大值和最小值。",
                    "", "", "", "",
                    "(1) 极大值点 $x=0$，极小值点 $x=2$\n(2) 最大值为 2，最小值为 -2",
                    "解答：\n(1) 求导：$f'(x) = 3x^2 - 6x = 3x(x-2)$\n令 $f'(x) = 0$，得临界点 $x=0$ 和 $x=2$。\n当 $x<0$ 时，$f'(x)>0$；当 $0<x<2$ 时，$f'(x)<0$；当 $x>2$ 时，$f'(x)>0$。\n所以 $x=0$ 是极大值点，$x=2$ 是极小值点。\n\n(2) 计算各点函数值：\n$f(0) = 2$，$f(2) = 8 - 12 + 2 = -2$，$f(3) = 27 - 27 + 2 = 2$\n所以最大值为 2，最小值为 -2。",
                    "函数", "高三", "第二章 导数及其应用", "模拟试卷"
                ]
            ]
            
            for row_idx, row_data in enumerate(examples, 2):
                for col_idx, value in enumerate(row_data, 1):
                    cell = ws.cell(row=row_idx, column=col_idx, value=value)
                    cell.border = thin_border
                    cell.alignment = Alignment(vertical='center', wrap_text=True)
            
            ws.freeze_panes = 'A2'
            
            wb.save(file_path)
            
        except ImportError:
            raise ImportError("需要安装 openpyxl 库: pip install openpyxl")
    
    def import_from_excel(self, file_path: str, sheet_index: int = 0, 
                          has_header: bool = True) -> List[Dict[str, Any]]:
        try:
            from openpyxl import load_workbook
            
            wb = load_workbook(file_path, data_only=True)
            
            if sheet_index >= len(wb.sheetnames):
                raise ValueError(f"工作表索引 {sheet_index} 超出范围")
            
            ws = wb[wb.sheetnames[sheet_index]]
            
            questions = []
            
            start_row = 2 if has_header else 1
            
            for row in ws.iter_rows(min_row=start_row, values_only=True):
                if not any(cell is not None for cell in row):
                    continue
                
                question = self._parse_row(row)
                if question:
                    questions.append(question)
            
            return questions
            
        except ImportError:
            raise ImportError("需要安装 openpyxl 库: pip install openpyxl")
    
    def _parse_row(self, row: tuple) -> Optional[Dict[str, Any]]:
        if len(row) < 4:
            return None
        
        question_type_name = str(row[1]) if row[1] else ""
        difficulty_name = str(row[2]) if row[2] else ""
        content = str(row[3]) if row[3] else ""
        
        if not content:
            return None
        
        question_type = self._get_question_type_key(question_type_name)
        if not question_type:
            return None
        
        difficulty = self._get_difficulty_key(difficulty_name)
        if not difficulty:
            difficulty = 'medium'
        
        options = []
        if question_type == 'choice':
            for i in range(4, 8):
                if i < len(row) and row[i]:
                    options.append(str(row[i]))
        
        answer = str(row[8]) if len(row) > 8 and row[8] else ""
        if not answer:
            return None
        
        analysis = str(row[9]) if len(row) > 9 and row[9] else None
        
        knowledge_point_name = str(row[10]) if len(row) > 10 and row[10] else None
        knowledge_point = self._get_knowledge_key(knowledge_point_name) if knowledge_point_name else None
        
        grade_name = str(row[11]) if len(row) > 11 and row[11] else None
        grade = self._get_grade_key(grade_name) if grade_name else None
        
        chapter = str(row[12]) if len(row) > 12 and row[12] else None
        source = str(row[13]) if len(row) > 13 and row[13] else None
        
        return {
            'content': content,
            'question_type': question_type,
            'difficulty': difficulty,
            'knowledge_point': knowledge_point,
            'grade': grade,
            'chapter': chapter,
            'source': source,
            'options': options if options else None,
            'answer': answer,
            'analysis': analysis
        }
    
    def _get_question_type_key(self, name: str) -> Optional[str]:
        name = name.strip().lower()
        for key, value in QUESTION_TYPES.items():
            if name == key or name == value.lower():
                return key
        return None
    
    def _get_difficulty_key(self, name: str) -> Optional[str]:
        name = name.strip().lower()
        for key, value in DIFFICULTY_LEVELS.items():
            if name == key or name == value.lower():
                return key
        return None
    
    def _get_knowledge_key(self, name: str) -> Optional[str]:
        name = name.strip()
        for key, value in KNOWLEDGE_POINTS.items():
            if name == key or name == value:
                return key
        return None
    
    def _get_grade_key(self, name: str) -> Optional[str]:
        name = name.strip()
        for key, value in GRADES.items():
            if name == key or name == value:
                return key
        return None


class ExcelExporter:
    def export_to_excel(self, questions: List[Dict[str, Any]], 
                        file_path: str, include_answer: bool = True,
                        include_analysis: bool = True):
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
            
            wb = Workbook()
            ws = wb.active
            ws.title = "题目导出"
            
            headers = ["序号", "题型", "难度", "题目内容", "选项A", "选项B", 
                      "选项C", "选项D"]
            
            if include_answer:
                headers.append("参考答案")
            if include_analysis:
                headers.append("题目解析")
            
            headers.extend(["知识点", "年级", "章节", "来源"])
            
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            header_fill = PatternFill(start_color="1976D2", end_color="1976D2", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=11)
            header_alignment = Alignment(horizontal='center', vertical='center')
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = thin_border
            
            for row_idx, question in enumerate(questions, 2):
                col_idx = 1
                
                ws.cell(row=row_idx, column=col_idx, value=row_idx - 1).border = thin_border
                col_idx += 1
                
                ws.cell(row=row_idx, column=col_idx, 
                       value=QUESTION_TYPES.get(question.get('question_type'), '')).border = thin_border
                col_idx += 1
                
                ws.cell(row=row_idx, column=col_idx,
                       value=DIFFICULTY_LEVELS.get(question.get('difficulty'), '')).border = thin_border
                col_idx += 1
                
                ws.cell(row=row_idx, column=col_idx,
                       value=question.get('content', '')).border = thin_border
                col_idx += 1
                
                options = question.get('options') or []
                for i in range(4):
                    opt_value = options[i] if i < len(options) else ''
                    ws.cell(row=row_idx, column=col_idx, value=opt_value).border = thin_border
                    col_idx += 1
                
                if include_answer:
                    ws.cell(row=row_idx, column=col_idx,
                           value=question.get('answer', '')).border = thin_border
                    col_idx += 1
                
                if include_analysis:
                    ws.cell(row=row_idx, column=col_idx,
                           value=question.get('analysis', '')).border = thin_border
                    col_idx += 1
                
                kp = question.get('knowledge_point')
                ws.cell(row=row_idx, column=col_idx,
                       value=KNOWLEDGE_POINTS.get(kp, kp or '')).border = thin_border
                col_idx += 1
                
                grade = question.get('grade')
                ws.cell(row=row_idx, column=col_idx,
                       value=GRADES.get(grade, grade or '')).border = thin_border
                col_idx += 1
                
                ws.cell(row=row_idx, column=col_idx,
                       value=question.get('chapter', '')).border = thin_border
                col_idx += 1
                
                ws.cell(row=row_idx, column=col_idx,
                       value=question.get('source', '')).border = thin_border
            
            ws.column_dimensions['D'].width = 50
            ws.column_dimensions['E'].width = 30
            ws.column_dimensions['F'].width = 30
            ws.column_dimensions['G'].width = 30
            ws.column_dimensions['H'].width = 30
            
            wb.save(file_path)
            
        except ImportError:
            raise ImportError("需要安装 openpyxl 库: pip install openpyxl")
