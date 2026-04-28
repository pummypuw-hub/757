from typing import List, Dict, Optional, Any
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from .database import Database
import logging

logger = logging.getLogger(__name__)


class CategoryDAO:
    def __init__(self):
        self.db = Database()
    
    def add_category(self, name: str, category_type: str, 
                     parent_id: Optional[int] = None) -> int:
        sql = '''
            INSERT INTO categories (name, parent_id, category_type)
            VALUES (?, ?, ?)
        '''
        
        cursor = self.db.execute(sql, (name, parent_id, category_type))
        logger.info(f"添加分类成功，ID: {cursor.lastrowid}")
        return cursor.lastrowid
    
    def delete_category(self, category_id: int) -> bool:
        sql = "DELETE FROM categories WHERE id = ?"
        cursor = self.db.execute(sql, (category_id,))
        
        if cursor.rowcount > 0:
            logger.info(f"删除分类成功，ID: {category_id}")
            return True
        else:
            logger.warning(f"未找到分类，ID: {category_id}")
            return False
    
    def get_category_by_id(self, category_id: int) -> Optional[Dict[str, Any]]:
        sql = "SELECT * FROM categories WHERE id = ?"
        row = self.db.query_one(sql, (category_id,))
        return dict(row) if row else None
    
    def get_categories_by_type(self, category_type: str) -> List[Dict[str, Any]]:
        sql = "SELECT * FROM categories WHERE category_type = ? ORDER BY id"
        rows = self.db.query_all(sql, (category_type,))
        return [dict(row) for row in rows]
    
    def get_parent_categories(self) -> List[Dict[str, Any]]:
        sql = "SELECT * FROM categories WHERE parent_id IS NULL ORDER BY id"
        rows = self.db.query_all(sql)
        return [dict(row) for row in rows]
    
    def get_child_categories(self, parent_id: int) -> List[Dict[str, Any]]:
        sql = "SELECT * FROM categories WHERE parent_id = ? ORDER BY id"
        rows = self.db.query_all(sql, (parent_id,))
        return [dict(row) for row in rows]
    
    def get_all_categories(self) -> List[Dict[str, Any]]:
        sql = "SELECT * FROM categories ORDER BY category_type, id"
        rows = self.db.query_all(sql)
        return [dict(row) for row in rows]
    
    def get_category_tree(self) -> List[Dict[str, Any]]:
        parents = self.get_parent_categories()
        tree = []
        
        for parent in parents:
            children = self.get_child_categories(parent['id'])
            parent['children'] = children
            tree.append(parent)
        
        return tree
