#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据模型模块 - 定义睡眠、运动、心率等健康数据的数据结构
"""

from datetime import datetime, date, time
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum


class SleepQuality(Enum):
    """睡眠质量枚举"""
    POOR = "差"
    FAIR = "一般"
    GOOD = "良好"
    EXCELLENT = "优秀"


class ActivityType(Enum):
    """运动类型枚举"""
    WALKING = "步行"
    RUNNING = "跑步"
    CYCLING = "骑行"
    SWIMMING = "游泳"
    GYM = "健身"
    YOGA = "瑜伽"
    OTHER = "其他"


@dataclass
class DataPoint:
    """基础数据点类"""
    date: date
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    source: str = "manual"  # 数据来源: manual, apple_health, google_fit, csv
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "date": self.date.isoformat(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "source": self.source
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DataPoint":
        """从字典创建实例"""
        return cls(
            date=date.fromisoformat(data["date"]),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
            source=data.get("source", "manual")
        )


@dataclass
class SleepData(DataPoint):
    """睡眠数据类"""
    bedtime: Optional[time] = None  # 入睡时间
    wake_time: Optional[time] = None  # 醒来时间
    duration_hours: float = 0.0  # 睡眠时长（小时）
    quality: SleepQuality = SleepQuality.GOOD  # 睡眠质量
    deep_sleep_minutes: Optional[int] = None  # 深度睡眠时长（分钟）
    light_sleep_minutes: Optional[int] = None  # 浅度睡眠时长（分钟）
    rem_sleep_minutes: Optional[int] = None  # REM睡眠时长（分钟）
    awakenings: int = 0  # 夜间醒来次数
    sleep_efficiency: Optional[float] = None  # 睡眠效率（0-100）
    
    def __post_init__(self):
        """初始化后处理 - 计算睡眠时长"""
        if self.bedtime and self.wake_time and self.duration_hours == 0.0:
            # 计算睡眠时长
            bedtime_dt = datetime.combine(self.date, self.bedtime)
            wake_time_dt = datetime.combine(self.date, self.wake_time)
            
            # 如果醒来时间在入睡时间之前，说明跨天
            if wake_time_dt < bedtime_dt:
                wake_time_dt += datetime.timedelta(days=1)
            
            duration = wake_time_dt - bedtime_dt
            self.duration_hours = duration.total_seconds() / 3600
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "bedtime": self.bedtime.strftime("%H:%M") if self.bedtime else None,
            "wake_time": self.wake_time.strftime("%H:%M") if self.wake_time else None,
            "duration_hours": self.duration_hours,
            "quality": self.quality.value,
            "deep_sleep_minutes": self.deep_sleep_minutes,
            "light_sleep_minutes": self.light_sleep_minutes,
            "rem_sleep_minutes": self.rem_sleep_minutes,
            "awakenings": self.awakenings,
            "sleep_efficiency": self.sleep_efficiency
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SleepData":
        """从字典创建实例"""
        base_instance = super().from_dict(data)
        
        bedtime = None
        if data.get("bedtime"):
            bedtime = datetime.strptime(data["bedtime"], "%H:%M").time()
        
        wake_time = None
        if data.get("wake_time"):
            wake_time = datetime.strptime(data["wake_time"], "%H:%M").time()
        
        quality = SleepQuality.GOOD
        if data.get("quality"):
            try:
                quality = SleepQuality(data["quality"])
            except ValueError:
                pass
        
        return cls(
            date=base_instance.date,
            created_at=base_instance.created_at,
            updated_at=base_instance.updated_at,
            source=base_instance.source,
            bedtime=bedtime,
            wake_time=wake_time,
            duration_hours=data.get("duration_hours", 0.0),
            quality=quality,
            deep_sleep_minutes=data.get("deep_sleep_minutes"),
            light_sleep_minutes=data.get("light_sleep_minutes"),
            rem_sleep_minutes=data.get("rem_sleep_minutes"),
            awakenings=data.get("awakenings", 0),
            sleep_efficiency=data.get("sleep_efficiency")
        )
    
    def get_sleep_score(self) -> float:
        """计算睡眠分数（0-100）"""
        score = 0.0
        
        # 睡眠时长评分（7-9小时为最佳）
        if 7 <= self.duration_hours <= 9:
            score += 40
        elif 6 <= self.duration_hours < 7 or 9 < self.duration_hours <= 10:
            score += 30
        elif 5 <= self.duration_hours < 6 or 10 < self.duration_hours <= 11:
            score += 20
        else:
            score += 10
        
        # 睡眠质量评分
        quality_scores = {
            SleepQuality.POOR: 10,
            SleepQuality.FAIR: 20,
            SleepQuality.GOOD: 35,
            SleepQuality.EXCELLENT: 45
        }
        score += quality_scores.get(self.quality, 20)
        
        # 睡眠效率评分（如果有数据）
        if self.sleep_efficiency is not None:
            if self.sleep_efficiency >= 85:
                score += 15
            elif self.sleep_efficiency >= 75:
                score += 10
            elif self.sleep_efficiency >= 65:
                score += 5
        
        return min(score, 100.0)


@dataclass
class ActivityData(DataPoint):
    """运动数据类"""
    activity_type: ActivityType = ActivityType.WALKING
    duration_minutes: int = 0  # 运动时长（分钟）
    calories_burned: int = 0  # 消耗卡路里
    steps: Optional[int] = None  # 步数（针对步行、跑步等）
    distance_km: Optional[float] = None  # 距离（公里）
    average_heart_rate: Optional[int] = None  # 运动期间平均心率
    intensity: str = "moderate"  # 运动强度: low, moderate, high
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "activity_type": self.activity_type.value,
            "duration_minutes": self.duration_minutes,
            "calories_burned": self.calories_burned,
            "steps": self.steps,
            "distance_km": self.distance_km,
            "average_heart_rate": self.average_heart_rate,
            "intensity": self.intensity
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ActivityData":
        """从字典创建实例"""
        base_instance = super().from_dict(data)
        
        activity_type = ActivityType.WALKING
        if data.get("activity_type"):
            try:
                activity_type = ActivityType(data["activity_type"])
            except ValueError:
                pass
        
        return cls(
            date=base_instance.date,
            created_at=base_instance.created_at,
            updated_at=base_instance.updated_at,
            source=base_instance.source,
            activity_type=activity_type,
            duration_minutes=data.get("duration_minutes", 0),
            calories_burned=data.get("calories_burned", 0),
            steps=data.get("steps"),
            distance_km=data.get("distance_km"),
            average_heart_rate=data.get("average_heart_rate"),
            intensity=data.get("intensity", "moderate")
        )
    
    def get_activity_score(self) -> float:
        """计算运动分数（0-100）"""
        score = 0.0
        
        # 运动时长评分（建议每天30分钟以上）
        if self.duration_minutes >= 60:
            score += 40
        elif self.duration_minutes >= 45:
            score += 35
        elif self.duration_minutes >= 30:
            score += 30
        elif self.duration_minutes >= 15:
            score += 20
        elif self.duration_minutes > 0:
            score += 10
        
        # 卡路里消耗评分
        if self.calories_burned >= 500:
            score += 30
        elif self.calories_burned >= 300:
            score += 25
        elif self.calories_burned >= 150:
            score += 20
        elif self.calories_burned >= 50:
            score += 10
        
        # 步数评分（如果有数据）
        if self.steps is not None:
            if self.steps >= 10000:
                score += 30
            elif self.steps >= 7500:
                score += 25
            elif self.steps >= 5000:
                score += 20
            elif self.steps >= 2500:
                score += 10
        
        return min(score, 100.0)


@dataclass
class HeartRateData(DataPoint):
    """心率数据类"""
    resting_heart_rate: int = 70  # 静息心率
    average_heart_rate: Optional[int] = None  # 平均心率
    max_heart_rate: Optional[int] = None  # 最高心率
    min_heart_rate: Optional[int] = None  # 最低心率
    hrv_ms: Optional[float] = None  # 心率变异性（毫秒）
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "resting_heart_rate": self.resting_heart_rate,
            "average_heart_rate": self.average_heart_rate,
            "max_heart_rate": self.max_heart_rate,
            "min_heart_rate": self.min_heart_rate,
            "hrv_ms": self.hrv_ms
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "HeartRateData":
        """从字典创建实例"""
        base_instance = super().from_dict(data)
        
        return cls(
            date=base_instance.date,
            created_at=base_instance.created_at,
            updated_at=base_instance.updated_at,
            source=base_instance.source,
            resting_heart_rate=data.get("resting_heart_rate", 70),
            average_heart_rate=data.get("average_heart_rate"),
            max_heart_rate=data.get("max_heart_rate"),
            min_heart_rate=data.get("min_heart_rate"),
            hrv_ms=data.get("hrv_ms")
        )
    
    def get_heart_rate_score(self) -> float:
        """计算心率健康分数（0-100）"""
        score = 0.0
        
        # 静息心率评分（60-70为最佳）
        if 60 <= self.resting_heart_rate <= 70:
            score += 50
        elif 50 <= self.resting_heart_rate < 60 or 70 < self.resting_heart_rate <= 80:
            score += 40
        elif 45 <= self.resting_heart_rate < 50 or 80 < self.resting_heart_rate <= 90:
            score += 30
        else:
            score += 20
        
        # 心率变异性评分（如果有数据）
        if self.hrv_ms is not None:
            if self.hrv_ms >= 50:
                score += 50
            elif self.hrv_ms >= 40:
                score += 40
            elif self.hrv_ms >= 30:
                score += 30
            elif self.hrv_ms >= 20:
                score += 20
            else:
                score += 10
        
        # 如果没有HRV数据，满分只有50，需要调整
        if self.hrv_ms is None:
            score = score * 2
        
        return min(score, 100.0)


@dataclass
class DailyHealthSummary:
    """每日健康汇总类"""
    date: date
    sleep_data: Optional[SleepData] = None
    activity_data: List[ActivityData] = field(default_factory=list)
    heart_rate_data: Optional[HeartRateData] = None
    
    def get_total_activity_duration(self) -> int:
        """获取总运动时长（分钟）"""
        return sum(activity.duration_minutes for activity in self.activity_data)
    
    def get_total_calories_burned(self) -> int:
        """获取总消耗卡路里"""
        return sum(activity.calories_burned for activity in self.activity_data)
    
    def get_total_steps(self) -> int:
        """获取总步数"""
        return sum(activity.steps or 0 for activity in self.activity_data)
    
    def get_overall_health_score(self) -> float:
        """计算整体健康分数（0-100）"""
        scores = []
        weights = []
        
        # 睡眠分数
        if self.sleep_data:
            scores.append(self.sleep_data.get_sleep_score())
            weights.append(0.35)
        
        # 运动分数
        if self.activity_data:
            total_activity_score = max(
                activity.get_activity_score() for activity in self.activity_data
            ) if self.activity_data else 0.0
            scores.append(total_activity_score)
            weights.append(0.35)
        
        # 心率分数
        if self.heart_rate_data:
            scores.append(self.heart_rate_data.get_heart_rate_score())
            weights.append(0.30)
        
        if not scores:
            return 0.0
        
        # 归一化权重
        total_weight = sum(weights)
        if total_weight == 0:
            return 0.0
        
        normalized_weights = [w / total_weight for w in weights]
        
        # 计算加权平均
        weighted_score = sum(
            score * weight for score, weight in zip(scores, normalized_weights)
        )
        
        return weighted_score
