import os
from pathlib import Path


BASE_DIR = Path(__file__).parent

DATABASE_PATH = BASE_DIR / "data" / "math_questions.db"
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
EXPORTS_DIR = BASE_DIR / "exports"
TEMP_DIR = BASE_DIR / "temp"

for directory in [DATA_DIR, LOGS_DIR, EXPORTS_DIR, TEMP_DIR]:
    directory.mkdir(exist_ok=True)


DIFFICULTY_LEVELS = {
    'easy': '易',
    'medium': '中',
    'hard': '难'
}

QUESTION_TYPES = {
    'choice': '选择题',
    'fill': '填空题',
    'answer': '解答题'
}

GRADES = {
    'grade10': '高一',
    'grade11': '高二',
    'grade12': '高三'
}

KNOWLEDGE_POINTS = {
    'function': '函数',
    'sequence': '数列',
    'geometry': '几何',
    'probability': '概率',
    'trigonometry': '三角函数',
    'algebra': '代数',
    'calculus': '微积分',
    'vector': '向量'
}


LATEX_TEMPLATE = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <script src="https://polyfill.io/v3/polyfill.min.js?features=es6"></script>
    <script id="MathJax-script" async
            src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js">
    </script>
    <style>
        body {{
            font-family: 'Microsoft YaHei', sans-serif;
            padding: 10px;
            background-color: #ffffff;
        }}
        .question-container {{
            margin: 10px 0;
        }}
        .answer-container {{
            margin: 10px 0;
            padding: 10px;
            background-color: #f0f8ff;
            border-radius: 5px;
        }}
    </style>
</head>
<body>
    {content}
</body>
</html>
"""
