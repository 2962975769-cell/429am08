#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据验证服务 - 统一的输入验证和解析
"""

from datetime import datetime, date, time
from typing import Any, Optional, Tuple, List, Dict, Callable
import re

from core.exceptions import (
    DataValidationException,
    InvalidDateException,
    InvalidRangeException
)


class InputValidator:
    """
    输入验证器
    提供统一的输入验证和解析方法
    """
    
    # 时间格式正则
    TIME_PATTERN = re.compile(r'^([01]?[0-9]|2[0-3]):([0-5][0-9])$')
    
    # 日期格式正则
    DATE_PATTERN = re.compile(r'^\d{4}-\d{2}-\d{2}$')
    
    # 邮箱格式正则
    EMAIL_PATTERN = re.compile(
        r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    )
    
    # 用户名格式正则（3-50字符，字母数字下划线）
    USERNAME_PATTERN = re.compile(r'^[a-zA-Z0-9_]{3,50}$')
    
    @staticmethod
    def parse_date(
        date_str: str,
        allow_empty: bool = False,
        default_to_today: bool = False
    ) -> Optional[date]:
        """
        解析日期字符串
        
        Args:
            date_str: 日期字符串 (YYYY-MM-DD)
            allow_empty: 是否允许空字符串
            default_to_today: 空值时是否默认为今天
            
        Returns:
            日期对象，如果允许空且为空则返回None
            
        Raises:
            InvalidDateException: 当日期格式无效时
        """
        if not date_str or date_str.strip() == "":
            if allow_empty:
                return None
            if default_to_today:
                return date.today()
            raise InvalidDateException(
                date_value="",
                message="日期不能为空"
            )
        
        date_str = date_str.strip()
        
        # 检查格式
        if not InputValidator.DATE_PATTERN.match(date_str):
            raise InvalidDateException(
                date_value=date_str,
                message=f"日期格式无效: {date_str}，请使用 YYYY-MM-DD 格式"
            )
        
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError as e:
            raise InvalidDateException(
                date_value=date_str,
                message=f"无效的日期: {date_str}",
                original_exception=e
            )
    
    @staticmethod
    def parse_time(
        time_str: str,
        allow_empty: bool = True
    ) -> Optional[time]:
        """
        解析时间字符串
        
        Args:
            time_str: 时间字符串 (HH:MM)
            allow_empty: 是否允许空字符串
            
        Returns:
            时间对象，如果允许空且为空则返回None
            
        Raises:
            DataValidationException: 当时间格式无效时
        """
        if not time_str or time_str.strip() == "":
            if allow_empty:
                return None
            raise DataValidationException(
                message="时间不能为空",
                field="time",
                validation_rule="required"
            )
        
        time_str = time_str.strip()
        
        # 检查格式
        if not InputValidator.TIME_PATTERN.match(time_str):
            raise DataValidationException(
                message=f"时间格式无效: {time_str}，请使用 HH:MM 格式",
                field="time",
                validation_rule="time_format",
                value=time_str
            )
        
        try:
            return datetime.strptime(time_str, "%H:%M").time()
        except ValueError as e:
            raise DataValidationException(
                message=f"无效的时间: {time_str}",
                field="time",
                validation_rule="time_format",
                value=time_str,
                original_exception=e
            )
    
    @staticmethod
    def parse_int(
        value_str: str,
        field_name: str = "value",
        allow_empty: bool = False,
        default_value: Optional[int] = None,
        min_value: Optional[int] = None,
        max_value: Optional[int] = None
    ) -> Optional[int]:
        """
        解析整数
        
        Args:
            value_str: 整数字符串
            field_name: 字段名称（用于错误消息）
            allow_empty: 是否允许空字符串
            default_value: 默认值（当allow_empty为True时使用）
            min_value: 最小值限制
            max_value: 最大值限制
            
        Returns:
            整数值，如果允许空且为空则返回None
            
        Raises:
            DataValidationException: 当格式无效或超出范围时
        """
        if not value_str or value_str.strip() == "":
            if allow_empty:
                return default_value
            raise DataValidationException(
                message=f"{field_name}不能为空",
                field=field_name,
                validation_rule="required"
            )
        
        value_str = value_str.strip()
        
        try:
            value = int(value_str)
        except ValueError:
            raise DataValidationException(
                message=f"{field_name}格式无效: {value_str}，请输入整数",
                field=field_name,
                validation_rule="integer_format",
                value=value_str
            )
        
        # 检查范围
        if min_value is not None and value < min_value:
            raise InvalidRangeException(
                field=field_name,
                value=value,
                min_value=min_value,
                max_value=max_value if max_value else float('inf'),
                message=f"{field_name}不能小于 {min_value}"
            )
        
        if max_value is not None and value > max_value:
            raise InvalidRangeException(
                field=field_name,
                value=value,
                min_value=min_value if min_value is not None else float('-inf'),
                max_value=max_value,
                message=f"{field_name}不能大于 {max_value}"
            )
        
        return value
    
    @staticmethod
    def parse_float(
        value_str: str,
        field_name: str = "value",
        allow_empty: bool = False,
        default_value: Optional[float] = None,
        min_value: Optional[float] = None,
        max_value: Optional[float] = None
    ) -> Optional[float]:
        """
        解析浮点数
        
        Args:
            value_str: 浮点数字符串
            field_name: 字段名称
            allow_empty: 是否允许空字符串
            default_value: 默认值
            min_value: 最小值限制
            max_value: 最大值限制
            
        Returns:
            浮点数值
            
        Raises:
            DataValidationException: 当格式无效或超出范围时
        """
        if not value_str or value_str.strip() == "":
            if allow_empty:
                return default_value
            raise DataValidationException(
                message=f"{field_name}不能为空",
                field=field_name,
                validation_rule="required"
            )
        
        value_str = value_str.strip()
        
        try:
            value = float(value_str)
        except ValueError:
            raise DataValidationException(
                message=f"{field_name}格式无效: {value_str}，请输入数字",
                field=field_name,
                validation_rule="float_format",
                value=value_str
            )
        
        # 检查范围
        if min_value is not None and value < min_value:
            raise InvalidRangeException(
                field=field_name,
                value=value,
                min_value=min_value,
                max_value=max_value if max_value else float('inf'),
                message=f"{field_name}不能小于 {min_value}"
            )
        
        if max_value is not None and value > max_value:
            raise InvalidRangeException(
                field=field_name,
                value=value,
                min_value=min_value if min_value is not None else float('-inf'),
                max_value=max_value,
                message=f"{field_name}不能大于 {max_value}"
            )
        
        return value
    
    @staticmethod
    def validate_email(email: str) -> str:
        """
        验证邮箱格式
        
        Args:
            email: 邮箱地址
            
        Returns:
            标准化的邮箱地址（小写）
            
        Raises:
            DataValidationException: 当邮箱格式无效时
        """
        if not email or email.strip() == "":
            raise DataValidationException(
                message="邮箱地址不能为空",
                field="email",
                validation_rule="required"
            )
        
        email = email.strip().lower()
        
        if not InputValidator.EMAIL_PATTERN.match(email):
            raise DataValidationException(
                message=f"邮箱格式无效: {email}",
                field="email",
                validation_rule="email_format",
                value=email
            )
        
        return email
    
    @staticmethod
    def validate_username(username: str) -> str:
        """
        验证用户名格式
        
        Args:
            username: 用户名
            
        Returns:
            标准化的用户名
            
        Raises:
            DataValidationException: 当用户名格式无效时
        """
        if not username or username.strip() == "":
            raise DataValidationException(
                message="用户名不能为空",
                field="username",
                validation_rule="required"
            )
        
        username = username.strip()
        
        if len(username) < 3:
            raise DataValidationException(
                message="用户名长度至少为3个字符",
                field="username",
                validation_rule="min_length",
                value=username
            )
        
        if len(username) > 50:
            raise DataValidationException(
                message="用户名长度不能超过50个字符",
                field="username",
                validation_rule="max_length",
                value=username
            )
        
        if not InputValidator.USERNAME_PATTERN.match(username):
            raise DataValidationException(
                message="用户名只能包含字母、数字和下划线",
                field="username",
                validation_rule="username_format",
                value=username
            )
        
        return username
    
    @staticmethod
    def validate_password(password: str, confirm_password: Optional[str] = None) -> str:
        """
        验证密码强度
        
        Args:
            password: 密码
            confirm_password: 确认密码（可选）
            
        Returns:
            密码
            
        Raises:
            DataValidationException: 当密码不符合要求时
        """
        if not password:
            raise DataValidationException(
                message="密码不能为空",
                field="password",
                validation_rule="required"
            )
        
        if len(password) < 6:
            raise DataValidationException(
                message="密码长度至少为6个字符",
                field="password",
                validation_rule="min_length",
                value="*" * len(password)
            )
        
        if len(password) > 256:
            raise DataValidationException(
                message="密码长度不能超过256个字符",
                field="password",
                validation_rule="max_length"
            )
        
        # 确认密码匹配
        if confirm_password is not None:
            if password != confirm_password:
                raise DataValidationException(
                    message="两次输入的密码不一致",
                    field="password",
                    validation_rule="password_match"
                )
        
        # 密码强度检查（可选，但建议）
        # 这里可以添加更多密码强度规则
        
        return password
    
    @staticmethod
    def parse_duration_minutes(
        value_str: str,
        field_name: str = "时长",
        allow_empty: bool = False,
        default_value: Optional[int] = None
    ) -> Optional[int]:
        """
        解析时长（分钟）
        
        Args:
            value_str: 时长字符串（可以是分钟或小时，如 "30" 或 "1.5"）
            field_name: 字段名称
            allow_empty: 是否允许空
            default_value: 默认值
            
        Returns:
            分钟数
        """
        if not value_str or value_str.strip() == "":
            if allow_empty:
                return default_value
            raise DataValidationException(
                message=f"{field_name}不能为空",
                field=field_name,
                validation_rule="required"
            )
        
        value_str = value_str.strip()
        
        # 尝试解析为整数（分钟）
        try:
            # 检查是否包含小数点（可能是小时）
            if '.' in value_str:
                hours = float(value_str)
                minutes = int(hours * 60)
            else:
                minutes = int(value_str)
        except ValueError:
            raise DataValidationException(
                message=f"{field_name}格式无效: {value_str}，请输入数字",
                field=field_name,
                validation_rule="duration_format",
                value=value_str
            )
        
        if minutes < 0:
            raise InvalidRangeException(
                field=field_name,
                value=minutes,
                min_value=0,
                max_value=1440,
                message=f"{field_name}不能为负数"
            )
        
        if minutes > 1440:  # 24小时
            raise InvalidRangeException(
                field=field_name,
                value=minutes,
                min_value=0,
                max_value=1440,
                message=f"{field_name}不能超过24小时（1440分钟）"
            )
        
        return minutes
    
    @staticmethod
    def parse_choice(
        value_str: str,
        choices: Dict[str, Any],
        field_name: str = "选项",
        allow_empty: bool = False,
        default_key: Optional[str] = None
    ) -> Any:
        """
        解析选项输入
        
        Args:
            value_str: 用户输入的选项值
            choices: 选项字典 {输入值: 实际值}
            field_name: 字段名称
            allow_empty: 是否允许空
            default_key: 默认选项键
            
        Returns:
            选项对应的实际值
        """
        if not value_str or value_str.strip() == "":
            if allow_empty and default_key is not None:
                return choices.get(default_key)
            raise DataValidationException(
                message=f"{field_name}不能为空",
                field=field_name,
                validation_rule="required"
            )
        
        value_str = value_str.strip()
        
        if value_str not in choices:
            valid_choices = ", ".join(choices.keys())
            raise DataValidationException(
                message=f"无效的{field_name}: {value_str}，有效选项为: {valid_choices}",
                field=field_name,
                validation_rule="valid_choice",
                value=value_str
            )
        
        return choices[value_str]
    
    @staticmethod
    def validate_heart_rate(
        value: int,
        field_name: str = "心率",
        min_rate: int = 30,
        max_rate: int = 220
    ) -> int:
        """
        验证心率值
        
        Args:
            value: 心率值
            field_name: 字段名称
            min_rate: 最小心率
            max_rate: 最大心率
            
        Returns:
            验证后的心率值
        """
        if value < min_rate:
            raise InvalidRangeException(
                field=field_name,
                value=value,
                min_value=min_rate,
                max_value=max_rate,
                message=f"{field_name}过低，应至少为 {min_rate} 次/分钟"
            )
        
        if value > max_rate:
            raise InvalidRangeException(
                field=field_name,
                value=value,
                min_value=min_rate,
                max_value=max_rate,
                message=f"{field_name}过高，应不超过 {max_rate} 次/分钟"
            )
        
        return value
    
    @staticmethod
    def validate_hrv(
        value: float,
        field_name: str = "HRV"
    ) -> float:
        """
        验证心率变异性
        
        Args:
            value: HRV值
            field_name: 字段名称
            
        Returns:
            验证后的HRV值
        """
        if value < 0:
            raise InvalidRangeException(
                field=field_name,
                value=value,
                min_value=0,
                max_value=500,
                message=f"{field_name}不能为负数"
            )
        
        if value > 500:
            raise InvalidRangeException(
                field=field_name,
                value=value,
                min_value=0,
                max_value=500,
                message=f"{field_name}值过高，正常值通常在0-500之间"
            )
        
        return value
    
    @staticmethod
    def validate_sleep_efficiency(
        value: float,
        field_name: str = "睡眠效率"
    ) -> float:
        """
        验证睡眠效率
        
        Args:
            value: 睡眠效率值（0-100）
            field_name: 字段名称
            
        Returns:
            验证后的睡眠效率值
        """
        if value < 0 or value > 100:
            raise InvalidRangeException(
                field=field_name,
                value=value,
                min_value=0,
                max_value=100,
                message=f"{field_name}应在0-100之间"
            )
        
        return value
    
    @staticmethod
    def validate_bmi(
        value: float,
        field_name: str = "BMI"
    ) -> float:
        """
        验证BMI值
        
        Args:
            value: BMI值
            field_name: 字段名称
            
        Returns:
            验证后的BMI值
        """
        if value < 10 or value > 60:
            raise InvalidRangeException(
                field=field_name,
                value=value,
                min_value=10,
                max_value=60,
                message=f"{field_name}值异常，正常值通常在10-60之间"
            )
        
        return value
    
    @staticmethod
    def validate_height(
        value_cm: float,
        field_name: str = "身高"
    ) -> float:
        """
        验证身高
        
        Args:
            value_cm: 身高（厘米）
            field_name: 字段名称
            
        Returns:
            验证后的身高值
        """
        if value_cm < 50 or value_cm > 250:
            raise InvalidRangeException(
                field=field_name,
                value=value_cm,
                min_value=50,
                max_value=250,
                message=f"{field_name}应在50-250厘米之间"
            )
        
        return value_cm
    
    @staticmethod
    def validate_weight(
        value_kg: float,
        field_name: str = "体重"
    ) -> float:
        """
        验证体重
        
        Args:
            value_kg: 体重（公斤）
            field_name: 字段名称
            
        Returns:
            验证后的体重值
        """
        if value_kg < 20 or value_kg > 300:
            raise InvalidRangeException(
                field=field_name,
                value=value_kg,
                min_value=20,
                max_value=300,
                message=f"{field_name}应在20-300公斤之间"
            )
        
        return value_kg


# 便捷函数
def validate_input(
    validator: Callable,
    *args,
    default_return: Any = None,
    show_prompt: bool = False
) -> Tuple[bool, Any, Optional[str]]:
    """
    便捷的输入验证函数
    
    Args:
        validator: 验证函数
        *args: 传递给验证函数的参数
        default_return: 失败时的默认返回值
        show_prompt: 是否显示提示
        
    Returns:
        (成功与否, 结果, 错误消息)
    """
    try:
        result = validator(*args)
        return True, result, None
    except DataValidationException as e:
        if show_prompt:
            print(f"✗ {e.message}")
        return False, default_return, e.message
    except Exception as e:
        if show_prompt:
            print(f"✗ 验证失败: {e}")
        return False, default_return, str(e)
