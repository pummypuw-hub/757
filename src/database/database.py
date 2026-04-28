import sqlite3
import logging
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from config import DATABASE_PATH, DATA_DIR

logger = logging.getLogger(__name__)


class Database:
    _instance = None
    _connection = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @classmethod
    def get_connection(cls):
        if cls._connection is None:
            cls._connection = sqlite3.connect(
                DATABASE_PATH,
                detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES
            )
            cls._connection.row_factory = sqlite3.Row
        return cls._connection
    
    @classmethod
    def close_connection(cls):
        if cls._connection is not None:
            cls._connection.close()
            cls._connection = None
    
    @contextmanager
    def get_cursor(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            yield cursor
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"数据库操作失败: {str(e)}", exc_info=True)
            raise
        finally:
            cursor.close()
    
    def execute(self, sql, params=None):
        with self.get_cursor() as cursor:
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            return cursor
    
    def execute_many(self, sql, params_list):
        with self.get_cursor() as cursor:
            cursor.executemany(sql, params_list)
            return cursor
    
    def query_one(self, sql, params=None):
        with self.get_cursor() as cursor:
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            return cursor.fetchone()
    
    def query_all(self, sql, params=None):
        with self.get_cursor() as cursor:
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            return cursor.fetchall()


def init_database():
    logger.info("开始初始化数据库...")
    
    DATA_DIR.mkdir(exist_ok=True)
    
    db = Database()
    
    create_tables_sql = [
        '''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            question_type TEXT NOT NULL CHECK(question_type IN ('choice', 'fill', 'answer')),
            difficulty TEXT NOT NULL CHECK(difficulty IN ('easy', 'medium', 'hard')),
            knowledge_point TEXT,
            grade TEXT CHECK(grade IN ('grade10', 'grade11', 'grade12')),
            chapter TEXT,
            source TEXT,
            options TEXT,
            answer TEXT NOT NULL,
            analysis TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''',
        '''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            parent_id INTEGER,
            category_type TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (parent_id) REFERENCES categories(id)
        )
        ''',
        '''
        CREATE TABLE IF NOT EXISTS papers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            total_score REAL DEFAULT 100,
            duration INTEGER DEFAULT 120,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''',
        '''
        CREATE TABLE IF NOT EXISTS paper_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paper_id INTEGER NOT NULL,
            question_id INTEGER NOT NULL,
            score REAL DEFAULT 0,
            order_index INTEGER NOT NULL,
            FOREIGN KEY (paper_id) REFERENCES papers(id),
            FOREIGN KEY (question_id) REFERENCES questions(id)
        )
        ''',
        '''
        CREATE TABLE IF NOT EXISTS practice_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id INTEGER NOT NULL,
            user_answer TEXT,
            is_correct INTEGER CHECK(is_correct IN (0, 1)),
            practice_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (question_id) REFERENCES questions(id)
        )
        ''',
        '''
        CREATE TABLE IF NOT EXISTS wrong_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id INTEGER NOT NULL UNIQUE,
            wrong_count INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_wrong_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (question_id) REFERENCES questions(id)
        )
        ''',
        '''
        CREATE TABLE IF NOT EXISTS exam_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paper_id INTEGER,
            total_score REAL,
            score REAL,
            start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            end_time TIMESTAMP,
            duration_used INTEGER,
            FOREIGN KEY (paper_id) REFERENCES papers(id)
        )
        ''',
        '''
        CREATE TABLE IF NOT EXISTS exam_answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_record_id INTEGER NOT NULL,
            question_id INTEGER NOT NULL,
            user_answer TEXT,
            is_correct INTEGER CHECK(is_correct IN (0, 1)),
            score REAL DEFAULT 0,
            FOREIGN KEY (exam_record_id) REFERENCES exam_records(id),
            FOREIGN KEY (question_id) REFERENCES questions(id)
        )
        '''
    ]
    
    for sql in create_tables_sql:
        db.execute(sql)
    
    create_indexes_sql = [
        'CREATE INDEX IF NOT EXISTS idx_questions_type ON questions(question_type)',
        'CREATE INDEX IF NOT EXISTS idx_questions_difficulty ON questions(difficulty)',
        'CREATE INDEX IF NOT EXISTS idx_questions_knowledge ON questions(knowledge_point)',
        'CREATE INDEX IF NOT EXISTS idx_questions_grade ON questions(grade)',
        'CREATE INDEX IF NOT EXISTS idx_categories_type ON categories(category_type)',
        'CREATE INDEX IF NOT EXISTS idx_paper_questions_paper ON paper_questions(paper_id)',
        'CREATE INDEX IF NOT EXISTS idx_practice_records_question ON practice_records(question_id)',
        'CREATE INDEX IF NOT EXISTS idx_wrong_questions_question ON wrong_questions(question_id)'
    ]
    
    for sql in create_indexes_sql:
        db.execute(sql)
    
    logger.info("数据库表创建完成")
    
    init_categories(db)
    
    logger.info("数据库初始化完成")


def init_categories(db):
    from config import KNOWLEDGE_POINTS, GRADES, DIFFICULTY_LEVELS
    
    count = db.query_one("SELECT COUNT(*) as count FROM categories")
    if count['count'] > 0:
        logger.info("分类数据已存在，跳过初始化")
        return
    
    knowledge_parent = db.execute(
        "INSERT INTO categories (name, category_type) VALUES (?, ?)",
        ('知识点', 'knowledge')
    ).lastrowid
    
    for key, value in KNOWLEDGE_POINTS.items():
        db.execute(
            "INSERT INTO categories (name, parent_id, category_type) VALUES (?, ?, ?)",
            (value, knowledge_parent, 'knowledge')
        )
    
    grade_parent = db.execute(
        "INSERT INTO categories (name, category_type) VALUES (?, ?)",
        ('年级', 'grade')
    ).lastrowid
    
    for key, value in GRADES.items():
        db.execute(
            "INSERT INTO categories (name, parent_id, category_type) VALUES (?, ?, ?)",
            (value, grade_parent, 'grade')
        )
    
    difficulty_parent = db.execute(
        "INSERT INTO categories (name, category_type) VALUES (?, ?)",
        ('难度', 'difficulty')
    ).lastrowid
    
    for key, value in DIFFICULTY_LEVELS.items():
        db.execute(
            "INSERT INTO categories (name, parent_id, category_type) VALUES (?, ?, ?)",
            (value, difficulty_parent, 'difficulty')
        )
    
    logger.info("分类数据初始化完成")


if __name__ == "__main__":
    init_database()
