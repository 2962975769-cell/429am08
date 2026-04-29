#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
睡眠数据Repository - 睡眠数据访问层
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, date, timedelta

from .base_repository import SQLiteRepository
from models_v2.health_data import SleepDataV2, SleepQuality
from core.interfaces import ISleepRepository
from core.exceptions import (
    DatabaseException, QueryException, DataValidationException,
    InvalidRangeException
)


class SleepRepository(SQLiteRepository[SleepDataV2, int], ISleepRepository):
    """
    睡眠数据Repository实现类
    """
    
    @property
    def table_name(self) -> str:
        return "sleep_data"
    
    @property
    def entity_class(self) -> type:
        return SleepDataV2
    
    def _row_to_entity(self, row) -> SleepDataV2:
        """将数据库行转换为SleepDataV2实体"""
        # 处理时间
        bedtime = None
        if row.get('bedtime'):
            bedtime = datetime.strptime(row['bedtime'], "%H:%M").time()
        
        wake_time = None
        if row.get('wake_time'):
            wake_time = datetime.strptime(row['wake_time'], "%H:%M").time()
        
        # 处理日期
        entity_date = date.today()
        if row.get('date'):
            entity_date = date.fromisoformat(row['date'])
        
        # 处理枚举
        quality = SleepQuality.GOOD
        if row.get('quality'):
            try:
                quality = SleepQuality(row['quality'])
            except ValueError:
                pass
        
        return SleepDataV2(
            id=row['id'],
            created_at=datetime.fromisoformat(row['created_at']) if row.get('created_at') else datetime.now(),
            updated_at=datetime.fromisoformat(row['updated_at']) if row.get('updated_at') else datetime.now(),
            created_by=row.get('created_by'),
            updated_by=row.get('updated_by'),
            is_active=row.get('is_active', True),
            version=row.get('version', 1),
            user_id=row.get('user_id', 0),
            date=entity_date,
            source=row.get('source', 'manual'),
            bedtime=bedtime,
            wake_time=wake_time,
            duration_minutes=row.get('duration_minutes', 0),
            quality=quality,
            quality_score=row.get('quality_score', 0.0),
            deep_sleep_minutes=row.get('deep_sleep_minutes'),
            light_sleep_minutes=row.get('light_sleep_minutes'),
            rem_sleep_minutes=row.get('rem_sleep_minutes'),
            awake_minutes=row.get('awake_minutes'),
            awakenings_count=row.get('awakenings_count', 0),
            awakenings_duration=row.get('awakenings_duration'),
            sleep_efficiency=row.get('sleep_efficiency'),
            time_in_bed_minutes=row.get('time_in_bed_minutes'),
            average_respiratory_rate=row.get('average_respiratory_rate'),
            average_heart_rate_during_sleep=row.get('average_heart_rate_during_sleep'),
            lowest_heart_rate_during_sleep=row.get('lowest_heart_rate_during_sleep'),
            bedtime_consistency=row.get('bedtime_consistency'),
            wake_time_consistency=row.get('wake_time_consistency'),
            room_temperature=row.get('room_temperature'),
            room_humidity=row.get('room_humidity'),
            notes=row.get('notes')
        )
    
    def _entity_to_values(self, entity: SleepDataV2) -> Dict[str, Any]:
        """将SleepDataV2实体转换为数据库值字典"""
        return {
            'id': entity.id,
            'user_id': entity.user_id,
            'date': entity.date.isoformat(),
            'bedtime': entity.bedtime.strftime("%H:%M") if entity.bedtime else None,
            'wake_time': entity.wake_time.strftime("%H:%M") if entity.wake_time else None,
            'duration_minutes': entity.duration_minutes,
            'quality': entity.quality.value,
            'quality_score': entity.quality_score,
            'deep_sleep_minutes': entity.deep_sleep_minutes,
            'light_sleep_minutes': entity.light_sleep_minutes,
            'rem_sleep_minutes': entity.rem_sleep_minutes,
            'awake_minutes': entity.awake_minutes,
            'awakenings_count': entity.awakenings_count,
            'awakenings_duration': entity.awakenings_duration,
            'sleep_efficiency': entity.sleep_efficiency,
            'time_in_bed_minutes': entity.time_in_bed_minutes,
            'average_respiratory_rate': entity.average_respiratory_rate,
            'average_heart_rate_during_sleep': entity.average_heart_rate_during_sleep,
            'lowest_heart_rate_during_sleep': entity.lowest_heart_rate_during_sleep,
            'bedtime_consistency': entity.bedtime_consistency,
            'wake_time_consistency': entity.wake_time_consistency,
            'room_temperature': entity.room_temperature,
            'room_humidity': entity.room_humidity,
            'source': entity.source,
            'notes': entity.notes,
            'is_active': entity.is_active,
            'version': entity.version,
            'created_at': entity.created_at.isoformat(),
            'updated_at': entity.updated_at.isoformat(),
            'created_by': entity.created_by,
            'updated_by': entity.updated_by
        }
    
    def find_by_user_and_date(
        self, 
        user_id: int, 
        target_date: date
    ) -> Optional[SleepDataV2]:
        """
        根据用户和日期查找睡眠数据
        
        Args:
            user_id: 用户ID
            target_date: 目标日期
            
        Returns:
            睡眠数据对象，如果不存在则返回None
        """
        return self.find_one_by_criteria({
            'user_id': user_id,
            'date': target_date.isoformat()
        })
    
    def find_by_user_and_date_range(
        self, 
        user_id: int, 
        start_date: date, 
        end_date: date
    ) -> List[SleepDataV2]:
        """
        根据用户和日期范围查找睡眠数据
        
        Args:
            user_id: 用户ID
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            睡眠数据列表
        """
        query = """
            SELECT * FROM sleep_data 
            WHERE user_id = ? AND date >= ? AND date <= ? AND is_active = 1
            ORDER BY date ASC
        """
        
        try:
            rows = self._execute_query(
                query,
                (user_id, start_date.isoformat(), end_date.isoformat()),
                fetch_all=True
            )
            
            return [self._row_to_entity(row) for row in rows]
        except Exception as e:
            raise QueryException(
                message="查询睡眠数据失败",
                query=query,
                original_exception=e
            )
    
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
        if start_date and end_date:
            query = """
                SELECT AVG(duration_minutes) as avg_duration
                FROM sleep_data 
                WHERE user_id = ? AND date >= ? AND date <= ? AND is_active = 1
            """
            params = (user_id, start_date.isoformat(), end_date.isoformat())
        else:
            query = """
                SELECT AVG(duration_minutes) as avg_duration
                FROM sleep_data 
                WHERE user_id = ? AND is_active = 1
            """
            params = (user_id,)
        
        try:
            row = self._execute_query(query, params, fetch_one=True)
            
            if row and row['avg_duration']:
                return row['avg_duration'] / 60.0  # 转换为小时
            return 0.0
        except Exception as e:
            raise QueryException(
                message="计算平均睡眠时长失败",
                query=query,
                original_exception=e
            )
    
    def get_sleep_statistics(
        self,
        user_id: int,
        start_date: date,
        end_date: date
    ) -> Dict[str, Any]:
        """
        获取睡眠统计信息
        
        Args:
            user_id: 用户ID
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            统计信息字典
        """
        query = """
            SELECT 
                COUNT(*) as total_days,
                AVG(duration_minutes) as avg_duration_minutes,
                SUM(duration_minutes) as total_duration_minutes,
                AVG(quality_score) as avg_quality_score,
                AVG(sleep_efficiency) as avg_sleep_efficiency,
                AVG(awakenings_count) as avg_awakenings_count,
                AVG(deep_sleep_minutes) as avg_deep_sleep_minutes,
                AVG(light_sleep_minutes) as avg_light_sleep_minutes,
                AVG(rem_sleep_minutes) as avg_rem_sleep_minutes
            FROM sleep_data 
            WHERE user_id = ? AND date >= ? AND date <= ? AND is_active = 1
        """
        
        try:
            row = self._execute_query(
                query,
                (user_id, start_date.isoformat(), end_date.isoformat()),
                fetch_one=True
            )
            
            if not row or row['total_days'] == 0:
                return {
                    'total_days': 0,
                    'avg_duration_hours': 0.0,
                    'total_duration_hours': 0.0,
                    'avg_quality_score': 0.0,
                    'avg_sleep_efficiency': 0.0,
                    'avg_awakenings_count': 0
                }
            
            return {
                'total_days': row['total_days'],
                'avg_duration_hours': (row['avg_duration_minutes'] or 0) / 60.0,
                'total_duration_hours': (row['total_duration_minutes'] or 0) / 60.0,
                'avg_quality_score': row['avg_quality_score'] or 0.0,
                'avg_sleep_efficiency': row['avg_sleep_efficiency'] or 0.0,
                'avg_awakenings_count': row['avg_awakenings_count'] or 0.0,
                'avg_deep_sleep_minutes': row['avg_deep_sleep_minutes'],
                'avg_light_sleep_minutes': row['avg_light_sleep_minutes'],
                'avg_rem_sleep_minutes': row['avg_rem_sleep_minutes']
            }
        except Exception as e:
            raise QueryException(
                message="获取睡眠统计失败",
                query=query,
                original_exception=e
            )
    
    def delete_by_user_and_date(
        self, 
        user_id: int, 
        target_date: date
    ) -> bool:
        """
        根据用户和日期删除睡眠数据（软删除）
        
        Args:
            user_id: 用户ID
            target_date: 目标日期
            
        Returns:
            是否删除成功
        """
        existing = self.find_by_user_and_date(user_id, target_date)
        if existing is None:
            return False
        
        return self.delete_by_id(existing.id)
