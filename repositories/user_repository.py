#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户Repository - 用户数据访问层
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, date

from .base_repository import SQLiteRepository
from models_v2.user import User, UserRole, UserStatus
from core.interfaces import IUserRepository
from core.exceptions import (
    UserNotFoundException, DataValidationException,
    DatabaseException, QueryException
)


class UserRepository(SQLiteRepository[User, int], IUserRepository):
    """
    用户Repository实现类
    """
    
    @property
    def table_name(self) -> str:
        return "users"
    
    @property
    def entity_class(self) -> type:
        return User
    
    def _row_to_entity(self, row) -> User:
        """将数据库行转换为User实体"""
        # 处理日期
        date_of_birth = None
        if row.get('date_of_birth'):
            date_of_birth = date.fromisoformat(row['date_of_birth'])
        
        # 处理日期时间
        last_login_at = None
        if row.get('last_login_at'):
            last_login_at = datetime.fromisoformat(row['last_login_at'])
        
        last_password_change_at = None
        if row.get('last_password_change_at'):
            last_password_change_at = datetime.fromisoformat(row['last_password_change_at'])
        
        # 处理枚举
        role = UserRole.USER
        if row.get('role'):
            try:
                role = UserRole(row['role'])
            except ValueError:
                pass
        
        status = UserStatus.ACTIVE
        if row.get('status'):
            try:
                status = UserStatus(row['status'])
            except ValueError:
                pass
        
        return User(
            id=row['id'],
            created_at=datetime.fromisoformat(row['created_at']) if row.get('created_at') else datetime.now(),
            updated_at=datetime.fromisoformat(row['updated_at']) if row.get('updated_at') else datetime.now(),
            created_by=row.get('created_by'),
            updated_by=row.get('updated_by'),
            is_active=row.get('is_active', True),
            version=row.get('version', 1),
            username=row.get('username', ''),
            email=row.get('email', ''),
            hashed_password=row.get('hashed_password', ''),
            display_name=row.get('display_name', ''),
            first_name=row.get('first_name', ''),
            last_name=row.get('last_name', ''),
            date_of_birth=date_of_birth,
            gender=row.get('gender'),
            height_cm=row.get('height_cm'),
            weight_kg=row.get('weight_kg'),
            role=role,
            status=status,
            email_verified=row.get('email_verified', False),
            phone_verified=row.get('phone_verified', False),
            last_login_at=last_login_at,
            last_password_change_at=last_password_change_at,
            apple_health_connected=row.get('apple_health_connected', False),
            google_fit_connected=row.get('google_fit_connected', False)
        )
    
    def _entity_to_values(self, entity: User) -> Dict[str, Any]:
        """将User实体转换为数据库值字典"""
        return {
            'id': entity.id,
            'username': entity.username,
            'email': entity.email,
            'hashed_password': entity.hashed_password,
            'display_name': entity.display_name,
            'first_name': entity.first_name,
            'last_name': entity.last_name,
            'date_of_birth': entity.date_of_birth.isoformat() if entity.date_of_birth else None,
            'gender': entity.gender,
            'height_cm': entity.height_cm,
            'weight_kg': entity.weight_kg,
            'role': entity.role.value,
            'status': entity.status.value,
            'email_verified': entity.email_verified,
            'phone_verified': entity.phone_verified,
            'last_login_at': entity.last_login_at.isoformat() if entity.last_login_at else None,
            'last_password_change_at': entity.last_password_change_at.isoformat() if entity.last_password_change_at else None,
            'apple_health_connected': entity.apple_health_connected,
            'google_fit_connected': entity.google_fit_connected,
            'is_active': entity.is_active,
            'version': entity.version,
            'created_at': entity.created_at.isoformat(),
            'updated_at': entity.updated_at.isoformat(),
            'created_by': entity.created_by,
            'updated_by': entity.updated_by
        }
    
    def find_by_username(self, username: str) -> Optional[User]:
        """
        根据用户名查找用户
        
        Args:
            username: 用户名
            
        Returns:
            用户对象，如果不存在则返回None
        """
        return self.find_one_by_criteria({'username': username})
    
    def find_by_email(self, email: str) -> Optional[User]:
        """
        根据邮箱查找用户
        
        Args:
            email: 邮箱地址
            
        Returns:
            用户对象，如果不存在则返回None
        """
        return self.find_one_by_criteria({'email': email})
    
    def exists_by_username(self, username: str) -> bool:
        """
        检查用户名是否已存在
        
        Args:
            username: 用户名
            
        Returns:
            是否存在
        """
        return self.exists_by_criteria({'username': username})
    
    def update_password(self, user_id: int, hashed_password: str) -> bool:
        """
        更新用户密码
        
        Args:
            user_id: 用户ID
            hashed_password: 哈希后的密码
            
        Returns:
            是否更新成功
        """
        # 检查用户是否存在
        user = self.find_by_id(user_id)
        if user is None:
            raise UserNotFoundException(user_id=user_id)
        
        now = datetime.now()
        
        query = """
            UPDATE users 
            SET hashed_password = ?, last_password_change_at = ?, updated_at = ?
            WHERE id = ?
        """
        
        try:
            self._execute_query(query, (
                hashed_password,
                now.isoformat(),
                now.isoformat(),
                user_id
            ))
            return True
        except Exception as e:
            raise DatabaseException(
                message="更新密码失败",
                operation="update_password",
                original_exception=e
            )
    
    def update_last_login(self, user_id: int) -> bool:
        """
        更新最后登录时间
        
        Args:
            user_id: 用户ID
            
        Returns:
            是否更新成功
        """
        # 检查用户是否存在
        user = self.find_by_id(user_id)
        if user is None:
            raise UserNotFoundException(user_id=user_id)
        
        now = datetime.now()
        
        query = """
            UPDATE users 
            SET last_login_at = ?, updated_at = ?
            WHERE id = ?
        """
        
        try:
            self._execute_query(query, (
                now.isoformat(),
                now.isoformat(),
                user_id
            ))
            return True
        except Exception as e:
            raise DatabaseException(
                message="更新最后登录时间失败",
                operation="update_last_login",
                original_exception=e
            )
    
    def update_email_verified(self, user_id: int, verified: bool = True) -> bool:
        """
        更新邮箱验证状态
        
        Args:
            user_id: 用户ID
            verified: 是否验证
            
        Returns:
            是否更新成功
        """
        user = self.find_by_id(user_id)
        if user is None:
            raise UserNotFoundException(user_id=user_id)
        
        now = datetime.now()
        
        query = """
            UPDATE users 
            SET email_verified = ?, updated_at = ?
            WHERE id = ?
        """
        
        try:
            self._execute_query(query, (
                verified,
                now.isoformat(),
                user_id
            ))
            return True
        except Exception as e:
            raise DatabaseException(
                message="更新邮箱验证状态失败",
                operation="update_email_verified",
                original_exception=e
            )
    
    def update_api_connection(
        self, 
        user_id: int, 
        provider: str, 
        connected: bool = True
    ) -> bool:
        """
        更新API连接状态
        
        Args:
            user_id: 用户ID
            provider: API提供者（apple_health 或 google_fit）
            connected: 是否连接
            
        Returns:
            是否更新成功
        """
        user = self.find_by_id(user_id)
        if user is None:
            raise UserNotFoundException(user_id=user_id)
        
        if provider not in ['apple_health', 'google_fit']:
            raise DataValidationException(
                message=f"无效的API提供者: {provider}",
                field="provider",
                validation_rule="valid_provider"
            )
        
        now = datetime.now()
        column = f"{provider}_connected"
        
        query = f"""
            UPDATE users 
            SET {column} = ?, updated_at = ?
            WHERE id = ?
        """
        
        try:
            self._execute_query(query, (
                connected,
                now.isoformat(),
                user_id
            ))
            return True
        except Exception as e:
            raise DatabaseException(
                message=f"更新{provider}连接状态失败",
                operation="update_api_connection",
                original_exception=e
            )
    
    def get_users_by_role(self, role: UserRole) -> List[User]:
        """
        根据角色获取用户列表
        
        Args:
            role: 用户角色
            
        Returns:
            用户列表
        """
        return self.find_by_criteria({'role': role.value})
    
    def get_active_users(self) -> List[User]:
        """
        获取所有激活用户
        
        Returns:
            激活用户列表
        """
        return self.find_by_criteria({'status': UserStatus.ACTIVE.value})
    
    def search_users(self, keyword: str) -> List[User]:
        """
        搜索用户
        
        Args:
            keyword: 搜索关键词
            
        Returns:
            匹配的用户列表
        """
        query = """
            SELECT * FROM users 
            WHERE is_active = 1 
            AND (username LIKE ? OR email LIKE ? OR display_name LIKE ?)
            ORDER BY username
        """
        
        search_pattern = f"%{keyword}%"
        
        try:
            rows = self._execute_query(
                query, 
                (search_pattern, search_pattern, search_pattern),
                fetch_all=True
            )
            
            return [self._row_to_entity(row) for row in rows]
        except Exception as e:
            raise QueryException(
                message="搜索用户失败",
                query=query,
                original_exception=e
            )
    
    def get_user_stats(self, user_id: int) -> Dict[str, Any]:
        """
        获取用户统计信息
        
        Args:
            user_id: 用户ID
            
        Returns:
            统计信息字典
        """
        user = self.find_by_id(user_id)
        if user is None:
            raise UserNotFoundException(user_id=user_id)
        
        stats = {
            'user_id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role.value,
            'status': user.status.value,
            'age': user.get_age(),
            'bmi': user.get_bmi(),
            'bmi_category': user.get_bmi_category(),
            'apple_health_connected': user.apple_health_connected,
            'google_fit_connected': user.google_fit_connected,
            'email_verified': user.email_verified,
            'last_login_at': user.last_login_at.isoformat() if user.last_login_at else None,
            'account_created_at': user.created_at.isoformat()
        }
        
        return stats
