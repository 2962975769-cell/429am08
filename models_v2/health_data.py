#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
健康数据模型 v2 - 支持多用户数据隔离
"""

from dataclasses import dataclass, field
from datetime import datetime, date, time, timedelta
from typing import Optional, Dict, Any, List
from enum import Enum

from core.base_models import DateBasedEntity
from core.exceptions import DataValidationException, InvalidRangeException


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
    PILATES = "普拉提"
    DANCING = "舞蹈"
    HIKING = "徒步"
    TENNIS = "网球"
    BASKETBALL = "篮球"
    FOOTBALL = "足球"
    OTHER = "其他"


class ActivityIntensity(Enum):
    """运动强度枚举"""
    LOW = "低强度"
    MODERATE = "中等强度"
    HIGH = "高强度"


class SleepStage(Enum):
    """睡眠阶段枚举"""
    AWAKE = "清醒"
    LIGHT = "浅睡"
    DEEP = "深睡"
    REM = "REM"


@dataclass
class SleepDataV2(DateBasedEntity):
    """
    睡眠数据类 v2
    支持多用户数据隔离
    """
    
    # 睡眠时间段
    bedtime: Optional[time] = None  # 入睡时间
    wake_time: Optional[time] = None  # 醒来时间
    duration_minutes: int = 0  # 睡眠时长（分钟）
    
    # 睡眠质量
    quality: SleepQuality = SleepQuality.GOOD
    quality_score: float = 0.0  # 睡眠质量分数（0-100）
    
    # 睡眠阶段
    deep_sleep_minutes: Optional[int] = None  # 深度睡眠时长（分钟）
    light_sleep_minutes: Optional[int] = None  # 浅度睡眠时长（分钟）
    rem_sleep_minutes: Optional[int] = None  # REM睡眠时长（分钟）
    awake_minutes: Optional[int] = None  # 清醒时长（分钟）
    
    # 睡眠中断
    awakenings_count: int = 0  # 夜间醒来次数
    awakenings_duration: Optional[int] = None  # 醒来总时长（分钟）
    
    # 睡眠效率
    sleep_efficiency: Optional[float] = None  # 睡眠效率（0-100）
    time_in_bed_minutes: Optional[int] = None  # 在床上的总时长（分钟）
    
    # 呼吸和心率
    average_respiratory_rate: Optional[float] = None  # 平均呼吸率
    average_heart_rate_during_sleep: Optional[int] = None  # 睡眠期间平均心率
    lowest_heart_rate_during_sleep: Optional[int] = None  # 睡眠期间最低心率
    
    # 睡眠规律
    bedtime_consistency: Optional[float] = None  # 入睡时间一致性（0-100）
    wake_time_consistency: Optional[float] = None  # 醒来时间一致性（0-100）
    
    # 环境因素
    room_temperature: Optional[float] = None  # 卧室温度
    room_humidity: Optional[float] = None  # 卧室湿度
    
    # 备注
    notes: Optional[str] = None
    
    def __post_init__(self):
        """初始化后处理"""
        # 如果有入睡和醒来时间但没有时长，计算时长
        if self.bedtime and self.wake_time and self.duration_minutes == 0:
            self._calculate_duration()
        
        # 如果没有质量分数，根据枚举计算
        if self.quality_score == 0.0:
            self._calculate_quality_score()
    
    def _calculate_duration(self):
        """计算睡眠时长"""
        if not self.bedtime or not self.wake_time:
            return
        
        bedtime_dt = datetime.combine(self.date, self.bedtime)
        wake_time_dt = datetime.combine(self.date, self.wake_time)
        
        # 如果醒来时间在入睡时间之前，说明跨天
        if wake_time_dt < bedtime_dt:
            wake_time_dt += timedelta(days=1)
        
        duration = wake_time_dt - bedtime_dt
        self.duration_minutes = int(duration.total_seconds() / 60)
    
    def _calculate_quality_score(self):
        """根据睡眠质量枚举计算分数"""
        quality_scores = {
            SleepQuality.POOR: 25.0,
            SleepQuality.FAIR: 50.0,
            SleepQuality.GOOD: 75.0,
            SleepQuality.EXCELLENT: 100.0
        }
        self.quality_score = quality_scores.get(self.quality, 50.0)
    
    def validate(self) -> bool:
        """
        验证睡眠数据
        
        Returns:
            数据是否有效
        
        Raises:
            DataValidationException: 当数据无效时
        """
        # 验证睡眠时长
        if self.duration_minutes < 0:
            raise InvalidRangeException(
                field="duration_minutes",
                value=self.duration_minutes,
                min_value=0,
                max_value=1440,
                message="睡眠时长不能为负数"
            )
        
        if self.duration_minutes > 1440:  # 24小时
            raise InvalidRangeException(
                field="duration_minutes",
                value=self.duration_minutes,
                min_value=0,
                max_value=1440,
                message="睡眠时长不能超过24小时"
            )
        
        # 验证睡眠阶段时长
        total_stage_minutes = 0
        if self.deep_sleep_minutes:
            if self.deep_sleep_minutes < 0:
                raise InvalidRangeException(
                    field="deep_sleep_minutes",
                    value=self.deep_sleep_minutes,
                    min_value=0,
                    max_value=self.duration_minutes,
                    message="深度睡眠时长不能为负数"
                )
            total_stage_minutes += self.deep_sleep_minutes
        
        if self.light_sleep_minutes:
            if self.light_sleep_minutes < 0:
                raise InvalidRangeException(
                    field="light_sleep_minutes",
                    value=self.light_sleep_minutes,
                    min_value=0,
                    max_value=self.duration_minutes,
                    message="浅度睡眠时长不能为负数"
                )
            total_stage_minutes += self.light_sleep_minutes
        
        if self.rem_sleep_minutes:
            if self.rem_sleep_minutes < 0:
                raise InvalidRangeException(
                    field="rem_sleep_minutes",
                    value=self.rem_sleep_minutes,
                    min_value=0,
                    max_value=self.duration_minutes,
                    message="REM睡眠时长不能为负数"
                )
            total_stage_minutes += self.rem_sleep_minutes
        
        # 验证睡眠效率
        if self.sleep_efficiency is not None:
            if self.sleep_efficiency < 0 or self.sleep_efficiency > 100:
                raise InvalidRangeException(
                    field="sleep_efficiency",
                    value=self.sleep_efficiency,
                    min_value=0,
                    max_value=100,
                    message="睡眠效率应在0-100之间"
                )
        
        # 验证醒来次数
        if self.awakenings_count < 0:
            raise InvalidRangeException(
                field="awakenings_count",
                value=self.awakenings_count,
                min_value=0,
                max_value=50,
                message="醒来次数不能为负数"
            )
        
        return True
    
    def get_duration_hours(self) -> float:
        """
        获取睡眠时长（小时）
        
        Returns:
            睡眠时长（小时）
        """
        return self.duration_minutes / 60.0
    
    def get_sleep_score(self) -> float:
        """
        计算综合睡眠分数（0-100）
        
        Returns:
            睡眠分数
        """
        score = 0.0
        
        # 睡眠时长评分（7-9小时为最佳）
        duration_hours = self.get_duration_hours()
        if 7 <= duration_hours <= 9:
            score += 40
        elif 6 <= duration_hours < 7 or 9 < duration_hours <= 10:
            score += 30
        elif 5 <= duration_hours < 6 or 10 < duration_hours <= 11:
            score += 20
        else:
            score += 10
        
        # 睡眠质量评分
        score += self.quality_score * 0.3
        
        # 睡眠效率评分
        if self.sleep_efficiency is not None:
            if self.sleep_efficiency >= 85:
                score += 15
            elif self.sleep_efficiency >= 75:
                score += 10
            elif self.sleep_efficiency >= 65:
                score += 5
        
        # 睡眠中断评分
        if self.awakenings_count == 0:
            score += 15
        elif self.awakenings_count <= 1:
            score += 10
        elif self.awakenings_count <= 2:
            score += 5
        
        return min(score, 100.0)
    
    def get_sleep_stage_percentages(self) -> Dict[str, float]:
        """
        获取各睡眠阶段的百分比
        
        Returns:
            各阶段百分比的字典
        """
        if self.duration_minutes == 0:
            return {}
        
        percentages = {}
        
        if self.deep_sleep_minutes:
            percentages["deep"] = (self.deep_sleep_minutes / self.duration_minutes) * 100
        
        if self.light_sleep_minutes:
            percentages["light"] = (self.light_sleep_minutes / self.duration_minutes) * 100
        
        if self.rem_sleep_minutes:
            percentages["rem"] = (self.rem_sleep_minutes / self.duration_minutes) * 100
        
        if self.awake_minutes:
            percentages["awake"] = (self.awake_minutes / self.duration_minutes) * 100
        
        return percentages
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "bedtime": self.bedtime.strftime("%H:%M") if self.bedtime else None,
            "wake_time": self.wake_time.strftime("%H:%M") if self.wake_time else None,
            "duration_minutes": self.duration_minutes,
            "duration_hours": self.get_duration_hours(),
            "quality": self.quality.value,
            "quality_score": self.quality_score,
            "deep_sleep_minutes": self.deep_sleep_minutes,
            "light_sleep_minutes": self.light_sleep_minutes,
            "rem_sleep_minutes": self.rem_sleep_minutes,
            "awake_minutes": self.awake_minutes,
            "awakenings_count": self.awakenings_count,
            "awakenings_duration": self.awakenings_duration,
            "sleep_efficiency": self.sleep_efficiency,
            "time_in_bed_minutes": self.time_in_bed_minutes,
            "average_respiratory_rate": self.average_respiratory_rate,
            "average_heart_rate_during_sleep": self.average_heart_rate_during_sleep,
            "lowest_heart_rate_during_sleep": self.lowest_heart_rate_during_sleep,
            "bedtime_consistency": self.bedtime_consistency,
            "wake_time_consistency": self.wake_time_consistency,
            "room_temperature": self.room_temperature,
            "room_humidity": self.room_humidity,
            "notes": self.notes,
            "sleep_score": self.get_sleep_score(),
            "sleep_stage_percentages": self.get_sleep_stage_percentages()
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SleepDataV2':
        """从字典创建睡眠数据"""
        base = super().from_dict(data)
        
        bedtime = None
        if data.get('bedtime'):
            bedtime = datetime.strptime(data['bedtime'], "%H:%M").time()
        
        wake_time = None
        if data.get('wake_time'):
            wake_time = datetime.strptime(data['wake_time'], "%H:%M").time()
        
        quality = SleepQuality.GOOD
        if data.get('quality'):
            try:
                quality = SleepQuality(data['quality'])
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
            user_id=base.user_id,
            date=base.date,
            source=base.source,
            bedtime=bedtime,
            wake_time=wake_time,
            duration_minutes=data.get('duration_minutes', 0),
            quality=quality,
            quality_score=data.get('quality_score', 0.0),
            deep_sleep_minutes=data.get('deep_sleep_minutes'),
            light_sleep_minutes=data.get('light_sleep_minutes'),
            rem_sleep_minutes=data.get('rem_sleep_minutes'),
            awake_minutes=data.get('awake_minutes'),
            awakenings_count=data.get('awakenings_count', 0),
            awakenings_duration=data.get('awakenings_duration'),
            sleep_efficiency=data.get('sleep_efficiency'),
            time_in_bed_minutes=data.get('time_in_bed_minutes'),
            average_respiratory_rate=data.get('average_respiratory_rate'),
            average_heart_rate_during_sleep=data.get('average_heart_rate_during_sleep'),
            lowest_heart_rate_during_sleep=data.get('lowest_heart_rate_during_sleep'),
            bedtime_consistency=data.get('bedtime_consistency'),
            wake_time_consistency=data.get('wake_time_consistency'),
            room_temperature=data.get('room_temperature'),
            room_humidity=data.get('room_humidity'),
            notes=data.get('notes')
        )


@dataclass
class ActivityDataV2(DateBasedEntity):
    """
    运动数据类 v2
    支持多用户数据隔离
    """
    
    # 基本信息
    activity_type: ActivityType = ActivityType.WALKING
    activity_name: str = ""  # 自定义活动名称
    
    # 时间信息
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    duration_minutes: int = 0
    
    # 能量消耗
    calories_burned: int = 0
    active_calories: Optional[int] = None  # 主动消耗卡路里
    basal_calories: Optional[int] = None  # 基础代谢卡路里
    
    # 距离和步数
    steps: Optional[int] = None
    distance_km: Optional[float] = None
    distance_miles: Optional[float] = None
    
    # 强度信息
    intensity: ActivityIntensity = ActivityIntensity.MODERATE
    average_heart_rate: Optional[int] = None
    max_heart_rate: Optional[int] = None
    min_heart_rate: Optional[int] = None
    heart_rate_zone: Optional[str] = None  # fat_burn, cardio, peak
    
    # 海拔信息
    elevation_gain_meters: Optional[float] = None
    elevation_loss_meters: Optional[float] = None
    
    # 速度和节奏
    avg_speed_kmh: Optional[float] = None
    max_speed_kmh: Optional[float] = None
    avg_pace_min_km: Optional[float] = None  # 平均配速（分钟/公里）
    cadence: Optional[int] = None  # 步频（步/分钟）
    
    # 训练效果
    training_load: Optional[float] = None
    vo2max_estimate: Optional[float] = None
    recovery_time_hours: Optional[int] = None
    
    # 位置信息
    start_location_lat: Optional[float] = None
    start_location_lng: Optional[float] = None
    end_location_lat: Optional[float] = None
    end_location_lng: Optional[float] = None
    
    # 设备信息
    device_name: Optional[str] = None
    device_model: Optional[str] = None
    
    # 备注
    notes: Optional[str] = None
    
    def validate(self) -> bool:
        """
        验证运动数据
        
        Returns:
            数据是否有效
        """
        # 验证运动时长
        if self.duration_minutes < 0:
            raise InvalidRangeException(
                field="duration_minutes",
                value=self.duration_minutes,
                min_value=0,
                max_value=1440,
                message="运动时长不能为负数"
            )
        
        # 验证卡路里
        if self.calories_burned < 0:
            raise InvalidRangeException(
                field="calories_burned",
                value=self.calories_burned,
                min_value=0,
                max_value=10000,
                message="消耗卡路里不能为负数"
            )
        
        # 验证步数
        if self.steps is not None and self.steps < 0:
            raise InvalidRangeException(
                field="steps",
                value=self.steps,
                min_value=0,
                max_value=100000,
                message="步数不能为负数"
            )
        
        # 验证距离
        if self.distance_km is not None and self.distance_km < 0:
            raise InvalidRangeException(
                field="distance_km",
                value=self.distance_km,
                min_value=0,
                max_value=1000,
                message="距离不能为负数"
            )
        
        # 验证心率
        if self.average_heart_rate is not None:
            if self.average_heart_rate < 30 or self.average_heart_rate > 220:
                raise InvalidRangeException(
                    field="average_heart_rate",
                    value=self.average_heart_rate,
                    min_value=30,
                    max_value=220,
                    message="平均心率超出有效范围"
                )
        
        return True
    
    def get_activity_score(self) -> float:
        """
        计算运动分数（0-100）
        
        Returns:
            运动分数
        """
        score = 0.0
        
        # 运动时长评分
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
        
        # 步数评分
        if self.steps is not None:
            if self.steps >= 10000:
                score += 30
            elif self.steps >= 7500:
                score += 25
            elif self.steps >= 5000:
                score += 20
            elif self.steps >= 2500:
                score += 10
        
        # 强度加分
        if self.intensity == ActivityIntensity.HIGH:
            score += 10
        elif self.intensity == ActivityIntensity.MODERATE:
            score += 5
        
        return min(score, 100.0)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "activity_type": self.activity_type.value,
            "activity_name": self.activity_name,
            "start_time": self.start_time.strftime("%H:%M") if self.start_time else None,
            "end_time": self.end_time.strftime("%H:%M") if self.end_time else None,
            "duration_minutes": self.duration_minutes,
            "calories_burned": self.calories_burned,
            "active_calories": self.active_calories,
            "basal_calories": self.basal_calories,
            "steps": self.steps,
            "distance_km": self.distance_km,
            "distance_miles": self.distance_miles,
            "intensity": self.intensity.value,
            "average_heart_rate": self.average_heart_rate,
            "max_heart_rate": self.max_heart_rate,
            "min_heart_rate": self.min_heart_rate,
            "heart_rate_zone": self.heart_rate_zone,
            "elevation_gain_meters": self.elevation_gain_meters,
            "elevation_loss_meters": self.elevation_loss_meters,
            "avg_speed_kmh": self.avg_speed_kmh,
            "max_speed_kmh": self.max_speed_kmh,
            "avg_pace_min_km": self.avg_pace_min_km,
            "cadence": self.cadence,
            "training_load": self.training_load,
            "vo2max_estimate": self.vo2max_estimate,
            "recovery_time_hours": self.recovery_time_hours,
            "device_name": self.device_name,
            "device_model": self.device_model,
            "notes": self.notes,
            "activity_score": self.get_activity_score()
        })
        return data


@dataclass
class HeartRateDataV2(DateBasedEntity):
    """
    心率数据类 v2
    支持多用户数据隔离
    """
    
    # 基础心率
    resting_heart_rate: int = 70
    average_heart_rate: Optional[int] = None
    max_heart_rate: Optional[int] = None
    min_heart_rate: Optional[int] = None
    
    # 心率变异性
    hrv_rmssd_ms: Optional[float] = None  # RMSSD (ms)
    hrv_sdnn_ms: Optional[float] = None  # SDNN (ms)
    hrv_lf: Optional[float] = None  # 低频功率
    hrv_hf: Optional[float] = None  # 高频功率
    hrv_lf_hf_ratio: Optional[float] = None  # LF/HF比值
    
    # 心率区间
    zone1_minutes: Optional[int] = None  # 极轻强度
    zone2_minutes: Optional[int] = None  # 轻强度
    zone3_minutes: Optional[int] = None  # 中等强度
    zone4_minutes: Optional[int] = None  # 高强度
    zone5_minutes: Optional[int] = None  # 极限强度
    
    # 恢复指标
    resting_heart_rate_trend: Optional[str] = None  # improving, stable, declining
    hrv_trend: Optional[str] = None  # improving, stable, declining
    recovery_score: Optional[float] = None  # 恢复分数（0-100）
    
    # 设备信息
    device_name: Optional[str] = None
    measurement_method: Optional[str] = None  # wrist_hrm, chest_strap, manual
    
    # 备注
    notes: Optional[str] = None
    
    def validate(self) -> bool:
        """
        验证心率数据
        
        Returns:
            数据是否有效
        """
        # 验证静息心率
        if self.resting_heart_rate < 30 or self.resting_heart_rate > 200:
            raise InvalidRangeException(
                field="resting_heart_rate",
                value=self.resting_heart_rate,
                min_value=30,
                max_value=200,
                message="静息心率超出有效范围"
            )
        
        # 验证平均心率
        if self.average_heart_rate is not None:
            if self.average_heart_rate < 30 or self.average_heart_rate > 220:
                raise InvalidRangeException(
                    field="average_heart_rate",
                    value=self.average_heart_rate,
                    min_value=30,
                    max_value=220,
                    message="平均心率超出有效范围"
                )
        
        # 验证最高心率
        if self.max_heart_rate is not None:
            if self.max_heart_rate < 30 or self.max_heart_rate > 220:
                raise InvalidRangeException(
                    field="max_heart_rate",
                    value=self.max_heart_rate,
                    min_value=30,
                    max_value=220,
                    message="最高心率超出有效范围"
                )
        
        # 验证最低心率
        if self.min_heart_rate is not None:
            if self.min_heart_rate < 20 or self.min_heart_rate > 200:
                raise InvalidRangeException(
                    field="min_heart_rate",
                    value=self.min_heart_rate,
                    min_value=20,
                    max_value=200,
                    message="最低心率超出有效范围"
                )
        
        # 验证HRV
        if self.hrv_rmssd_ms is not None and self.hrv_rmssd_ms < 0:
            raise InvalidRangeException(
                field="hrv_rmssd_ms",
                value=self.hrv_rmssd_ms,
                min_value=0,
                max_value=500,
                message="HRV不能为负数"
            )
        
        # 验证恢复分数
        if self.recovery_score is not None:
            if self.recovery_score < 0 or self.recovery_score > 100:
                raise InvalidRangeException(
                    field="recovery_score",
                    value=self.recovery_score,
                    min_value=0,
                    max_value=100,
                    message="恢复分数应在0-100之间"
                )
        
        return True
    
    def get_heart_rate_score(self) -> float:
        """
        计算心率健康分数（0-100）
        
        Returns:
            心率分数
        """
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
        
        # HRV评分
        if self.hrv_rmssd_ms is not None:
            if self.hrv_rmssd_ms >= 50:
                score += 50
            elif self.hrv_rmssd_ms >= 40:
                score += 40
            elif self.hrv_rmssd_ms >= 30:
                score += 30
            elif self.hrv_rmssd_ms >= 20:
                score += 20
            else:
                score += 10
        else:
            # 如果没有HRV数据，调整分数
            score = score * 2
        
        # 恢复分数加分
        if self.recovery_score is not None:
            if self.recovery_score >= 80:
                score += 10
            elif self.recovery_score >= 60:
                score += 5
        
        return min(score, 100.0)
    
    def get_heart_rate_zone_summary(self) -> Dict[str, Any]:
        """
        获取心率区间汇总
        
        Returns:
            心率区间汇总
        """
        total_minutes = 0
        zones = {}
        
        zone_names = {
            "zone1": "极轻强度",
            "zone2": "轻强度",
            "zone3": "中等强度",
            "zone4": "高强度",
            "zone5": "极限强度"
        }
        
        for zone_key, zone_name in zone_names.items():
            minutes = getattr(self, f"{zone_key}_minutes", None)
            if minutes is not None and minutes > 0:
                zones[zone_name] = minutes
                total_minutes += minutes
        
        return {
            "total_minutes": total_minutes,
            "zones": zones,
            "zone_percentages": {
                name: (minutes / total_minutes * 100) if total_minutes > 0 else 0
                for name, minutes in zones.items()
            }
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data.update({
            "resting_heart_rate": self.resting_heart_rate,
            "average_heart_rate": self.average_heart_rate,
            "max_heart_rate": self.max_heart_rate,
            "min_heart_rate": self.min_heart_rate,
            "hrv_rmssd_ms": self.hrv_rmssd_ms,
            "hrv_sdnn_ms": self.hrv_sdnn_ms,
            "hrv_lf": self.hrv_lf,
            "hrv_hf": self.hrv_hf,
            "hrv_lf_hf_ratio": self.hrv_lf_hf_ratio,
            "zone1_minutes": self.zone1_minutes,
            "zone2_minutes": self.zone2_minutes,
            "zone3_minutes": self.zone3_minutes,
            "zone4_minutes": self.zone4_minutes,
            "zone5_minutes": self.zone5_minutes,
            "resting_heart_rate_trend": self.resting_heart_rate_trend,
            "hrv_trend": self.hrv_trend,
            "recovery_score": self.recovery_score,
            "device_name": self.device_name,
            "measurement_method": self.measurement_method,
            "notes": self.notes,
            "heart_rate_score": self.get_heart_rate_score(),
            "heart_rate_zone_summary": self.get_heart_rate_zone_summary()
        })
        return data
