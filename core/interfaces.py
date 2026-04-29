#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
核心接口定义 - 使用抽象基类定义模块间契约
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Generic, TypeVar
from datetime import datetime, date
from contextlib import AbstractContextManager

# 泛型类型
T = TypeVar('T')
ID = TypeVar('ID', int, str)


class IRepository(ABC, Generic[T, ID]):
    """
    仓储接口基类
    定义数据访问的基本操作
    """
    
    @abstractmethod
    def find_by_id(self, entity_id: ID) -> Optional[T]:
        """
        根据ID查找实体
        
        Args:
            entity_id: 实体ID
        
        Returns:
            实体对象，如果不存在则返回None
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[T]:
        """
        查找所有实体
        
        Returns:
            实体列表
        """
        pass
    
    @abstractmethod
    def save(self, entity: T) -> T:
        """
        保存实体（创建或更新）
        
        Args:
            entity: 要保存的实体
        
        Returns:
            保存后的实体
        """
        pass
    
    @abstractmethod
    def delete(self, entity: T) -> bool:
        """
        删除实体
        
        Args:
            entity: 要删除的实体
        
        Returns:
            是否删除成功
        """
        pass
    
    @abstractmethod
    def delete_by_id(self, entity_id: ID) -> bool:
        """
        根据ID删除实体
        
        Args:
            entity_id: 实体ID
        
        Returns:
            是否删除成功
        """
        pass
    
    @abstractmethod
    def count(self) -> int:
        """
        统计实体数量
        
        Returns:
            实体总数
        """
        pass


class IUserRepository(IRepository[Any, int]):
    """
    用户仓储接口
    定义用户数据访问的特定操作
    """
    
    @abstractmethod
    def find_by_username(self, username: str) -> Optional[Any]:
        """
        根据用户名查找用户
        
        Args:
            username: 用户名
        
        Returns:
            用户对象，如果不存在则返回None
        """
        pass
    
    @abstractmethod
    def find_by_email(self, email: str) -> Optional[Any]:
        """
        根据邮箱查找用户
        
        Args:
            email: 邮箱地址
        
        Returns:
            用户对象，如果不存在则返回None
        """
        pass
    
    @abstractmethod
    def exists_by_username(self, username: str) -> bool:
        """
        检查用户名是否已存在
        
        Args:
            username: 用户名
        
        Returns:
            是否存在
        """
        pass
    
    @abstractmethod
    def update_password(self, user_id: int, hashed_password: str) -> bool:
        """
        更新用户密码
        
        Args:
            user_id: 用户ID
            hashed_password: 哈希后的密码
        
        Returns:
            是否更新成功
        """
        pass
    
    @abstractmethod
    def update_last_login(self, user_id: int) -> bool:
        """
        更新最后登录时间
        
        Args:
            user_id: 用户ID
        
        Returns:
            是否更新成功
        """
        pass


class ISleepRepository(IRepository[Any, int]):
    """
    睡眠数据仓储接口
    """
    
    @abstractmethod
    def find_by_user_and_date(
        self, 
        user_id: int, 
        target_date: date
    ) -> Optional[Any]:
        """
        根据用户和日期查找睡眠数据
        
        Args:
            user_id: 用户ID
            target_date: 目标日期
        
        Returns:
            睡眠数据对象，如果不存在则返回None
        """
        pass
    
    @abstractmethod
    def find_by_user_and_date_range(
        self, 
        user_id: int, 
        start_date: date, 
        end_date: date
    ) -> List[Any]:
        """
        根据用户和日期范围查找睡眠数据
        
        Args:
            user_id: 用户ID
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            睡眠数据列表
        """
        pass
    
    @abstractmethod
    def delete_by_user_and_date(
        self, 
        user_id: int, 
        target_date: date
    ) -> bool:
        """
        根据用户和日期删除睡眠数据
        
        Args:
            user_id: 用户ID
            target_date: 目标日期
        
        Returns:
            是否删除成功
        """
        pass
    
    @abstractmethod
    def get_average_duration(
        self, 
        user_id: int, 
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> float:
        """
        获取用户的平均睡眠时长
        
        Args:
            user_id: 用户ID
            start_date: 开始日期（可选）
            end_date: 结束日期（可选）
        
        Returns:
            平均睡眠时长（小时）
        """
        pass


class IActivityRepository(IRepository[Any, int]):
    """
    运动数据仓储接口
    """
    
    @abstractmethod
    def find_by_user_and_date(
        self, 
        user_id: int, 
        target_date: date
    ) -> List[Any]:
        """
        根据用户和日期查找运动数据
        
        Args:
            user_id: 用户ID
            target_date: 目标日期
        
        Returns:
            运动数据列表
        """
        pass
    
    @abstractmethod
    def find_by_user_and_date_range(
        self, 
        user_id: int, 
        start_date: date, 
        end_date: date
    ) -> List[Any]:
        """
        根据用户和日期范围查找运动数据
        
        Args:
            user_id: 用户ID
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            运动数据列表
        """
        pass
    
    @abstractmethod
    def delete_by_user_and_date(
        self, 
        user_id: int, 
        target_date: date
    ) -> bool:
        """
        根据用户和日期删除运动数据
        
        Args:
            user_id: 用户ID
            target_date: 目标日期
        
        Returns:
            是否删除成功
        """
        pass
    
    @abstractmethod
    def get_total_duration(
        self, 
        user_id: int, 
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> int:
        """
        获取用户的总运动时长
        
        Args:
            user_id: 用户ID
            start_date: 开始日期（可选）
            end_date: 结束日期（可选）
        
        Returns:
            总运动时长（分钟）
        """
        pass
    
    @abstractmethod
    def get_total_steps(
        self, 
        user_id: int, 
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> int:
        """
        获取用户的总步数
        
        Args:
            user_id: 用户ID
            start_date: 开始日期（可选）
            end_date: 结束日期（可选）
        
        Returns:
            总步数
        """
        pass


class IHeartRateRepository(IRepository[Any, int]):
    """
    心率数据仓储接口
    """
    
    @abstractmethod
    def find_by_user_and_date(
        self, 
        user_id: int, 
        target_date: date
    ) -> Optional[Any]:
        """
        根据用户和日期查找心率数据
        
        Args:
            user_id: 用户ID
            target_date: 目标日期
        
        Returns:
            心率数据对象，如果不存在则返回None
        """
        pass
    
    @abstractmethod
    def find_by_user_and_date_range(
        self, 
        user_id: int, 
        start_date: date, 
        end_date: date
    ) -> List[Any]:
        """
        根据用户和日期范围查找心率数据
        
        Args:
            user_id: 用户ID
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            心率数据列表
        """
        pass
    
    @abstractmethod
    def delete_by_user_and_date(
        self, 
        user_id: int, 
        target_date: date
    ) -> bool:
        """
        根据用户和日期删除心率数据
        
        Args:
            user_id: 用户ID
            target_date: 目标日期
        
        Returns:
            是否删除成功
        """
        pass
    
    @abstractmethod
    def get_average_resting_hr(
        self, 
        user_id: int, 
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> float:
        """
        获取用户的平均静息心率
        
        Args:
            user_id: 用户ID
            start_date: 开始日期（可选）
            end_date: 结束日期（可选）
        
        Returns:
            平均静息心率
        """
        pass


class IAPIClient(ABC):
    """
    API客户端接口
    定义第三方健康数据API的基本操作
    """
    
    @property
    @abstractmethod
    def provider_name(self) -> str:
        """
        获取API提供者名称
        
        Returns:
            API提供者名称（如：Apple Health, Google Fit）
        """
        pass
    
    @abstractmethod
    def authenticate(self, credentials: Dict[str, Any]) -> bool:
        """
        进行API认证
        
        Args:
            credentials: 认证凭证
        
        Returns:
            是否认证成功
        """
        pass
    
    @abstractmethod
    def is_authenticated(self) -> bool:
        """
        检查是否已认证
        
        Returns:
            是否已认证
        """
        pass
    
    @abstractmethod
    def refresh_token(self) -> bool:
        """
        刷新访问令牌
        
        Returns:
            是否刷新成功
        """
        pass
    
    @abstractmethod
    def get_sleep_data(
        self, 
        start_date: date, 
        end_date: date
    ) -> List[Dict[str, Any]]:
        """
        获取睡眠数据
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            睡眠数据列表
        """
        pass
    
    @abstractmethod
    def get_activity_data(
        self, 
        start_date: date, 
        end_date: date
    ) -> List[Dict[str, Any]]:
        """
        获取运动数据
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            运动数据列表
        """
        pass
    
    @abstractmethod
    def get_heart_rate_data(
        self, 
        start_date: date, 
        end_date: date
    ) -> List[Dict[str, Any]]:
        """
        获取心率数据
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            心率数据列表
        """
        pass
    
    @abstractmethod
    def sync_all_data(
        self, 
        start_date: date, 
        end_date: date
    ) -> Dict[str, int]:
        """
        同步所有类型的数据
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            各类数据同步数量
        """
        pass


class IAnalyzer(ABC):
    """
    分析器接口
    定义数据分析的基本操作
    """
    
    @property
    @abstractmethod
    def analyzer_name(self) -> str:
        """
        获取分析器名称
        
        Returns:
            分析器名称
        """
        pass
    
    @abstractmethod
    def analyze(
        self, 
        data: Any, 
        **kwargs
    ) -> Dict[str, Any]:
        """
        执行分析
        
        Args:
            data: 要分析的数据
            **kwargs: 其他参数
        
        Returns:
            分析结果
        """
        pass
    
    @abstractmethod
    def validate_data(self, data: Any) -> bool:
        """
        验证数据是否适合分析
        
        Args:
            data: 要验证的数据
        
        Returns:
            数据是否有效
        """
        pass


class IReportGenerator(ABC):
    """
    报告生成器接口
    定义报告生成的基本操作
    """
    
    @property
    @abstractmethod
    def report_type(self) -> str:
        """
        获取报告类型
        
        Returns:
            报告类型
        """
        pass
    
    @abstractmethod
    def generate(
        self, 
        data: Dict[str, Any], 
        **kwargs
    ) -> str:
        """
        生成报告
        
        Args:
            data: 报告数据
            **kwargs: 其他参数
        
        Returns:
            报告内容
        """
        pass
    
    @abstractmethod
    def save(
        self, 
        report: str, 
        output_path: str,
        format: str = "txt"
    ) -> bool:
        """
        保存报告
        
        Args:
            report: 报告内容
            output_path: 输出路径
            format: 输出格式
        
        Returns:
            是否保存成功
        """
        pass
    
    @abstractmethod
    def get_template(self) -> str:
        """
        获取报告模板
        
        Returns:
            模板内容
        """
        pass


class IService(ABC):
    """
    服务接口基类
    定义业务逻辑服务的基本操作
    """
    
    @abstractmethod
    def validate_user_access(
        self, 
        user_id: int, 
        resource_id: Optional[int] = None
    ) -> bool:
        """
        验证用户访问权限
        
        Args:
            user_id: 用户ID
            resource_id: 资源ID（可选）
        
        Returns:
            是否有权限访问
        """
        pass
    
    @abstractmethod
    def get_current_user_id(self) -> Optional[int]:
        """
        获取当前用户ID
        
        Returns:
            当前用户ID，如果未登录则返回None
        """
        pass


class IUnitOfWork(ABC):
    """
    工作单元接口
    用于管理事务和多个仓储的协调
    """
    
    @property
    @abstractmethod
    def users(self) -> IUserRepository:
        """获取用户仓储"""
        pass
    
    @property
    @abstractmethod
    def sleep_data(self) -> ISleepRepository:
        """获取睡眠数据仓储"""
        pass
    
    @property
    @abstractmethod
    def activity_data(self) -> IActivityRepository:
        """获取运动数据仓储"""
        pass
    
    @property
    @abstractmethod
    def heart_rate_data(self) -> IHeartRateRepository:
        """获取心率数据仓储"""
        pass
    
    @abstractmethod
    def commit(self) -> bool:
        """提交事务"""
        pass
    
    @abstractmethod
    def rollback(self) -> bool:
        """回滚事务"""
        pass
    
    @abstractmethod
    def __enter__(self) -> 'IUnitOfWork':
        """进入上下文"""
        pass
    
    @abstractmethod
    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        """退出上下文"""
        pass


class IChartGenerator(ABC):
    """
    图表生成器接口
    """
    
    @abstractmethod
    def generate_chart(
        self,
        chart_type: str,
        data: Any,
        **kwargs
    ) -> Any:
        """
        生成图表
        
        Args:
            chart_type: 图表类型
            data: 图表数据
            **kwargs: 其他参数
        
        Returns:
            图表对象
        """
        pass
    
    @abstractmethod
    def save_chart(
        self,
        chart: Any,
        output_path: str,
        format: str = "png",
        dpi: int = 150
    ) -> bool:
        """
        保存图表
        
        Args:
            chart: 图表对象
            output_path: 输出路径
            format: 输出格式
            dpi: 分辨率
        
        Returns:
            是否保存成功
        """
        pass
