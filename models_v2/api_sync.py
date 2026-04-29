#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API同步模型 - 用于跟踪第三方健康数据API的同步状态
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional, Dict, Any
from enum import Enum

from core.base_models import AuditableEntity


class DataProvider(Enum):
    """数据提供者枚举"""
    APPLE_HEALTH = "apple_health"
    GOOGLE_FIT = "google_fit"
    SAMSUNG_HEALTH = "samsung_health"
    FITBIT = "fitbit"
    STRAVA = "strava"
    MANUAL = "manual"
    CSV_IMPORT = "csv_import"


class SyncStatus(Enum):
    """同步状态枚举"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


class SyncDataType(Enum):
    """同步数据类型枚举"""
    SLEEP = "sleep"
    ACTIVITY = "activity"
    HEART_RATE = "heart_rate"
    NUTRITION = "nutrition"
    WEIGHT = "weight"
    BLOOD_PRESSURE = "blood_pressure"
    BLOOD_GLUCOSE = "blood_glucose"
    ALL = "all"


@dataclass
class APISyncRecord(AuditableEntity):
    """
    API同步记录类
    跟踪每次API同步的详细信息
    """
    
    user_id: int = 0
    provider: DataProvider = DataProvider.APPLE_HEALTH
    
    # 同步类型和状态
    data_type: SyncDataType = SyncDataType.ALL
    status: SyncStatus = SyncStatus.PENDING
    
    # 时间范围
    sync_start_date: Optional[date] = None
    sync_end_date: Optional[date] = None
    requested_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # 统计信息
    total_records_requested: int = 0
    new_records_created: int = 0
    existing_records_updated: int = 0
    records_skipped: int = 0
    records_failed: int = 0
    
    # 错误信息
    error_message: Optional[str] = None
    error_details: Optional[str] = None
    
    # API响应信息
    api_response_code: Optional[int] = None
    api_response_time_ms: Optional[int] = None
    
    # 同步配置
    sync_mode: str = "incremental"  # full, incremental, since_last
    last_synced_at: Optional[datetime] = None
    
    # 额外数据
    metadata: Dict[str, Any] = field(default_factory=dict)
    raw_response: Optional[str] = None
    
    def get_duration_seconds(self) -> Optional[float]:
        """
        获取同步耗时（秒）
        
        Returns:
            同步耗时（秒），如果未完成则返回None
        """
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None
    
    def get_success_rate(self) -> float:
        """
        获取成功率
        
        Returns:
            成功率（0-100）
        """
        if self.total_records_requested == 0:
            return 0.0
        
        successful = self.new_records_created + self.existing_records_updated
        return (successful / self.total_records_requested) * 100
    
    def is_successful(self) -> bool:
        """
        检查同步是否成功
        
        Returns:
            是否成功
        """
        return self.status == SyncStatus.COMPLETED
    
    def has_errors(self) -> bool:
        """
        检查是否有错误
        
        Returns:
            是否有错误
        """
        return self.status in [SyncStatus.FAILED, SyncStatus.PARTIAL] or self.records_failed > 0
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "user_id": self.user_id,
            "provider": self.provider.value,
            "data_type": self.data_type.value,
            "status": self.status.value,
            "sync_start_date": self.sync_start_date.isoformat() if self.sync_start_date else None,
            "sync_end_date": self.sync_end_date.isoformat() if self.sync_end_date else None,
            "requested_at": self.requested_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "total_records_requested": self.total_records_requested,
            "new_records_created": self.new_records_created,
            "existing_records_updated": self.existing_records_updated,
            "records_skipped": self.records_skipped,
            "records_failed": self.records_failed,
            "error_message": self.error_message,
            "error_details": self.error_details,
            "api_response_code": self.api_response_code,
            "api_response_time_ms": self.api_response_time_ms,
            "sync_mode": self.sync_mode,
            "last_synced_at": self.last_synced_at.isoformat() if self.last_synced_at else None,
            "metadata": self.metadata,
            "duration_seconds": self.get_duration_seconds(),
            "success_rate": self.get_success_rate()
        })
        return data


@dataclass
class APIConnection(AuditableEntity):
    """
    API连接类
    存储用户与第三方API的连接信息
    """
    
    user_id: int = 0
    provider: DataProvider = DataProvider.APPLE_HEALTH
    
    # 连接状态
    is_connected: bool = False
    connected_at: Optional[datetime] = None
    disconnected_at: Optional[datetime] = None
    last_connected_at: Optional[datetime] = None
    
    # OAuth凭证（加密存储）
    access_token_encrypted: Optional[str] = None
    refresh_token_encrypted: Optional[str] = None
    token_expires_at: Optional[datetime] = None
    token_type: Optional[str] = None
    
    # 授权范围
    scopes: List[str] = field(default_factory=list)
    granted_scopes: List[str] = field(default_factory=list)
    
    # 同步配置
    auto_sync_enabled: bool = True
    auto_sync_interval_hours: int = 24
    last_auto_sync_at: Optional[datetime] = None
    next_auto_sync_at: Optional[datetime] = None
    
    # 同步历史
    total_sync_count: int = 0
    successful_sync_count: int = 0
    failed_sync_count: int = 0
    last_successful_sync_at: Optional[datetime] = None
    last_failed_sync_at: Optional[datetime] = None
    
    # API配置
    api_base_url: Optional[str] = None
    api_version: Optional[str] = None
    client_id: Optional[str] = None  # 仅存储引用，不存储实际密钥
    
    # 错误统计
    consecutive_failures: int = 0
    last_error_message: Optional[str] = None
    last_error_at: Optional[datetime] = None
    
    # 额外数据
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def needs_token_refresh(self) -> bool:
        """
        检查是否需要刷新令牌
        
        Returns:
            是否需要刷新令牌
        """
        if not self.token_expires_at:
            return False
        
        # 提前5分钟刷新
        refresh_threshold = datetime.now() + timedelta(minutes=5)
        return self.token_expires_at < refresh_threshold
    
    def get_success_rate(self) -> float:
        """
        获取同步成功率
        
        Returns:
            成功率（0-100）
        """
        if self.total_sync_count == 0:
            return 0.0
        return (self.successful_sync_count / self.total_sync_count) * 100
    
    def is_healthy(self) -> bool:
        """
        检查连接是否健康
        
        Returns:
            是否健康
        """
        if not self.is_connected:
            return False
        
        if self.consecutive_failures >= 3:
            return False
        
        if self.needs_token_refresh():
            return False
        
        return True
    
    def record_sync_attempt(self, success: bool, error_message: Optional[str] = None):
        """
        记录同步尝试
        
        Args:
            success: 是否成功
            error_message: 错误信息
        """
        self.total_sync_count += 1
        
        if success:
            self.successful_sync_count += 1
            self.last_successful_sync_at = datetime.now()
            self.consecutive_failures = 0
            self.last_error_message = None
            self.last_error_at = None
        else:
            self.failed_sync_count += 1
            self.last_failed_sync_at = datetime.now()
            self.consecutive_failures += 1
            self.last_error_message = error_message
            self.last_error_at = datetime.now()
        
        self.last_connected_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "user_id": self.user_id,
            "provider": self.provider.value,
            "is_connected": self.is_connected,
            "connected_at": self.connected_at.isoformat() if self.connected_at else None,
            "disconnected_at": self.disconnected_at.isoformat() if self.disconnected_at else None,
            "last_connected_at": self.last_connected_at.isoformat() if self.last_connected_at else None,
            "token_expires_at": self.token_expires_at.isoformat() if self.token_expires_at else None,
            "token_type": self.token_type,
            "scopes": self.scopes,
            "granted_scopes": self.granted_scopes,
            "auto_sync_enabled": self.auto_sync_enabled,
            "auto_sync_interval_hours": self.auto_sync_interval_hours,
            "last_auto_sync_at": self.last_auto_sync_at.isoformat() if self.last_auto_sync_at else None,
            "next_auto_sync_at": self.next_auto_sync_at.isoformat() if self.next_auto_sync_at else None,
            "total_sync_count": self.total_sync_count,
            "successful_sync_count": self.successful_sync_count,
            "failed_sync_count": self.failed_sync_count,
            "last_successful_sync_at": self.last_successful_sync_at.isoformat() if self.last_successful_sync_at else None,
            "last_failed_sync_at": self.last_failed_sync_at.isoformat() if self.last_failed_sync_at else None,
            "api_base_url": self.api_base_url,
            "api_version": self.api_version,
            "consecutive_failures": self.consecutive_failures,
            "last_error_message": self.last_error_message,
            "last_error_at": self.last_error_at.isoformat() if self.last_error_at else None,
            "metadata": self.metadata,
            "needs_token_refresh": self.needs_token_refresh(),
            "success_rate": self.get_success_rate(),
            "is_healthy": self.is_healthy()
        })
        return data
