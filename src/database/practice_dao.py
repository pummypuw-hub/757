from typing import List, Dict, Optional, Any
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from .database import Database
import logging

logger = logging.getLogger(__name__)


class PracticeDAO:
    def __init__(self):
        self.db = Database()
    
    def add_practice_record(self, question_id: int, user_answer: Optional[str],
                             is_correct: bool) -> int:
        sql = '''
            INSERT INTO practice_records (question_id, user_answer, is_correct)
            VALUES (?, ?, ?)
        '''
        
        cursor = self.db.execute(sql, (question_id, user_answer, 1 if is_correct else 0))
        
        if not is_correct:
            self._update_wrong_question(question_id)
        
        logger.info(f"添加练习记录成功，ID: {cursor.lastrowid}")
        return cursor.lastrowid
    
    def _update_wrong_question(self, question_id: int) -> None:
        existing = self.db.query_one(
            "SELECT * FROM wrong_questions WHERE question_id = ?",
            (question_id,)
        )
        
        if existing:
            self.db.execute('''
                UPDATE wrong_questions 
                SET wrong_count = wrong_count + 1, last_wrong_time = CURRENT_TIMESTAMP
                WHERE question_id = ?
            ''', (question_id,))
        else:
            self.db.execute('''
                INSERT INTO wrong_questions (question_id)
                VALUES (?)
            ''', (question_id,))
    
    def get_wrong_questions(self) -> List[Dict[str, Any]]:
        sql = '''
            SELECT wq.*, q.content, q.question_type, q.difficulty, q.answer, q.analysis
            FROM wrong_questions wq
            JOIN questions q ON wq.question_id = q.id
            ORDER BY wq.last_wrong_time DESC
        '''
        rows = self.db.query_all(sql)
        return [dict(row) for row in rows]
    
    def remove_wrong_question(self, question_id: int) -> bool:
        sql = "DELETE FROM wrong_questions WHERE question_id = ?"
        cursor = self.db.execute(sql, (question_id,))
        return cursor.rowcount > 0
    
    def clear_wrong_questions(self) -> None:
        sql = "DELETE FROM wrong_questions"
        self.db.execute(sql)
    
    def get_practice_records_by_question(self, question_id: int) -> List[Dict[str, Any]]:
        sql = '''
            SELECT * FROM practice_records 
            WHERE question_id = ? 
            ORDER BY practice_time DESC
        '''
        rows = self.db.query_all(sql, (question_id,))
        return [dict(row) for row in rows]
    
    def get_practice_statistics(self) -> Dict[str, Any]:
        total_sql = "SELECT COUNT(*) as total FROM practice_records"
        total_row = self.db.query_one(total_sql)
        total = total_row['total'] if total_row else 0
        
        correct_sql = "SELECT COUNT(*) as correct FROM practice_records WHERE is_correct = 1"
        correct_row = self.db.query_one(correct_sql)
        correct = correct_row['correct'] if correct_row else 0
        
        wrong_count_sql = "SELECT COUNT(*) as wrong_count FROM wrong_questions"
        wrong_count_row = self.db.query_one(wrong_count_sql)
        wrong_count = wrong_count_row['wrong_count'] if wrong_count_row else 0
        
        return {
            'total_practices': total,
            'correct_practices': correct,
            'wrong_practices': total - correct,
            'accuracy': correct / total if total > 0 else 0,
            'wrong_question_count': wrong_count
        }
    
    def start_exam(self, paper_id: Optional[int] = None) -> int:
        sql = '''
            INSERT INTO exam_records (paper_id, start_time)
            VALUES (?, CURRENT_TIMESTAMP)
        '''
        cursor = self.db.execute(sql, (paper_id,))
        logger.info(f"开始考试，记录ID: {cursor.lastrowid}")
        return cursor.lastrowid
    
    def end_exam(self, exam_record_id: int, total_score: float, 
                 score: float, duration_used: int) -> bool:
        sql = '''
            UPDATE exam_records 
            SET total_score = ?, score = ?, end_time = CURRENT_TIMESTAMP, duration_used = ?
            WHERE id = ?
        '''
        self.db.execute(sql, (total_score, score, duration_used, exam_record_id))
        logger.info(f"结束考试，记录ID: {exam_record_id}")
        return True
    
    def add_exam_answer(self, exam_record_id: int, question_id: int,
                        user_answer: Optional[str], is_correct: bool,
                        score: float = 0.0) -> int:
        sql = '''
            INSERT INTO exam_answers 
            (exam_record_id, question_id, user_answer, is_correct, score)
            VALUES (?, ?, ?, ?, ?)
        '''
        cursor = self.db.execute(sql, (exam_record_id, question_id, user_answer,
                                        1 if is_correct else 0, score))
        
        if not is_correct:
            self._update_wrong_question(question_id)
        
        return cursor.lastrowid
    
    def get_exam_records(self) -> List[Dict[str, Any]]:
        sql = '''
            SELECT er.*, p.name as paper_name
            FROM exam_records er
            LEFT JOIN papers p ON er.paper_id = p.id
            ORDER BY er.start_time DESC
        '''
        rows = self.db.query_all(sql)
        return [dict(row) for row in rows]
    
    def get_exam_answers(self, exam_record_id: int) -> List[Dict[str, Any]]:
        sql = '''
            SELECT ea.*, q.content, q.answer
            FROM exam_answers ea
            JOIN questions q ON ea.question_id = q.id
            WHERE ea.exam_record_id = ?
        '''
        rows = self.db.query_all(sql, (exam_record_id,))
        return [dict(row) for row in rows]
