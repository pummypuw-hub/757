from typing import List, Dict, Optional, Any
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from .database import Database
import logging

logger = logging.getLogger(__name__)


class PaperDAO:
    def __init__(self):
        self.db = Database()
    
    def add_paper(self, name: str, total_score: float = 100.0, 
                  duration: int = 120, description: Optional[str] = None) -> int:
        sql = '''
            INSERT INTO papers (name, total_score, duration, description)
            VALUES (?, ?, ?, ?)
        '''
        
        cursor = self.db.execute(sql, (name, total_score, duration, description))
        logger.info(f"创建试卷成功，ID: {cursor.lastrowid}")
        return cursor.lastrowid
    
    def update_paper(self, paper_id: int, name: Optional[str] = None,
                     total_score: Optional[float] = None,
                     duration: Optional[int] = None,
                     description: Optional[str] = None) -> bool:
        update_fields = []
        update_values = []
        
        if name is not None:
            update_fields.append("name = ?")
            update_values.append(name)
        if total_score is not None:
            update_fields.append("total_score = ?")
            update_values.append(total_score)
        if duration is not None:
            update_fields.append("duration = ?")
            update_values.append(duration)
        if description is not None:
            update_fields.append("description = ?")
            update_values.append(description)
        
        if not update_fields:
            return False
        
        update_fields.append("updated_at = CURRENT_TIMESTAMP")
        update_values.append(paper_id)
        
        sql = f"UPDATE papers SET {', '.join(update_fields)} WHERE id = ?"
        self.db.execute(sql, update_values)
        
        logger.info(f"更新试卷成功，ID: {paper_id}")
        return True
    
    def delete_paper(self, paper_id: int) -> bool:
        self.db.execute("DELETE FROM paper_questions WHERE paper_id = ?", (paper_id,))
        
        sql = "DELETE FROM papers WHERE id = ?"
        cursor = self.db.execute(sql, (paper_id,))
        
        if cursor.rowcount > 0:
            logger.info(f"删除试卷成功，ID: {paper_id}")
            return True
        else:
            logger.warning(f"未找到试卷，ID: {paper_id}")
            return False
    
    def get_paper_by_id(self, paper_id: int) -> Optional[Dict[str, Any]]:
        sql = "SELECT * FROM papers WHERE id = ?"
        row = self.db.query_one(sql, (paper_id,))
        return dict(row) if row else None
    
    def get_all_papers(self) -> List[Dict[str, Any]]:
        sql = "SELECT * FROM papers ORDER BY created_at DESC"
        rows = self.db.query_all(sql)
        return [dict(row) for row in rows]
    
    def add_question_to_paper(self, paper_id: int, question_id: int, 
                               score: float, order_index: int) -> int:
        sql = '''
            INSERT INTO paper_questions (paper_id, question_id, score, order_index)
            VALUES (?, ?, ?, ?)
        '''
        
        cursor = self.db.execute(sql, (paper_id, question_id, score, order_index))
        return cursor.lastrowid
    
    def update_question_in_paper(self, paper_id: int, question_id: int,
                                  score: Optional[float] = None,
                                  order_index: Optional[int] = None) -> bool:
        update_fields = []
        update_values = []
        
        if score is not None:
            update_fields.append("score = ?")
            update_values.append(score)
        if order_index is not None:
            update_fields.append("order_index = ?")
            update_values.append(order_index)
        
        if not update_fields:
            return False
        
        update_values.extend([paper_id, question_id])
        
        sql = f'''
            UPDATE paper_questions 
            SET {', '.join(update_fields)} 
            WHERE paper_id = ? AND question_id = ?
        '''
        self.db.execute(sql, update_values)
        return True
    
    def remove_question_from_paper(self, paper_id: int, question_id: int) -> bool:
        sql = "DELETE FROM paper_questions WHERE paper_id = ? AND question_id = ?"
        cursor = self.db.execute(sql, (paper_id, question_id))
        return cursor.rowcount > 0
    
    def get_paper_questions(self, paper_id: int) -> List[Dict[str, Any]]:
        sql = '''
            SELECT pq.*, q.content, q.question_type, q.difficulty, q.options, q.answer
            FROM paper_questions pq
            JOIN questions q ON pq.question_id = q.id
            WHERE pq.paper_id = ?
            ORDER BY pq.order_index
        '''
        rows = self.db.query_all(sql, (paper_id,))
        return [dict(row) for row in rows]
    
    def clear_paper_questions(self, paper_id: int) -> None:
        sql = "DELETE FROM paper_questions WHERE paper_id = ?"
        self.db.execute(sql, (paper_id,))
