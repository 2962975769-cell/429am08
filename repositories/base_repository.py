#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础Repository类 - 定义数据访问的基本操作
"""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Optional, Dict, Any, Type
from contextlib import contextmanager
import sqlite3
import threading

from core.interfaces import IRepository
from core.exceptions import (
    DatabaseException, ConnectionException, QueryException,
    UserNotFoundException, DataValidationException
)
from core.base_models import BaseEntity
from core.config import get_settings, Settings

# 泛型类型
T = TypeVar('T', bound=BaseEntity)
ID = TypeVar('ID', int, str)


class BaseRepository(IRepository[T, ID], ABC, Generic[T, ID]):
    """
    基础Repository抽象类
    定义数据访问的基本操作接口
    """
    
    @property
    @abstractmethod
    def table_name(self) -> str:
        """获取表名"""
        pass
    
    @property
    @abstractmethod
    def entity_class(self) -> Type[T]:
        """获取实体类"""
        pass
    
    @abstractmethod
    def _row_to_entity(self, row: Any) -> T:
        """
        将数据库行转换为实体
        
        Args:
            row: 数据库行
            
        Returns:
            实体对象
        """
        pass
    
    @abstractmethod
    def _entity_to_values(self, entity: T) -> Dict[str, Any]:
        """
        将实体转换为数据库值字典
        
        Args:
            entity: 实体对象
            
        Returns:
            字段值字典
        """
        pass


class SQLiteRepository(BaseRepository[T, ID], Generic[T, ID]):
    """
    SQLite Repository实现类
    基于SQLite的具体数据访问实现
    """
    
    # 线程锁，确保数据库操作线程安全
    _lock = threading.Lock()
    
    def __init__(self, db_path: Optional[str] = None):
        """
        初始化SQLite Repository
        
        Args:
            db_path: 数据库路径，如果为None则使用配置中的路径
        """
        self._settings = get_settings()
        self._db_path = db_path or self._settings.database.path
        self._connection: Optional[sqlite3.Connection] = None
    
    @contextmanager
    def _get_connection(self):
        """
        获取数据库连接的上下文管理器
        
        Yields:
            数据库连接
        """
        conn = None
        try:
            with self._lock:
                conn = sqlite3.connect(self._db_path)
                conn.row_factory = sqlite3.Row
                # 启用外键约束
                conn.execute("PRAGMA foreign_keys = ON")
                # 启用WAL模式以提高并发性能
                conn.execute("PRAGMA journal_mode = WAL")
                
                yield conn
        except sqlite3.OperationalError as e:
            raise ConnectionException(
                message=f"无法连接到数据库: {self._db_path}",
                details={"error": str(e)},
                original_exception=e
            )
        except sqlite3.Error as e:
            raise DatabaseException(
                message=f"数据库操作失败: {str(e)}",
                operation="connection",
                original_exception=e
            )
        finally:
            if conn:
                conn.close()
    
    def _execute_query(
        self, 
        query: str, 
        params: tuple = (),
        fetch_one: bool = False,
        fetch_all: bool = False
    ) -> Any:
        """
        执行查询并处理结果
        
        Args:
            query: SQL查询语句
            params: 查询参数
            fetch_one: 是否获取单行
            fetch_all: 是否获取所有行
            
        Returns:
            查询结果
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                
                if fetch_one:
                    return cursor.fetchone()
                elif fetch_all:
                    return cursor.fetchall()
                else:
                    conn.commit()
                    return cursor.lastrowid
                    
        except sqlite3.IntegrityError as e:
            raise DataValidationException(
                message=f"数据完整性错误: {str(e)}",
                field="integrity",
                validation_rule="constraint",
                original_exception=e
            )
        except sqlite3.ProgrammingError as e:
            raise QueryException(
                message=f"SQL语法错误: {str(e)}",
                query=query[:100] if len(query) > 100 else query,
                original_exception=e
            )
        except sqlite3.Error as e:
            raise QueryException(
                message=f"查询执行失败: {str(e)}",
                query=query[:100] if len(query) > 100 else query,
                original_exception=e
            )
    
    def find_by_id(self, entity_id: ID) -> Optional[T]:
        """
        根据ID查找实体
        
        Args:
            entity_id: 实体ID
            
        Returns:
            实体对象，如果不存在则返回None
        """
        query = f"SELECT * FROM {self.table_name} WHERE id = ? AND is_active = 1"
        row = self._execute_query(query, (entity_id,), fetch_one=True)
        
        if row:
            return self._row_to_entity(row)
        return None
    
    def find_all(self) -> List[T]:
        """
        查找所有实体
        
        Returns:
            实体列表
        """
        query = f"SELECT * FROM {self.table_name} WHERE is_active = 1 ORDER BY id"
        rows = self._execute_query(query, fetch_all=True)
        
        return [self._row_to_entity(row) for row in rows]
    
    def find_by_criteria(
        self, 
        criteria: Dict[str, Any],
        order_by: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[T]:
        """
        根据条件查找实体
        
        Args:
            criteria: 条件字典（字段名: 值）
            order_by: 排序字段
            limit: 限制数量
            
        Returns:
            符合条件的实体列表
        """
        if not criteria:
            return self.find_all()
        
        # 构建WHERE子句
        conditions = []
        params = []
        
        for key, value in criteria.items():
            if value is None:
                conditions.append(f"{key} IS NULL")
            else:
                conditions.append(f"{key} = ?")
                params.append(value)
        
        # 添加is_active条件
        conditions.append("is_active = 1")
        params.append(1)
        
        where_clause = " AND ".join(conditions)
        query = f"SELECT * FROM {self.table_name} WHERE {where_clause}"
        
        if order_by:
            query += f" ORDER BY {order_by}"
        
        if limit:
            query += f" LIMIT {limit}"
        
        rows = self._execute_query(query, tuple(params), fetch_all=True)
        
        return [self._row_to_entity(row) for row in rows]
    
    def find_one_by_criteria(self, criteria: Dict[str, Any]) -> Optional[T]:
        """
        根据条件查找单个实体
        
        Args:
            criteria: 条件字典
            
        Returns:
            实体对象，如果不存在则返回None
        """
        results = self.find_by_criteria(criteria, limit=1)
        return results[0] if results else None
    
    def save(self, entity: T) -> T:
        """
        保存实体（创建或更新）
        
        Args:
            entity: 要保存的实体
            
        Returns:
            保存后的实体
        """
        # 验证实体
        try:
            entity.validate()
        except DataValidationException:
            raise
        except Exception as e:
            raise DataValidationException(
                message=f"实体验证失败: {str(e)}",
                field="entity",
                validation_rule="validation",
                original_exception=e
            )
        
        # 更新时间戳
        entity.mark_updated()
        
        values = self._entity_to_values(entity)
        
        if entity.id is None:
            # 新建实体
            columns = [k for k in values.keys() if k != 'id']
            placeholders = ['?' for _ in columns]
            column_names = ", ".join(columns)
            placeholder_names = ", ".join(placeholders)
            
            query = f"INSERT INTO {self.table_name} ({column_names}) VALUES ({placeholder_names})"
            params = tuple(values[k] for k in columns)
            
            new_id = self._execute_query(query, params)
            entity.id = new_id
        else:
            # 更新实体
            # 检查实体是否存在
            existing = self.find_by_id(entity.id)
            if existing is None:
                raise UserNotFoundException(
                    user_id=entity.id if isinstance(entity.id, int) else 0,
                    message=f"实体不存在，无法更新: ID={entity.id}"
                )
            
            # 增加版本号（乐观锁）
            entity.increment_version()
            
            # 构建UPDATE语句
            set_clauses = [f"{k} = ?" for k in values.keys() if k != 'id']
            params = [values[k] for k in values.keys() if k != 'id']
            params.append(entity.id)
            
            set_clause = ", ".join(set_clauses)
            query = f"UPDATE {self.table_name} SET {set_clause} WHERE id = ?"
            
            self._execute_query(query, tuple(params))
        
        return entity
    
    def delete(self, entity: T) -> bool:
        """
        删除实体（软删除）
        
        Args:
            entity: 要删除的实体
            
        Returns:
            是否删除成功
        """
        if entity.id is None:
            return False
        
        return self.delete_by_id(entity.id)
    
    def delete_by_id(self, entity_id: ID) -> bool:
        """
        根据ID删除实体（软删除）
        
        Args:
            entity_id: 实体ID
            
        Returns:
            是否删除成功
        """
        # 检查实体是否存在
        existing = self.find_by_id(entity_id)
        if existing is None:
            return False
        
        # 软删除：设置is_active为0
        query = f"UPDATE {self.table_name} SET is_active = 0, updated_at = ? WHERE id = ?"
        now = datetime.now().isoformat()
        
        try:
            self._execute_query(query, (now, entity_id))
            return True
        except Exception:
            return False
    
    def hard_delete_by_id(self, entity_id: ID) -> bool:
        """
        硬删除实体（从数据库中永久删除）
        
        Args:
            entity_id: 实体ID
            
        Returns:
            是否删除成功
        """
        query = f"DELETE FROM {self.table_name} WHERE id = ?"
        
        try:
            self._execute_query(query, (entity_id,))
            return True
        except Exception:
            return False
    
    def count(self) -> int:
        """
        统计实体数量
        
        Returns:
            实体总数（激活的）
        """
        query = f"SELECT COUNT(*) as count FROM {self.table_name} WHERE is_active = 1"
        row = self._execute_query(query, fetch_one=True)
        
        return row['count'] if row else 0
    
    def count_by_criteria(self, criteria: Dict[str, Any]) -> int:
        """
        根据条件统计实体数量
        
        Args:
            criteria: 条件字典
            
        Returns:
            符合条件的实体数量
        """
        if not criteria:
            return self.count()
        
        # 构建WHERE子句
        conditions = []
        params = []
        
        for key, value in criteria.items():
            if value is None:
                conditions.append(f"{key} IS NULL")
            else:
                conditions.append(f"{key} = ?")
                params.append(value)
        
        # 添加is_active条件
        conditions.append("is_active = 1")
        params.append(1)
        
        where_clause = " AND ".join(conditions)
        query = f"SELECT COUNT(*) as count FROM {self.table_name} WHERE {where_clause}"
        
        row = self._execute_query(query, tuple(params), fetch_one=True)
        
        return row['count'] if row else 0
    
    def exists(self, entity_id: ID) -> bool:
        """
        检查实体是否存在
        
        Args:
            entity_id: 实体ID
            
        Returns:
            是否存在
        """
        return self.find_by_id(entity_id) is not None
    
    def exists_by_criteria(self, criteria: Dict[str, Any]) -> bool:
        """
        检查符合条件的实体是否存在
        
        Args:
            criteria: 条件字典
            
        Returns:
            是否存在
        """
        return self.count_by_criteria(criteria) > 0


from datetime import datetime
