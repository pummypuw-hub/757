import sys
from pathlib import Path

project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.database.question_dao import QuestionDAO
from src.database.database import init_database


def init_sample_questions():
    print("=" * 60)
    print("初始化示例数学题目数据")
    print("=" * 60)
    
    init_database()
    
    dao = QuestionDAO()
    
    existing_count = dao.get_question_count()
    if existing_count > 0:
        print(f"数据库中已存在 {existing_count} 道题目，继续添加示例题目...")
    
    questions = [
        {
            'content': '求解一元二次方程 $x^2 - 5x + 6 = 0$ 的根。',
            'question_type': 'choice',
            'difficulty': 'easy',
            'knowledge_point': 'function',
            'grade': 'grade10',
            'chapter': '第二章 一元二次方程',
            'source': '课后练习题',
            'options': [
                '$x=1$ 或 $x=5$',
                '$x=2$ 或 $x=3$',
                '$x=-2$ 或 $x=-3$',
                '$x=1$ 或 $x=6$'
            ],
            'answer': 'B',
            'analysis': '使用因式分解法：$x^2 - 5x + 6 = (x-2)(x-3) = 0$，令每个因子为0，解得 $x=2$ 或 $x=3$。'
        },
        {
            'content': '已知函数 $f(x) = 2x + 3$，求 $f(2)$ 的值。',
            'question_type': 'choice',
            'difficulty': 'easy',
            'knowledge_point': 'function',
            'grade': 'grade10',
            'chapter': '第一章 函数',
            'source': '课堂练习',
            'options': ['5', '7', '8', '10'],
            'answer': 'B',
            'analysis': '将 $x=2$ 代入函数：$f(2) = 2 \\times 2 + 3 = 4 + 3 = 7$。'
        },
        {
            'content': '计算：$\\int_{0}^{1} x^2 dx = $______。',
            'question_type': 'fill',
            'difficulty': 'medium',
            'knowledge_point': 'calculus',
            'grade': 'grade12',
            'chapter': '第三章 导数与积分',
            'source': '高考模拟题',
            'options': None,
            'answer': '$\\frac{1}{3}$',
            'analysis': '根据定积分基本公式：$\\int_{0}^{1} x^2 dx = \\frac{1}{3}x^3\\bigg|_{0}^{1} = \\frac{1}{3} \\times 1^3 - \\frac{1}{3} \\times 0^3 = \\frac{1}{3}$。'
        },
        {
            'content': '已知等差数列 $\\{a_n\\}$ 中，$a_1=2$，公差 $d=3$，求 $a_{10}$ 的值。',
            'question_type': 'fill',
            'difficulty': 'medium',
            'knowledge_point': 'sequence',
            'grade': 'grade11',
            'chapter': '第二章 数列',
            'source': '单元测试',
            'options': None,
            'answer': '29',
            'analysis': '等差数列通项公式：$a_n = a_1 + (n-1)d$，所以 $a_{10} = 2 + (10-1) \\times 3 = 2 + 27 = 29$。'
        },
        {
            'content': '在直角三角形ABC中，$\\angle C = 90^\\circ$，$AC=3$，$BC=4$，求 $\\sin A$ 的值。',
            'question_type': 'choice',
            'difficulty': 'easy',
            'knowledge_point': 'trigonometry',
            'grade': 'grade10',
            'chapter': '第一章 三角函数',
            'source': '期中考试',
            'options': [
                '$\\frac{3}{5}$',
                '$\\frac{4}{5}$',
                '$\\frac{3}{4}$',
                '$\\frac{5}{4}$'
            ],
            'answer': 'B',
            'analysis': '首先求斜边AB的长度：$AB = \\sqrt{AC^2 + BC^2} = \\sqrt{3^2 + 4^2} = 5$。\n根据正弦定义：$\\sin A = \\frac{\\text{对边}}{\\text{斜边}} = \\frac{BC}{AB} = \\frac{4}{5}$。'
        },
        {
            'content': '已知函数 $f(x) = x^3 - 3x^2 + 2$，求：\n(1) 函数的极值点；\n(2) 函数在区间 $[0, 3]$ 上的最大值和最小值。',
            'question_type': 'answer',
            'difficulty': 'hard',
            'knowledge_point': 'calculus',
            'grade': 'grade12',
            'chapter': '第二章 导数及其应用',
            'source': '高考真题',
            'options': None,
            'answer': '(1) 极大值点 $x=0$，极小值点 $x=2$\n(2) 最大值为 2，最小值为 -2',
            'analysis': '解答：\n(1) 求导：$f\'(x) = 3x^2 - 6x = 3x(x-2)$\n令 $f\'(x) = 0$，得临界点 $x=0$ 和 $x=2$。\n当 $x<0$ 时，$f\'(x)>0$；当 $0<x<2$ 时，$f\'(x)<0$；当 $x>2$ 时，$f\'(x)>0$。\n所以 $x=0$ 是极大值点，$x=2$ 是极小值点。\n\n(2) 计算各点函数值：\n$f(0) = 2$，$f(2) = 8 - 12 + 2 = -2$，$f(3) = 27 - 27 + 2 = 2$\n所以最大值为 2，最小值为 -2。'
        },
        {
            'content': '从装有3个红球和2个白球的袋中任取2个球，求取出的2个球中至少有1个白球的概率。',
            'question_type': 'choice',
            'difficulty': 'medium',
            'knowledge_point': 'probability',
            'grade': 'grade11',
            'chapter': '第三章 概率',
            'source': '模拟考试',
            'options': [
                '$\\frac{1}{10}$',
                '$\\frac{3}{10}$',
                '$\\frac{7}{10}$',
                '$\\frac{9}{10}$'
            ],
            'answer': 'C',
            'analysis': '方法一：直接计算\n\n从5个球中取2个，总共有 $C_5^2 = 10$ 种取法。\n\n"至少有1个白球"的情况：\n- 1白1红：$C_2^1 \\times C_3^1 = 6$ 种\n- 2白：$C_2^2 = 1$ 种\n\n共 $6+1=7$ 种，所以概率为 $\\frac{7}{10}$。\n\n方法二：对立事件\n\n"至少有1个白球"的对立事件是"2个都是红球"。\n\n2个都是红球的概率：$\\frac{C_3^2}{C_5^2} = \\frac{3}{10}$\n\n所以至少有1个白球的概率：$1 - \\frac{3}{10} = \\frac{7}{10}$。'
        },
        {
            'content': '已知向量 $\\vec{a}=(2, 3)$，$\\vec{b}=(1, -2)$，求 $\\vec{a} \\cdot \\vec{b}$ 的值。',
            'question_type': 'fill',
            'difficulty': 'easy',
            'knowledge_point': 'vector',
            'grade': 'grade11',
            'chapter': '第四章 平面向量',
            'source': '课后作业',
            'options': None,
            'answer': '-4',
            'analysis': '向量点积公式：$\\vec{a} \\cdot \\vec{b} = a_1b_1 + a_2b_2$\n\n代入计算：$\\vec{a} \\cdot \\vec{b} = 2 \\times 1 + 3 \\times (-2) = 2 - 6 = -4$。'
        },
        {
            'content': '求函数 $y = x^2 + 2x - 3$ 的顶点坐标。',
            'question_type': 'choice',
            'difficulty': 'easy',
            'knowledge_point': 'function',
            'grade': 'grade10',
            'chapter': '第三章 二次函数',
            'source': '单元练习',
            'options': [
                '$(-1, -4)$',
                '$(1, -4)$',
                '$(-1, 4)$',
                '$(1, 0)$'
            ],
            'answer': 'A',
            'analysis': '方法一：配方法\n$y = x^2 + 2x - 3 = (x^2 + 2x + 1) - 4 = (x+1)^2 - 4$\n所以顶点坐标为 $(-1, -4)$。\n\n方法二：公式法\n对于 $y = ax^2 + bx + c$，顶点横坐标为 $x = -\\frac{b}{2a} = -\\frac{2}{2 \\times 1} = -1$\n代入得纵坐标：$y = (-1)^2 + 2 \\times (-1) - 3 = 1 - 2 - 3 = -4$\n所以顶点坐标为 $(-1, -4)$。'
        },
        {
            'content': '等比数列 $\\{a_n\\}$ 中，$a_1=1$，公比 $q=2$，求前5项和 $S_5$。',
            'question_type': 'fill',
            'difficulty': 'medium',
            'knowledge_point': 'sequence',
            'grade': 'grade11',
            'chapter': '第二章 数列',
            'source': '月考',
            'options': None,
            'answer': '31',
            'analysis': '等比数列前n项和公式：\n当 $q \\neq 1$ 时，$S_n = \\frac{a_1(1-q^n)}{1-q}$\n\n代入计算：$S_5 = \\frac{1 \\times (1-2^5)}{1-2} = \\frac{1-32}{-1} = 31$。\n\n验证：$a_1=1, a_2=2, a_3=4, a_4=8, a_5=16$\n$S_5 = 1+2+4+8+16 = 31$。'
        }
    ]
    
    print(f"\n准备添加 {len(questions)} 道示例题目...")
    
    success_count = 0
    for i, q in enumerate(questions, 1):
        try:
            dao.add_question(**q)
            print(f"  [{i}/{len(questions)}] 添加成功: {q['content'][:40]}...")
            success_count += 1
        except Exception as e:
            print(f"  [{i}/{len(questions)}] 添加失败: {e}")
    
    print(f"\n{'=' * 60}")
    print(f"数据初始化完成！成功添加 {success_count} 道题目。")
    print(f"现在可以运行 'python main.py' 开始使用系统了。")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    init_sample_questions()
