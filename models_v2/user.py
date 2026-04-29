#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户模型 - 支持多用户系统
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional, Dict, Any, List
from enum import Enum
import re

from core.base_models import AuditableEntity
from core.exceptions import DataValidationException, InvalidRangeException


class UserRole(Enum):
    """用户角色枚举"""
    USER = "user"
    PREMIUM = "premium"
    ADMIN = "admin"


class UserStatus(Enum):
    """用户状态枚举"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING = "pending"


@dataclass
class User(AuditableEntity):
    """
    用户实体类
    表示系统中的一个用户
    """
    
    # 基本信息
    username: str = ""
    email: str = ""
    hashed_password: str = ""
    
    # 个人信息
    display_name: str = ""
    first_name: str = ""
    last_name: str = ""
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None  # male, female, other, prefer_not_to_say
    
    # 身体信息
    height_cm: Optional[float] = None  # 身高（厘米）
    weight_kg: Optional[float] = None  # 体重（公斤）
    
    # 账户状态
    role: UserRole = UserRole.USER
    status: UserStatus = UserStatus.ACTIVE
    
    # 认证相关
    email_verified: bool = False
    phone_verified: bool = False
    last_login_at: Optional[datetime] = None
    last_password_change_at: Optional[datetime] = None
    
    # API集成状态
    apple_health_connected: bool = False
    google_fit_connected: bool = False
    
    # 偏好设置（引用ID）
    settings_id: Optional[int] = None
    preferences_id: Optional[int] = None
    
    def validate(self) -> bool:
        """
        验证用户数据
        
        Returns:
            数据是否有效
        
        Raises:
            DataValidationException: 当数据无效时
        """
        # 验证用户名
        if not self.username:
            raise DataValidationException(
                message="用户名不能为空",
                field="username",
                value=self.username,
                validation_rule="required"
            )
        
        if len(self.username) < 3:
            raise DataValidationException(
                message="用户名长度至少为3个字符",
                field="username",
                value=self.username,
                validation_rule="min_length"
            )
        
        if len(self.username) > 50:
            raise DataValidationException(
                message="用户名长度不能超过50个字符",
                field="username",
                value=self.username,
                validation_rule="max_length"
            )
        
        # 验证邮箱
        if self.email:
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, self.email):
                raise DataValidationException(
                    message="邮箱格式无效",
                    field="email",
                    value=self.email,
                    validation_rule="email_format"
                )
        
        # 验证身高
        if self.height_cm is not None:
            if self.height_cm < 50 or self.height_cm > 250:
                raise InvalidRangeException(
                    field="height_cm",
                    value=self.height_cm,
                    min_value=50,
                    max_value=250,
                    message="身高超出有效范围（50-250厘米）"
                )
        
        # 验证体重
        if self.weight_kg is not None:
            if self.weight_kg < 20 or self.weight_kg > 300:
                raise InvalidRangeException(
                    field="weight_kg",
                    value=self.weight_kg,
                    min_value=20,
                    max_value=300,
                    message="体重超出有效范围（20-300公斤）"
                )
        
        # 验证年龄
        if self.date_of_birth:
            today = date.today()
            age = today.year - self.date_of_birth.year
            if (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day):
                age -= 1
            
            if age < 0 or age > 150:
                raise InvalidRangeException(
                    field="date_of_birth",
                    value=self.date_of_birth,
                    min_value=0,
                    max_value=150,
                    message="年龄超出有效范围"
                )
        
        return True
    
    def get_full_name(self) -> str:
        """
        获取用户全名
        
        Returns:
            全名，如果没有则返回显示名或用户名
        """
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        elif self.display_name:
            return self.display_name
        else:
            return self.username
    
    def get_age(self) -> Optional[int]:
        """
        获取用户年龄
        
        Returns:
            年龄，如果没有出生日期则返回None
        """
        if not self.date_of_birth:
            return None
        
        today = date.today()
        age = today.year - self.date_of_birth.year
        if (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day):
            age -= 1
        
        return age
    
    def get_bmi(self) -> Optional[float]:
        """
        计算BMI（身体质量指数）
        
        Returns:
            BMI值，如果身高或体重缺失则返回None
        """
        if self.height_cm is None or self.weight_kg is None:
            return None
        
        if self.height_cm <= 0:
            return None
        
        height_m = self.height_cm / 100
        bmi = self.weight_kg / (height_m ** 2)
        
        return round(bmi, 1)
    
    def get_bmi_category(self) -> Optional[str]:
        """
        获取BMI分类
        
        Returns:
            BMI分类描述
        """
        bmi = self.get_bmi()
        if bmi is None:
            return None
        
        if bmi < 18.5:
            return "体重过轻"
        elif bmi < 24:
            return "体重正常"
        elif bmi < 28:
            return "超重"
        else:
            return "肥胖"
    
    def is_admin(self) -> bool:
        """检查是否为管理员"""
        return self.role == UserRole.ADMIN
    
    def is_premium(self) -> bool:
        """检查是否为高级用户"""
        return self.role in [UserRole.PREMIUM, UserRole.ADMIN]
    
    def is_active(self) -> bool:
        """检查账户是否激活"""
        return self.status == UserStatus.ACTIVE
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "username": self.username,
            "email": self.email,
            "display_name": self.display_name,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
            "gender": self.gender,
            "height_cm": self.height_cm,
            "weight_kg": self.weight_kg,
            "role": self.role.value,
            "status": self.status.value,
            "email_verified": self.email_verified,
            "phone_verified": self.phone_verified,
            "last_login_at": self.last_login_at.isoformat() if self.last_login_at else None,
            "apple_health_connected": self.apple_health_connected,
            "google_fit_connected": self.google_fit_connected,
            "age": self.get_age(),
            "bmi": self.get_bmi(),
            "bmi_category": self.get_bmi_category()
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'User':
        """从字典创建用户"""
        base = super().from_dict(data)
        
        date_of_birth = None
        if data.get('date_of_birth'):
            date_of_birth = date.fromisoformat(data['date_of_birth'])
        
        last_login_at = None
        if data.get('last_login_at'):
            last_login_at = datetime.fromisoformat(data['last_login_at'])
        
        role = UserRole.USER
        if data.get('role'):
            try:
                role = UserRole(data['role'])
            except ValueError:
                pass
        
        status = UserStatus.ACTIVE
        if data.get('status'):
            try:
                status = UserStatus(data['status'])
            except ValueError:
                pass
        
        return cls(
            id=base.id,
            created_at=base.created_at,
            updated_at=base.updated_at,
            created_by=base.created_by,
            updated_by=base.updated_by,
            is_active=base.is_active,
            version=base.version,
            username=data.get('username', ''),
            email=data.get('email', ''),
            hashed_password=data.get('hashed_password', ''),
            display_name=data.get('display_name', ''),
            first_name=data.get('first_name', ''),
            last_name=data.get('last_name', ''),
            date_of_birth=date_of_birth,
            gender=data.get('gender'),
            height_cm=data.get('height_cm'),
            weight_kg=data.get('weight_kg'),
            role=role,
            status=status,
            email_verified=data.get('email_verified', False),
            phone_verified=data.get('phone_verified', False),
            last_login_at=last_login_at,
            apple_health_connected=data.get('apple_health_connected', False),
            google_fit_connected=data.get('google_fit_connected', False)
        )


@dataclass
class UserSettings(AuditableEntity):
    """
    用户设置类
    存储用户的应用程序设置
    """
    
    user_id: int = 0
    
    # 语言和主题
    language: str = "zh_CN"
    theme: str = "light"  # light, dark, auto
    
    # 通知设置
    notifications_enabled: bool = True
    email_notifications: bool = True
    push_notifications: bool = True
    weekly_report_enabled: bool = True
    weekly_report_day: int = 0  # 0 = 周一, 6 = 周日
    weekly_report_time: str = "09:00"
    
    # 数据显示设置
    show_heart_rate_variability: bool = True
    show_sleep_stages: bool = True
    show_activity_intensity: bool = True
    
    # 单位设置
    weight_unit: str = "kg"  # kg, lb
    height_unit: str = "cm"  # cm, ft
    temperature_unit: str = "celsius"  # celsius, fahrenheit
    distance_unit: str = "km"  # km, mi
    
    # 健康目标
    sleep_target_hours: float = 7.5
    steps_target: int = 10000
    calories_target: int = 300
    active_minutes_target: int = 30
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "user_id": self.user_id,
            "language": self.language,
            "theme": self.theme,
            "notifications_enabled": self.notifications_enabled,
            "email_notifications": self.email_notifications,
            "push_notifications": self.push_notifications,
            "weekly_report_enabled": self.weekly_report_enabled,
            "weekly_report_day": self.weekly_report_day,
            "weekly_report_time": self.weekly_report_time,
            "show_heart_rate_variability": self.show_heart_rate_variability,
            "show_sleep_stages": self.show_sleep_stages,
            "show_activity_intensity": self.show_activity_intensity,
            "weight_unit": self.weight_unit,
            "height_unit": self.height_unit,
            "temperature_unit": self.temperature_unit,
            "distance_unit": self.distance_unit,
            "sleep_target_hours": self.sleep_target_hours,
            "steps_target": self.steps_target,
            "calories_target": self.calories_target,
            "active_minutes_target": self.active_minutes_target
        })
        return data


@dataclass
class UserPreferences(AuditableEntity):
    """
    用户偏好类
    存储用户的个人偏好和健康相关设置
    """
    
    user_id: int = 0
    
    # 睡眠偏好
    typical_bedtime: str = "23:00"
    typical_wake_time: str = "07:00"
    preferred_sleep_duration: float = 8.0
    
    # 运动偏好
    preferred_activity_types: List[str] = field(default_factory=list)
    typical_activity_time: str = "evening"  # morning, afternoon, evening
    preferred_intensity: str = "moderate"  # low, moderate, high
    
    # 健康目标
    target_weight_kg: Optional[float] = None
    target_bmi: Optional[float] = None
    target_resting_hr: Optional[int] = None
    
    # 通知偏好
    quiet_hours_start: str = "22:00"
    quiet_hours_end: str = "07:00"
    do_not_disturb_during_sleep: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "user_id": self.user_id,
            "typical_bedtime": self.typical_bedtime,
            "typical_wake_time": self.typical_wake_time,
            "preferred_sleep_duration": self.preferred_sleep_duration,
            "preferred_activity_types": self.preferred_activity_types,
            "typical_activity_time": self.typical_activity_time,
            "preferred_intensity": self.preferred_intensity,
            "target_weight_kg": self.target_weight_kg,
            "target_bmi": self.target_bmi,
            "target_resting_hr": self.target_resting_hr,
            "quiet_hours_start": self.quiet_hours_start,
            "quiet_hours_end": self.quiet_hours_end,
            "do_not_disturb_during_sleep": self.do_not_disturb_during_sleep
        })
        return data
