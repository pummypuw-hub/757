import json
from typing import List, Dict, Optional, Any
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from .database import Database
import logging

logger = logging.getLogger(__name__)


class QuestionDAO:
    def __init__(self):
        self.db = Database()
    
    def add_question(self, content: str, question_type: str, difficulty: str, 
                     answer: str, knowledge_point: Optional[str] = None, 
                     grade: Optional[str] = None, chapter: Optional[str] = None,
                     source: Optional[str] = None, options: Optional[List[str]] = None,
                     analysis: Optional[str] = None) -> int:
        options_json = json.dumps(options, ensure_ascii=False) if options else None
        
        sql = '''
            INSERT INTO questions 
            (content, question_type, difficulty, knowledge_point, grade, chapter, 
             source, options, answer, analysis)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        
        cursor = self.db.execute(sql, (
            content, question_type, difficulty, knowledge_point, grade, chapter,
            source, options_json, answer, analysis
        ))
        
        logger.info(f"添加题目成功，ID: {cursor.lastrowid}")
        return cursor.lastrowid
    
    def update_question(self, question_id: int, content: Optional[str] = None,
                        question_type: Optional[str] = None, difficulty: Optional[str] = None,
                        answer: Optional[str] = None, knowledge_point: Optional[str] = None,
                        grade: Optional[str] = None, chapter: Optional[str] = None,
                        source: Optional[str] = None, options: Optional[List[str]] = None,
                        analysis: Optional[str] = None) -> bool:
        update_fields = []
        update_values = []
        
        if content is not None:
            update_fields.append("content = ?")
            update_values.append(content)
        if question_type is not None:
            update_fields.append("question_type = ?")
            update_values.append(question_type)
        if difficulty is not None:
            update_fields.append("difficulty = ?")
            update_values.append(difficulty)
        if answer is not None:
            update_fields.append("answer = ?")
            update_values.append(answer)
        if knowledge_point is not None:
            update_fields.append("knowledge_point = ?")
            update_values.append(knowledge_point)
        if grade is not None:
            update_fields.append("grade = ?")
            update_values.append(grade)
        if chapter is not None:
            update_fields.append("chapter = ?")
            update_values.append(chapter)
        if source is not None:
            update_fields.append("source = ?")
            update_values.append(source)
        if options is not None:
            update_fields.append("options = ?")
            update_values.append(json.dumps(options, ensure_ascii=False))
        if analysis is not None:
            update_fields.append("analysis = ?")
            update_values.append(analysis)
        
        if not update_fields:
            return False
        
        update_fields.append("updated_at = CURRENT_TIMESTAMP")
        update_values.append(question_id)
        
        sql = f"UPDATE questions SET {', '.join(update_fields)} WHERE id = ?"
        self.db.execute(sql, update_values)
        
        logger.info(f"更新题目成功，ID: {question_id}")
        return True
    
    def delete_question(self, question_id: int) -> bool:
        sql = "DELETE FROM questions WHERE id = ?"
        cursor = self.db.execute(sql, (question_id,))
        
        if cursor.rowcount > 0:
            logger.info(f"删除题目成功，ID: {question_id}")
            return True
        else:
            logger.warning(f"未找到题目，ID: {question_id}")
            return False
    
    def get_question_by_id(self, question_id: int) -> Optional[Dict[str, Any]]:
        sql = "SELECT * FROM questions WHERE id = ?"
        row = self.db.query_one(sql, (question_id,))
        
        if row:
            return self._row_to_dict(row)
        return None
    
    def get_all_questions(self) -> List[Dict[str, Any]]:
        sql = "SELECT * FROM questions ORDER BY created_at DESC"
        rows = self.db.query_all(sql)
        return [self._row_to_dict(row) for row in rows]
    
    def search_questions(self, keyword: Optional[str] = None,
                         question_type: Optional[str] = None,
                         difficulty: Optional[str] = None,
                         knowledge_point: Optional[str] = None,
                         grade: Optional[str] = None,
                         chapter: Optional[str] = None) -> List[Dict[str, Any]]:
        conditions = []
        params = []
        
        if keyword:
            conditions.append("(content LIKE ? OR answer LIKE ? OR analysis LIKE ?)")
            params.extend([f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"])
        if question_type:
            conditions.append("question_type = ?")
            params.append(question_type)
        if difficulty:
            conditions.append("difficulty = ?")
            params.append(difficulty)
        if knowledge_point:
            conditions.append("knowledge_point = ?")
            params.append(knowledge_point)
        if grade:
            conditions.append("grade = ?")
            params.append(grade)
        if chapter:
            conditions.append("chapter LIKE ?")
            params.append(f"%{chapter}%")
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        sql = f"SELECT * FROM questions WHERE {where_clause} ORDER BY created_at DESC"
        
        rows = self.db.query_all(sql, params)
        return [self._row_to_dict(row) for row in rows]
    
    def get_questions_by_ids(self, question_ids: List[int]) -> List[Dict[str, Any]]:
        if not question_ids:
            return []
        
        placeholders = ", ".join(["?"] * len(question_ids))
        sql = f"SELECT * FROM questions WHERE id IN ({placeholders})"
        
        rows = self.db.query_all(sql, question_ids)
        
        question_dict = {self._row_to_dict(row)['id']: self._row_to_dict(row) for row in rows}
        
        return [question_dict[qid] for qid in question_ids if qid in question_dict]
    
    def get_random_questions(self, count: int, question_type: Optional[str] = None,
                             difficulty: Optional[str] = None,
                             knowledge_point: Optional[str] = None) -> List[Dict[str, Any]]:
        conditions = ["1=1"]
        params = []
        
        if question_type:
            conditions.append("question_type = ?")
            params.append(question_type)
        if difficulty:
            conditions.append("difficulty = ?")
            params.append(difficulty)
        if knowledge_point:
            conditions.append("knowledge_point = ?")
            params.append(knowledge_point)
        
        where_clause = " AND ".join(conditions)
        
        sql = f"SELECT * FROM questions WHERE {where_clause} ORDER BY RANDOM() LIMIT ?"
        params.append(count)
        
        rows = self.db.query_all(sql, params)
        return [self._row_to_dict(row) for row in rows]
    
    def get_question_count(self) -> int:
        sql = "SELECT COUNT(*) as count FROM questions"
        row = self.db.query_one(sql)
        return row['count'] if row else 0
    
    def _row_to_dict(self, row) -> Dict[str, Any]:
        result = dict(row)
        if result.get('options'):
            result['options'] = json.loads(result['options'])
        return result
