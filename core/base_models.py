#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础模型类 - 定义所有实体的基类
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional, Dict, Any
from abc import ABC
import uuid


@dataclass
class BaseEntity(ABC):
    """
    基础实体类
    所有数据实体的基类
    """
    
    id: Optional[int] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典
        
        Returns:
            字典表示
        """
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaseEntity':
        """
        从字典创建实体
        
        Args:
            data: 字典数据
        
        Returns:
            实体对象
        """
        created_at = None
        if data.get('created_at'):
            created_at = datetime.fromisoformat(data['created_at'])
        
        updated_at = None
        if data.get('updated_at'):
            updated_at = datetime.fromisoformat(data['updated_at'])
        
        return cls(
            id=data.get('id'),
            created_at=created_at or datetime.now(),
            updated_at=updated_at or datetime.now()
        )
    
    def validate(self) -> bool:
        """
        验证实体数据
        
        Returns:
            数据是否有效
        """
        return True
    
    def mark_updated(self):
        """标记实体为已更新"""
        self.updated_at = datetime.now()


@dataclass
class AuditableEntity(BaseEntity):
    """
    可审计实体类
    包含审计字段的实体基类
    """
    
    created_by: Optional[int] = None  # 创建者用户ID
    updated_by: Optional[int] = None  # 更新者用户ID
    is_active: bool = True  # 是否激活
    version: int = 1  # 版本号，用于乐观锁
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "created_by": self.created_by,
            "updated_by": self.updated_by,
            "is_active": self.is_active,
            "version": self.version
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AuditableEntity':
        """从字典创建实体"""
        base = super().from_dict(data)
        return cls(
            id=base.id,
            created_at=base.created_at,
            updated_at=base.updated_at,
            created_by=data.get('created_by'),
            updated_by=data.get('updated_by'),
            is_active=data.get('is_active', True),
            version=data.get('version', 1)
        )
    
    def increment_version(self):
        """增加版本号"""
        self.version += 1


@dataclass
class UserOwnedEntity(AuditableEntity):
    """
    用户拥有的实体类
    所有属于特定用户的数据实体的基类
    """
    
    user_id: int = 0  # 所属用户ID
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "user_id": self.user_id
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'UserOwnedEntity':
        """从字典创建实体"""
        base = super().from_dict(data)
        return cls(
            id=base.id,
            created_at=base.created_at,
            updated_at=base.updated_at,
            created_by=base.created_by,
            updated_by=base.updated_by,
            is_active=base.is_active,
            version=base.version,
            user_id=data.get('user_id', 0)
        )
    
    def is_owner(self, user_id: int) -> bool:
        """
        检查用户是否是数据的拥有者
        
        Args:
            user_id: 用户ID
        
        Returns:
            是否是拥有者
        """
        return self.user_id == user_id


@dataclass
class DateBasedEntity(UserOwnedEntity):
    """
    基于日期的实体类
    所有按日期组织的数据实体的基类
    """
    
    date: date = field(default_factory=date.today)
    source: str = "manual"  # 数据来源: manual, apple_health, google_fit, csv, api
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "date": self.date.isoformat(),
            "source": self.source
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DateBasedEntity':
        """从字典创建实体"""
        base = super().from_dict(data)
        
        entity_date = date.today()
        if data.get('date'):
            entity_date = date.fromisoformat(data['date'])
        
        return cls(
            id=base.id,
            created_at=base.created_at,
            updated_at=base.updated_at,
            created_by=base.created_by,
            updated_by=base.updated_by,
            is_active=base.is_active,
            version=base.version,
            user_id=base.user_id,
            date=entity_date,
            source=data.get('source', 'manual')
        )


class ValueObject:
    """
    值对象基类
    用于表示没有唯一标识的对象
    """
    
    def __eq__(self, other: object) -> bool:
        """相等性比较"""
        if not isinstance(other, self.__class__):
            return False
        return self.__dict__ == other.__dict__
    
    def __hash__(self) -> int:
        """哈希值"""
        return hash(tuple(sorted(self.__dict__.items())))
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return self.__dict__.copy()
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ValueObject':
        """从字典创建值对象"""
        return cls(**data)
