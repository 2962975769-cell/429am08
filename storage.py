#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据存储模块 - 实现SQLite本地化存储与管理
"""

import sqlite3
import os
from datetime import datetime, date
from typing import List, Optional, Dict, Any
from contextlib import contextmanager

from models import (
    SleepData, ActivityData, HeartRateData, 
    DailyHealthSummary, SleepQuality, ActivityType
)


class DataStorage:
    """数据存储管理器类"""
    
    def __init__(self, db_path: str = "health_data.db"):
        """
        初始化数据存储管理器
        
        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path
        self._initialize_database()
    
    @contextmanager
    def _get_connection(self):
        """获取数据库连接的上下文管理器"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def _initialize_database(self):
        """初始化数据库表结构"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # 创建睡眠数据表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sleep_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL UNIQUE,
                    bedtime TEXT,
                    wake_time TEXT,
                    duration_hours REAL DEFAULT 0.0,
                    quality TEXT DEFAULT '良好',
                    deep_sleep_minutes INTEGER,
                    light_sleep_minutes INTEGER,
                    rem_sleep_minutes INTEGER,
                    awakenings INTEGER DEFAULT 0,
                    sleep_efficiency REAL,
                    source TEXT DEFAULT 'manual',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 创建运动数据表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS activity_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    activity_type TEXT DEFAULT '步行',
                    duration_minutes INTEGER DEFAULT 0,
                    calories_burned INTEGER DEFAULT 0,
                    steps INTEGER,
                    distance_km REAL,
                    average_heart_rate INTEGER,
                    intensity TEXT DEFAULT 'moderate',
                    source TEXT DEFAULT 'manual',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 创建心率数据表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS heart_rate_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL UNIQUE,
                    resting_heart_rate INTEGER DEFAULT 70,
                    average_heart_rate INTEGER,
                    max_heart_rate INTEGER,
                    min_heart_rate INTEGER,
                    hrv_ms REAL,
                    source TEXT DEFAULT 'manual',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 创建索引以提高查询性能
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_sleep_date ON sleep_data(date)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_activity_date ON activity_data(date)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_heart_rate_date ON heart_rate_data(date)')
            
            conn.commit()
    
    # ==================== 睡眠数据操作 ====================
    
    def save_sleep_data(self, sleep_data: SleepData) -> bool:
        """
        保存睡眠数据（如果日期已存在则更新）
        
        Args:
            sleep_data: 睡眠数据对象
        
        Returns:
            是否保存成功
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # 检查是否已存在该日期的数据
                cursor.execute(
                    'SELECT id FROM sleep_data WHERE date = ?',
                    (sleep_data.date.isoformat(),)
                )
                existing = cursor.fetchone()
                
                if existing:
                    # 更新现有数据
                    cursor.execute('''
                        UPDATE sleep_data SET
                            bedtime = ?, wake_time = ?, duration_hours = ?,
                            quality = ?, deep_sleep_minutes = ?, light_sleep_minutes = ?,
                            rem_sleep_minutes = ?, awakenings = ?, sleep_efficiency = ?,
                            source = ?, updated_at = ?
                        WHERE date = ?
                    ''', (
                        sleep_data.bedtime.strftime("%H:%M") if sleep_data.bedtime else None,
                        sleep_data.wake_time.strftime("%H:%M") if sleep_data.wake_time else None,
                        sleep_data.duration_hours,
                        sleep_data.quality.value,
                        sleep_data.deep_sleep_minutes,
                        sleep_data.light_sleep_minutes,
                        sleep_data.rem_sleep_minutes,
                        sleep_data.awakenings,
                        sleep_data.sleep_efficiency,
                        sleep_data.source,
                        datetime.now().isoformat(),
                        sleep_data.date.isoformat()
                    ))
                else:
                    # 插入新数据
                    cursor.execute('''
                        INSERT INTO sleep_data (
                            date, bedtime, wake_time, duration_hours, quality,
                            deep_sleep_minutes, light_sleep_minutes, rem_sleep_minutes,
                            awakenings, sleep_efficiency, source, created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        sleep_data.date.isoformat(),
                        sleep_data.bedtime.strftime("%H:%M") if sleep_data.bedtime else None,
                        sleep_data.wake_time.strftime("%H:%M") if sleep_data.wake_time else None,
                        sleep_data.duration_hours,
                        sleep_data.quality.value,
                        sleep_data.deep_sleep_minutes,
                        sleep_data.light_sleep_minutes,
                        sleep_data.rem_sleep_minutes,
                        sleep_data.awakenings,
                        sleep_data.sleep_efficiency,
                        sleep_data.source,
                        datetime.now().isoformat(),
                        datetime.now().isoformat()
                    ))
                
                conn.commit()
                return True
        except Exception as e:
            print(f"保存睡眠数据失败: {e}")
            return False
    
    def get_sleep_data(self, start_date: datetime, end_date: datetime) -> List[SleepData]:
        """
        获取指定日期范围内的睡眠数据
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            睡眠数据列表
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM sleep_data 
                    WHERE date BETWEEN ? AND ?
                    ORDER BY date ASC
                ''', (
                    start_date.date().isoformat(),
                    end_date.date().isoformat()
                ))
                
                rows = cursor.fetchall()
                sleep_data_list = []
                
                for row in rows:
                    sleep_data = self._row_to_sleep_data(row)
                    sleep_data_list.append(sleep_data)
                
                return sleep_data_list
        except Exception as e:
            print(f"获取睡眠数据失败: {e}")
            return []
    
    def _row_to_sleep_data(self, row: sqlite3.Row) -> SleepData:
        """将数据库行转换为SleepData对象"""
        bedtime = None
        if row['bedtime']:
            bedtime = datetime.strptime(row['bedtime'], "%H:%M").time()
        
        wake_time = None
        if row['wake_time']:
            wake_time = datetime.strptime(row['wake_time'], "%H:%M").time()
        
        quality = SleepQuality.GOOD
        if row['quality']:
            try:
                quality = SleepQuality(row['quality'])
            except ValueError:
                pass
        
        return SleepData(
            date=date.fromisoformat(row['date']),
            bedtime=bedtime,
            wake_time=wake_time,
            duration_hours=row['duration_hours'] or 0.0,
            quality=quality,
            deep_sleep_minutes=row['deep_sleep_minutes'],
            light_sleep_minutes=row['light_sleep_minutes'],
            rem_sleep_minutes=row['rem_sleep_minutes'],
            awakenings=row['awakenings'] or 0,
            sleep_efficiency=row['sleep_efficiency'],
            source=row['source'],
            created_at=datetime.fromisoformat(row['created_at']),
            updated_at=datetime.fromisoformat(row['updated_at'])
        )
    
    def delete_sleep_data(self, target_date: date) -> bool:
        """
        删除指定日期的睡眠数据
        
        Args:
            target_date: 目标日期
        
        Returns:
            是否删除成功
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    'DELETE FROM sleep_data WHERE date = ?',
                    (target_date.isoformat(),)
                )
                conn.commit()
                return True
        except Exception as e:
            print(f"删除睡眠数据失败: {e}")
            return False
    
    # ==================== 运动数据操作 ====================
    
    def save_activity_data(self, activity_data: ActivityData) -> bool:
        """
        保存运动数据
        
        Args:
            activity_data: 运动数据对象
        
        Returns:
            是否保存成功
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO activity_data (
                        date, activity_type, duration_minutes, calories_burned,
                        steps, distance_km, average_heart_rate, intensity,
                        source, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    activity_data.date.isoformat(),
                    activity_data.activity_type.value,
                    activity_data.duration_minutes,
                    activity_data.calories_burned,
                    activity_data.steps,
                    activity_data.distance_km,
                    activity_data.average_heart_rate,
                    activity_data.intensity,
                    activity_data.source,
                    datetime.now().isoformat(),
                    datetime.now().isoformat()
                ))
                
                conn.commit()
                return True
        except Exception as e:
            print(f"保存运动数据失败: {e}")
            return False
    
    def get_activity_data(self, start_date: datetime, end_date: datetime) -> List[ActivityData]:
        """
        获取指定日期范围内的运动数据
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            运动数据列表
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM activity_data 
                    WHERE date BETWEEN ? AND ?
                    ORDER BY date ASC, id ASC
                ''', (
                    start_date.date().isoformat(),
                    end_date.date().isoformat()
                ))
                
                rows = cursor.fetchall()
                activity_data_list = []
                
                for row in rows:
                    activity_data = self._row_to_activity_data(row)
                    activity_data_list.append(activity_data)
                
                return activity_data_list
        except Exception as e:
            print(f"获取运动数据失败: {e}")
            return []
    
    def _row_to_activity_data(self, row: sqlite3.Row) -> ActivityData:
        """将数据库行转换为ActivityData对象"""
        activity_type = ActivityType.WALKING
        if row['activity_type']:
            try:
                activity_type = ActivityType(row['activity_type'])
            except ValueError:
                pass
        
        return ActivityData(
            date=date.fromisoformat(row['date']),
            activity_type=activity_type,
            duration_minutes=row['duration_minutes'] or 0,
            calories_burned=row['calories_burned'] or 0,
            steps=row['steps'],
            distance_km=row['distance_km'],
            average_heart_rate=row['average_heart_rate'],
            intensity=row['intensity'] or 'moderate',
            source=row['source'],
            created_at=datetime.fromisoformat(row['created_at']),
            updated_at=datetime.fromisoformat(row['updated_at'])
        )
    
    def delete_activity_data(self, target_date: date) -> bool:
        """
        删除指定日期的运动数据
        
        Args:
            target_date: 目标日期
        
        Returns:
            是否删除成功
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    'DELETE FROM activity_data WHERE date = ?',
                    (target_date.isoformat(),)
                )
                conn.commit()
                return True
        except Exception as e:
            print(f"删除运动数据失败: {e}")
            return False
    
    # ==================== 心率数据操作 ====================
    
    def save_heart_rate_data(self, heart_rate_data: HeartRateData) -> bool:
        """
        保存心率数据（如果日期已存在则更新）
        
        Args:
            heart_rate_data: 心率数据对象
        
        Returns:
            是否保存成功
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # 检查是否已存在该日期的数据
                cursor.execute(
                    'SELECT id FROM heart_rate_data WHERE date = ?',
                    (heart_rate_data.date.isoformat(),)
                )
                existing = cursor.fetchone()
                
                if existing:
                    # 更新现有数据
                    cursor.execute('''
                        UPDATE heart_rate_data SET
                            resting_heart_rate = ?, average_heart_rate = ?,
                            max_heart_rate = ?, min_heart_rate = ?, hrv_ms = ?,
                            source = ?, updated_at = ?
                        WHERE date = ?
                    ''', (
                        heart_rate_data.resting_heart_rate,
                        heart_rate_data.average_heart_rate,
                        heart_rate_data.max_heart_rate,
                        heart_rate_data.min_heart_rate,
                        heart_rate_data.hrv_ms,
                        heart_rate_data.source,
                        datetime.now().isoformat(),
                        heart_rate_data.date.isoformat()
                    ))
                else:
                    # 插入新数据
                    cursor.execute('''
                        INSERT INTO heart_rate_data (
                            date, resting_heart_rate, average_heart_rate,
                            max_heart_rate, min_heart_rate, hrv_ms,
                            source, created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        heart_rate_data.date.isoformat(),
                        heart_rate_data.resting_heart_rate,
                        heart_rate_data.average_heart_rate,
                        heart_rate_data.max_heart_rate,
                        heart_rate_data.min_heart_rate,
                        heart_rate_data.hrv_ms,
                        heart_rate_data.source,
                        datetime.now().isoformat(),
                        datetime.now().isoformat()
                    ))
                
                conn.commit()
                return True
        except Exception as e:
            print(f"保存心率数据失败: {e}")
            return False
    
    def get_heart_rate_data(self, start_date: datetime, end_date: datetime) -> List[HeartRateData]:
        """
        获取指定日期范围内的心率数据
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            心率数据列表
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM heart_rate_data 
                    WHERE date BETWEEN ? AND ?
                    ORDER BY date ASC
                ''', (
                    start_date.date().isoformat(),
                    end_date.date().isoformat()
                ))
                
                rows = cursor.fetchall()
                heart_rate_data_list = []
                
                for row in rows:
                    heart_rate_data = self._row_to_heart_rate_data(row)
                    heart_rate_data_list.append(heart_rate_data)
                
                return heart_rate_data_list
        except Exception as e:
            print(f"获取心率数据失败: {e}")
            return []
    
    def _row_to_heart_rate_data(self, row: sqlite3.Row) -> HeartRateData:
        """将数据库行转换为HeartRateData对象"""
        return HeartRateData(
            date=date.fromisoformat(row['date']),
            resting_heart_rate=row['resting_heart_rate'] or 70,
            average_heart_rate=row['average_heart_rate'],
            max_heart_rate=row['max_heart_rate'],
            min_heart_rate=row['min_heart_rate'],
            hrv_ms=row['hrv_ms'],
            source=row['source'],
            created_at=datetime.fromisoformat(row['created_at']),
            updated_at=datetime.fromisoformat(row['updated_at'])
        )
    
    def delete_heart_rate_data(self, target_date: date) -> bool:
        """
        删除指定日期的心率数据
        
        Args:
            target_date: 目标日期
        
        Returns:
            是否删除成功
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    'DELETE FROM heart_rate_data WHERE date = ?',
                    (target_date.isoformat(),)
                )
                conn.commit()
                return True
        except Exception as e:
            print(f"删除心率数据失败: {e}")
            return False
    
    # ==================== 综合数据操作 ====================
    
    def get_daily_summary(self, target_date: date) -> DailyHealthSummary:
        """
        获取指定日期的健康汇总
        
        Args:
            target_date: 目标日期
        
        Returns:
            每日健康汇总对象
        """
        start_datetime = datetime.combine(target_date, datetime.min.time())
        end_datetime = datetime.combine(target_date, datetime.max.time())
        
        sleep_data_list = self.get_sleep_data(start_datetime, end_datetime)
        activity_data_list = self.get_activity_data(start_datetime, end_datetime)
        heart_rate_data_list = self.get_heart_rate_data(start_datetime, end_datetime)
        
        return DailyHealthSummary(
            date=target_date,
            sleep_data=sleep_data_list[0] if sleep_data_list else None,
            activity_data=activity_data_list,
            heart_rate_data=heart_rate_data_list[0] if heart_rate_data_list else None
        )
    
    def get_data_date_range(self) -> tuple:
        """
        获取数据库中数据的日期范围
        
        Returns:
            (最早日期, 最晚日期) 元组，如果没有数据则返回 (None, None)
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # 获取所有表中的日期
                dates = []
                
                # 睡眠数据
                cursor.execute('SELECT MIN(date) as min_date, MAX(date) as max_date FROM sleep_data')
                row = cursor.fetchone()
                if row['min_date']:
                    dates.append(date.fromisoformat(row['min_date']))
                    dates.append(date.fromisoformat(row['max_date']))
                
                # 运动数据
                cursor.execute('SELECT MIN(date) as min_date, MAX(date) as max_date FROM activity_data')
                row = cursor.fetchone()
                if row['min_date']:
                    dates.append(date.fromisoformat(row['min_date']))
                    dates.append(date.fromisoformat(row['max_date']))
                
                # 心率数据
                cursor.execute('SELECT MIN(date) as min_date, MAX(date) as max_date FROM heart_rate_data')
                row = cursor.fetchone()
                if row['min_date']:
                    dates.append(date.fromisoformat(row['min_date']))
                    dates.append(date.fromisoformat(row['max_date']))
                
                if not dates:
                    return (None, None)
                
                return (min(dates), max(dates))
        except Exception as e:
            print(f"获取数据日期范围失败: {e}")
            return (None, None)
