#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工作单元（Unit of Work）- 管理事务和多个Repository的协调
"""

from typing import Optional, Dict, Any
from contextlib import contextmanager
import sqlite3
import threading

from core.interfaces import IUnitOfWork
from core.exceptions import DatabaseException, ConnectionException
from core.config import get_settings

from .user_repository import UserRepository
from .sleep_repository import SleepRepository
from .activity_repository import ActivityRepository
from .heart_rate_repository import HeartRateRepository


class UnitOfWork(IUnitOfWork):
    """
    工作单元实现类
    管理数据库连接、事务和Repository的生命周期
    """
    
    # 类级别锁
    _class_lock = threading.Lock()
    
    def __init__(self, db_path: Optional[str] = None):
        """
        初始化工作单元
        
        Args:
            db_path: 数据库路径，如果为None则使用配置中的路径
        """
        self._settings = get_settings()
        self._db_path = db_path or self._settings.database.path
        self._connection: Optional[sqlite3.Connection] = None
        self._in_transaction = False
        
        # Repository实例（懒加载）
        self._user_repository: Optional[UserRepository] = None
        self._sleep_repository: Optional[SleepRepository] = None
        self._activity_repository: Optional[ActivityRepository] = None
        self._heart_rate_repository: Optional[HeartRateRepository] = None
    
    def _get_connection(self) -> sqlite3.Connection:
        """
        获取数据库连接
        
        Returns:
            数据库连接
        """
        if self._connection is None:
            try:
                self._connection = sqlite3.connect(
                    self._db_path,
                    isolation_level=None,  # 启用自动提交模式，我们手动管理事务
                    check_same_thread=False
                )
                self._connection.row_factory = sqlite3.Row
                # 启用外键约束
                self._connection.execute("PRAGMA foreign_keys = ON")
                # 启用WAL模式
                self._connection.execute("PRAGMA journal_mode = WAL")
            except sqlite3.OperationalError as e:
                raise ConnectionException(
                    message=f"无法连接到数据库: {self._db_path}",
                    original_exception=e
                )
        
        return self._connection
    
    @property
    def users(self) -> UserRepository:
        """获取用户Repository"""
        if self._user_repository is None:
            self._user_repository = UserRepository(self._db_path)
            # 注入当前连接
            if self._connection:
                self._user_repository._connection = self._connection
        return self._user_repository
    
    @property
    def sleep_data(self) -> SleepRepository:
        """获取睡眠数据Repository"""
        if self._sleep_repository is None:
            self._sleep_repository = SleepRepository(self._db_path)
            if self._connection:
                self._sleep_repository._connection = self._connection
        return self._sleep_repository
    
    @property
    def activity_data(self) -> ActivityRepository:
        """获取运动数据Repository"""
        if self._activity_repository is None:
            self._activity_repository = ActivityRepository(self._db_path)
            if self._connection:
                self._activity_repository._connection = self._connection
        return self._activity_repository
    
    @property
    def heart_rate_data(self) -> HeartRateRepository:
        """获取心率数据Repository"""
        if self._heart_rate_repository is None:
            self._heart_rate_repository = HeartRateRepository(self._db_path)
            if self._connection:
                self._heart_rate_repository._connection = self._connection
        return self._heart_rate_repository
    
    def begin_transaction(self):
        """开始事务"""
        conn = self._get_connection()
        conn.execute("BEGIN TRANSACTION")
        self._in_transaction = True
    
    def commit(self) -> bool:
        """
        提交事务
        
        Returns:
            是否提交成功
        """
        if not self._in_transaction:
            return True
        
        try:
            conn = self._get_connection()
            conn.commit()
            self._in_transaction = False
            return True
        except sqlite3.Error as e:
            self.rollback()
            raise DatabaseException(
                message="提交事务失败",
                operation="commit",
                original_exception=e
            )
    
    def rollback(self) -> bool:
        """
        回滚事务
        
        Returns:
            是否回滚成功
        """
        if not self._in_transaction:
            return True
        
        try:
            conn = self._get_connection()
            conn.rollback()
            self._in_transaction = False
            return True
        except sqlite3.Error as e:
            raise DatabaseException(
                message="回滚事务失败",
                operation="rollback",
                original_exception=e
            )
    
    def close(self):
        """关闭连接"""
        if self._in_transaction:
            self.rollback()
        
        if self._connection:
            self._connection.close()
            self._connection = None
    
    def __enter__(self) -> 'UnitOfWork':
        """进入上下文"""
        self._get_connection()
        self.begin_transaction()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        """
        退出上下文
        
        Args:
            exc_type: 异常类型
            exc_val: 异常值
            exc_tb: 异常追踪
            
        Returns:
            是否处理了异常
        """
        try:
            if exc_type is None:
                self.commit()
            else:
                self.rollback()
                # 重新抛出异常
                return False
        finally:
            self.close()
        
        return True
    
    @contextmanager
    def transaction(self):
        """
        事务上下文管理器
        
        Usage:
            with uow.transaction():
                # 执行数据库操作
                uow.users.save(user)
                # 如果没有异常，自动提交
                # 如果有异常，自动回滚
        """
        self.begin_transaction()
        try:
            yield self
            self.commit()
        except Exception:
            self.rollback()
            raise
        finally:
            self.close()


# 全局工作单元实例（单例模式）
_unit_of_work_instance: Optional[UnitOfWork] = None
_unit_of_work_lock = threading.Lock()


def get_unit_of_work(db_path: Optional[str] = None) -> UnitOfWork:
    """
    获取工作单元实例（单例模式）
    
    Args:
        db_path: 数据库路径
        
    Returns:
        工作单元实例
    """
    global _unit_of_work_instance
    
    with _unit_of_work_lock:
        if _unit_of_work_instance is None:
            _unit_of_work_instance = UnitOfWork(db_path)
        
        return _unit_of_work_instance


def reset_unit_of_work():
    """重置工作单元实例（用于测试）"""
    global _unit_of_work_instance
    
    with _unit_of_work_lock:
        if _unit_of_work_instance is not None:
            _unit_of_work_instance.close()
            _unit_of_work_instance = None


# 创建数据库表的函数
def initialize_database(db_path: Optional[str] = None):
    """
    初始化数据库表结构
    
    Args:
        db_path: 数据库路径
    """
    from datetime import datetime
    
    uow = UnitOfWork(db_path)
    conn = uow._get_connection()
    cursor = conn.cursor()
    
    try:
        # 启用外键
        cursor.execute("PRAGMA foreign_keys = ON")
        
        # 创建用户表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                hashed_password TEXT NOT NULL,
                display_name TEXT DEFAULT '',
                first_name TEXT DEFAULT '',
                last_name TEXT DEFAULT '',
                date_of_birth TEXT,
                gender TEXT,
                height_cm REAL,
                weight_kg REAL,
                role TEXT DEFAULT 'user',
                status TEXT DEFAULT 'active',
                email_verified INTEGER DEFAULT 0,
                phone_verified INTEGER DEFAULT 0,
                last_login_at TEXT,
                last_password_change_at TEXT,
                apple_health_connected INTEGER DEFAULT 0,
                google_fit_connected INTEGER DEFAULT 0,
                is_active INTEGER DEFAULT 1,
                version INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                created_by INTEGER,
                updated_by INTEGER,
                FOREIGN KEY (created_by) REFERENCES users(id),
                FOREIGN KEY (updated_by) REFERENCES users(id)
            )
        ''')
        
        # 创建睡眠数据表（包含user_id外键）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sleep_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                bedtime TEXT,
                wake_time TEXT,
                duration_minutes INTEGER DEFAULT 0,
                quality TEXT DEFAULT '良好',
                quality_score REAL DEFAULT 0.0,
                deep_sleep_minutes INTEGER,
                light_sleep_minutes INTEGER,
                rem_sleep_minutes INTEGER,
                awake_minutes INTEGER,
                awakenings_count INTEGER DEFAULT 0,
                awakenings_duration INTEGER,
                sleep_efficiency REAL,
                time_in_bed_minutes INTEGER,
                average_respiratory_rate REAL,
                average_heart_rate_during_sleep INTEGER,
                lowest_heart_rate_during_sleep INTEGER,
                bedtime_consistency REAL,
                wake_time_consistency REAL,
                room_temperature REAL,
                room_humidity REAL,
                source TEXT DEFAULT 'manual',
                notes TEXT,
                is_active INTEGER DEFAULT 1,
                version INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                created_by INTEGER,
                updated_by INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (created_by) REFERENCES users(id),
                FOREIGN KEY (updated_by) REFERENCES users(id),
                UNIQUE(user_id, date)
            )
        ''')
        
        # 创建运动数据表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                activity_type TEXT DEFAULT '步行',
                activity_name TEXT DEFAULT '',
                start_time TEXT,
                end_time TEXT,
                duration_minutes INTEGER DEFAULT 0,
                calories_burned INTEGER DEFAULT 0,
                active_calories INTEGER,
                basal_calories INTEGER,
                steps INTEGER,
                distance_km REAL,
                distance_miles REAL,
                intensity TEXT DEFAULT 'moderate',
                average_heart_rate INTEGER,
                max_heart_rate INTEGER,
                min_heart_rate INTEGER,
                heart_rate_zone TEXT,
                elevation_gain_meters REAL,
                elevation_loss_meters REAL,
                avg_speed_kmh REAL,
                max_speed_kmh REAL,
                avg_pace_min_km REAL,
                cadence INTEGER,
                training_load REAL,
                vo2max_estimate REAL,
                recovery_time_hours INTEGER,
                device_name TEXT,
                device_model TEXT,
                source TEXT DEFAULT 'manual',
                notes TEXT,
                is_active INTEGER DEFAULT 1,
                version INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                created_by INTEGER,
                updated_by INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (created_by) REFERENCES users(id),
                FOREIGN KEY (updated_by) REFERENCES users(id)
            )
        ''')
        
        # 创建心率数据表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS heart_rate_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                resting_heart_rate INTEGER DEFAULT 70,
                average_heart_rate INTEGER,
                max_heart_rate INTEGER,
                min_heart_rate INTEGER,
                hrv_rmssd_ms REAL,
                hrv_sdnn_ms REAL,
                hrv_lf REAL,
                hrv_hf REAL,
                hrv_lf_hf_ratio REAL,
                zone1_minutes INTEGER,
                zone2_minutes INTEGER,
                zone3_minutes INTEGER,
                zone4_minutes INTEGER,
                zone5_minutes INTEGER,
                resting_heart_rate_trend TEXT,
                hrv_trend TEXT,
                recovery_score REAL,
                device_name TEXT,
                measurement_method TEXT,
                source TEXT DEFAULT 'manual',
                notes TEXT,
                is_active INTEGER DEFAULT 1,
                version INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                created_by INTEGER,
                updated_by INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (created_by) REFERENCES users(id),
                FOREIGN KEY (updated_by) REFERENCES users(id),
                UNIQUE(user_id, date)
            )
        ''')
        
        # 创建API连接表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS api_connections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                provider TEXT NOT NULL,
                is_connected INTEGER DEFAULT 0,
                connected_at TEXT,
                disconnected_at TEXT,
                last_connected_at TEXT,
                access_token_encrypted TEXT,
                refresh_token_encrypted TEXT,
                token_expires_at TEXT,
                token_type TEXT,
                scopes TEXT,
                granted_scopes TEXT,
                auto_sync_enabled INTEGER DEFAULT 1,
                auto_sync_interval_hours INTEGER DEFAULT 24,
                last_auto_sync_at TEXT,
                next_auto_sync_at TEXT,
                total_sync_count INTEGER DEFAULT 0,
                successful_sync_count INTEGER DEFAULT 0,
                failed_sync_count INTEGER DEFAULT 0,
                last_successful_sync_at TEXT,
                last_failed_sync_at TEXT,
                api_base_url TEXT,
                api_version TEXT,
                client_id TEXT,
                consecutive_failures INTEGER DEFAULT 0,
                last_error_message TEXT,
                last_error_at TEXT,
                metadata TEXT,
                is_active INTEGER DEFAULT 1,
                version INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                created_by INTEGER,
                updated_by INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(id),
                UNIQUE(user_id, provider)
            )
        ''')
        
        # 创建同步记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sync_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                provider TEXT NOT NULL,
                data_type TEXT DEFAULT 'all',
                status TEXT DEFAULT 'pending',
                sync_start_date TEXT,
                sync_end_date TEXT,
                requested_at TEXT DEFAULT CURRENT_TIMESTAMP,
                started_at TEXT,
                completed_at TEXT,
                total_records_requested INTEGER DEFAULT 0,
                new_records_created INTEGER DEFAULT 0,
                existing_records_updated INTEGER DEFAULT 0,
                records_skipped INTEGER DEFAULT 0,
                records_failed INTEGER DEFAULT 0,
                error_message TEXT,
                error_details TEXT,
                api_response_code INTEGER,
                api_response_time_ms INTEGER,
                sync_mode TEXT DEFAULT 'incremental',
                last_synced_at TEXT,
                metadata TEXT,
                raw_response TEXT,
                is_active INTEGER DEFAULT 1,
                version INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sleep_user_date ON sleep_data(user_id, date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_activity_user_date ON activity_data(user_id, date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_heart_rate_user_date ON heart_rate_data(user_id, date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_api_connections_user ON api_connections(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sync_records_user ON sync_records(user_id)')
        
        conn.commit()
        print("✓ 数据库初始化完成")
        
    except sqlite3.Error as e:
        conn.rollback()
        raise DatabaseException(
            message="初始化数据库失败",
            operation="initialize_database",
            original_exception=e
        )
    finally:
        uow.close()
