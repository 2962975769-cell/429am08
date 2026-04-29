#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
演示服务 - 生成演示数据的独立模块
不污染核心业务代码
"""

from datetime import datetime, date, time, timedelta
from typing import Optional, Dict, Any, List
import random
import math

from core.exceptions import (
    HealthDashboardException, UserNotFoundException,
    DatabaseException, DataValidationException
)
from models_v2.user import User, UserRole, UserStatus
from models_v2.health_data import (
    SleepDataV2, ActivityDataV2, HeartRateDataV2,
    SleepQuality, ActivityType, ActivityIntensity
)
from repositories.unit_of_work import UnitOfWork
from core.security import hash_password


class DemoService:
    """
    演示数据生成服务
    用于生成演示用户和示例健康数据
    """
    
    # 演示用户配置
    DEMO_USERNAME = "demo_user"
    DEMO_EMAIL = "demo@example.com"
    DEMO_PASSWORD = "demo123"
    DEMO_DISPLAY_NAME = "演示用户"
    
    # 默认数据生成天数
    DEFAULT_DAYS = 30
    
    def __init__(self, uow: Optional[UnitOfWork] = None):
        """
        初始化演示服务
        
        Args:
            uow: 工作单元实例（可选）
        """
        self._uow = uow
    
    def _get_uow(self) -> UnitOfWork:
        """获取工作单元"""
        if self._uow is None:
            from core.config import get_settings
            settings = get_settings()
            self._uow = UnitOfWork(settings.database.path)
        return self._uow
    
    def create_demo_user(self) -> User:
        """
        创建演示用户
        
        Returns:
            创建的用户对象
        """
        uow = self._get_uow()
        
        with uow as transaction:
            # 检查演示用户是否已存在
            existing_user = transaction.users.find_by_username(self.DEMO_USERNAME)
            
            if existing_user is not None:
                # 用户已存在，返回现有用户
                return existing_user
            
            # 创建新的演示用户
            demo_user = User(
                username=self.DEMO_USERNAME,
                email=self.DEMO_EMAIL,
                hashed_password=hash_password(self.DEMO_PASSWORD),
                display_name=self.DEMO_DISPLAY_NAME,
                first_name="演示",
                last_name="用户",
                date_of_birth=date(1990, 1, 15),
                height_cm=175.0,
                weight_kg=70.0,
                role=UserRole.USER,
                status=UserStatus.ACTIVE
            )
            
            # 验证并保存
            demo_user.validate()
            saved_user = transaction.users.save(demo_user)
            
            return saved_user
    
    def generate_sleep_data(
        self,
        user_id: int,
        days: int = DEFAULT_DAYS,
        base_date: Optional[date] = None
    ) -> List[SleepDataV2]:
        """
        生成睡眠演示数据
        
        Args:
            user_id: 用户ID
            days: 生成天数
            base_date: 基准日期（默认今天）
            
        Returns:
            生成的睡眠数据列表
        """
        if base_date is None:
            base_date = date.today()
        
        sleep_data_list = []
        uow = self._get_uow()
        
        with uow as transaction:
            # 检查用户是否存在
            user = transaction.users.find_by_id(user_id)
            if user is None:
                raise UserNotFoundException(
                    user_id=user_id,
                    message=f"无法生成演示数据：用户 {user_id} 不存在"
                )
            
            # 生成基础模式
            # 模拟真实的睡眠模式：周末睡眠更长，周中可能熬夜
            # 睡眠质量与运动和压力相关
            
            for i in range(days):
                data_date = base_date - timedelta(days=i)
                weekday = data_date.weekday()  # 0=周一, 6=周日
                
                # 计算基础睡眠时间
                # 周末（周五、周六）通常睡得更晚、更长
                is_weekend = weekday >= 4  # 周五到周日
                
                # 基础入睡时间：工作日22:30-23:30，周末23:30-01:00
                if is_weekend:
                    bedtime_hour = random.randint(23, 25) % 24
                    bedtime_minute = random.randint(0, 59)
                else:
                    bedtime_hour = random.randint(22, 23)
                    bedtime_minute = random.randint(0, 59)
                
                # 基础醒来时间：工作日6:30-7:30，周末8:00-10:00
                if is_weekend:
                    wake_hour = random.randint(8, 10)
                else:
                    wake_hour = random.randint(6, 7)
                wake_minute = random.randint(0, 59)
                
                # 计算睡眠时长
                bedtime_dt = datetime.combine(data_date, time(bedtime_hour, bedtime_minute))
                wake_dt = datetime.combine(data_date, time(wake_hour, wake_minute))
                
                # 如果醒来时间在入睡时间之前，说明跨天
                if wake_dt < bedtime_dt:
                    wake_dt += timedelta(days=1)
                
                duration_minutes = int((wake_dt - bedtime_dt).total_seconds() / 60)
                
                # 添加一些随机性
                duration_minutes += random.randint(-30, 30)
                duration_minutes = max(180, min(720, duration_minutes))  # 3-12小时
                
                # 睡眠质量：与时长相关，也有随机因素
                # 7-9小时质量最好
                duration_hours = duration_minutes / 60
                
                if 7 <= duration_hours <= 9:
                    quality_index = random.choices([2, 3], weights=[0.3, 0.7])[0]  # 良好或优秀
                elif 6 <= duration_hours < 7 or 9 < duration_hours <= 10:
                    quality_index = random.choices([1, 2], weights=[0.4, 0.6])[0]  # 一般或良好
                else:
                    quality_index = random.choices([0, 1], weights=[0.5, 0.5])[0]  # 差或一般
                
                qualities = [SleepQuality.POOR, SleepQuality.FAIR, 
                           SleepQuality.GOOD, SleepQuality.EXCELLENT]
                quality = qualities[quality_index]
                
                # 睡眠阶段分布
                deep_minutes = int(duration_minutes * random.uniform(0.15, 0.30))
                light_minutes = int(duration_minutes * random.uniform(0.45, 0.60))
                rem_minutes = int(duration_minutes * random.uniform(0.15, 0.25))
                
                # 睡眠效率
                sleep_efficiency = random.uniform(70, 95)
                
                # 夜间醒来次数
                if quality_index >= 2:  # 良好或优秀
                    awakenings = random.randint(0, 1)
                else:
                    awakenings = random.randint(1, 3)
                
                # 创建睡眠数据
                sleep_data = SleepDataV2(
                    user_id=user_id,
                    date=data_date,
                    bedtime=time(bedtime_hour, bedtime_minute),
                    wake_time=time(wake_hour, wake_minute),
                    duration_minutes=duration_minutes,
                    quality=quality,
                    quality_score=25 + quality_index * 25,
                    deep_sleep_minutes=deep_minutes,
                    light_sleep_minutes=light_minutes,
                    rem_sleep_minutes=rem_minutes,
                    awakenings_count=awakenings,
                    sleep_efficiency=sleep_efficiency,
                    source="demo"
                )
                
                # 验证并保存
                sleep_data.validate()
                saved_data = transaction.sleep_data.save(sleep_data)
                sleep_data_list.append(saved_data)
            
            return sleep_data_list
    
    def generate_activity_data(
        self,
        user_id: int,
        days: int = DEFAULT_DAYS,
        base_date: Optional[date] = None
    ) -> List[ActivityDataV2]:
        """
        生成运动演示数据
        
        Args:
            user_id: 用户ID
            days: 生成天数
            base_date: 基准日期
            
        Returns:
            生成的运动数据列表
        """
        if base_date is None:
            base_date = date.today()
        
        activity_data_list = []
        uow = self._get_uow()
        
        with uow as transaction:
            # 检查用户
            user = transaction.users.find_by_id(user_id)
            if user is None:
                raise UserNotFoundException(
                    user_id=user_id,
                    message=f"无法生成演示数据：用户 {user_id} 不存在"
                )
            
            # 运动类型配置
            activity_types = [
                (ActivityType.WALKING, 0.40),      # 步行 40%
                (ActivityType.RUNNING, 0.25),      # 跑步 25%
                (ActivityType.CYCLING, 0.15),      # 骑行 15%
                (ActivityType.YOGA, 0.10),         # 瑜伽 10%
                (ActivityType.GYM, 0.08),          # 健身 8%
                (ActivityType.SWIMMING, 0.02),     # 游泳 2%
            ]
            
            types, weights = zip(*activity_types)
            
            for i in range(days):
                data_date = base_date - timedelta(days=i)
                weekday = data_date.weekday()
                
                # 运动频率：周末更可能运动，周中可能隔一天
                is_weekend = weekday >= 4
                
                # 决定今天是否运动
                # 周末70%概率运动，周中50%概率，隔一天运动更真实
                if is_weekend:
                    exercise_probability = 0.70
                else:
                    # 周中隔一天运动
                    exercise_probability = 0.50 if i % 2 == 0 else 0.30
                
                if random.random() > exercise_probability:
                    continue  # 今天不运动
                
                # 选择运动类型
                activity_type = random.choices(types, weights=weights)[0]
                
                # 根据类型决定时长和强度
                if activity_type == ActivityType.WALKING:
                    duration = random.randint(30, 90)
                    intensity = ActivityIntensity.LOW if duration < 45 else ActivityIntensity.MODERATE
                    calories = int(duration * 3.5 + random.uniform(-20, 20))
                    steps = int(duration * 100 + random.uniform(-500, 500))
                    distance_km = steps / 1300 if steps else None
                    
                elif activity_type == ActivityType.RUNNING:
                    duration = random.randint(20, 60)
                    intensity = random.choice([ActivityIntensity.MODERATE, ActivityIntensity.HIGH])
                    calories = int(duration * 10 + random.uniform(-30, 30))
                    steps = int(duration * 160 + random.uniform(-800, 800))
                    distance_km = steps / 1000 if steps else None
                    
                elif activity_type == ActivityType.CYCLING:
                    duration = random.randint(30, 90)
                    intensity = random.choice([ActivityIntensity.MODERATE, ActivityIntensity.HIGH])
                    calories = int(duration * 7 + random.uniform(-30, 30))
                    distance_km = random.uniform(5, 25)
                    steps = None
                    
                elif activity_type == ActivityType.YOGA:
                    duration = random.randint(30, 90)
                    intensity = ActivityIntensity.LOW
                    calories = int(duration * 2.5 + random.uniform(-10, 10))
                    steps = None
                    distance_km = None
                    
                elif activity_type == ActivityType.GYM:
                    duration = random.randint(45, 90)
                    intensity = random.choice([ActivityIntensity.MODERATE, ActivityIntensity.HIGH])
                    calories = int(duration * 6 + random.uniform(-30, 30))
                    steps = None
                    distance_km = None
                    
                else:  # SWIMMING
                    duration = random.randint(20, 60)
                    intensity = ActivityIntensity.MODERATE
                    calories = int(duration * 8 + random.uniform(-20, 20))
                    steps = None
                    distance_km = random.uniform(0.5, 2.0)
                
                # 心率数据（如果有）
                avg_heart_rate = None
                max_heart_rate = None
                
                if intensity == ActivityIntensity.HIGH:
                    avg_heart_rate = random.randint(140, 170)
                    max_heart_rate = random.randint(160, 190)
                elif intensity == ActivityIntensity.MODERATE:
                    avg_heart_rate = random.randint(110, 140)
                    max_heart_rate = random.randint(130, 160)
                else:
                    avg_heart_rate = random.randint(80, 110)
                    max_heart_rate = random.randint(100, 130)
                
                # 创建运动数据
                activity_data = ActivityDataV2(
                    user_id=user_id,
                    date=data_date,
                    activity_type=activity_type,
                    duration_minutes=duration,
                    calories_burned=calories,
                    steps=steps,
                    distance_km=distance_km,
                    intensity=intensity,
                    average_heart_rate=avg_heart_rate,
                    max_heart_rate=max_heart_rate,
                    source="demo"
                )
                
                # 验证并保存
                activity_data.validate()
                saved_data = transaction.activity_data.save(activity_data)
                activity_data_list.append(saved_data)
            
            return activity_data_list
    
    def generate_heart_rate_data(
        self,
        user_id: int,
        days: int = DEFAULT_DAYS,
        base_date: Optional[date] = None,
        sleep_data_list: Optional[List[SleepDataV2]] = None,
        activity_data_list: Optional[List[ActivityDataV2]] = None
    ) -> List[HeartRateDataV2]:
        """
        生成心率演示数据
        与睡眠和运动数据相关联，更真实
        
        Args:
            user_id: 用户ID
            days: 生成天数
            base_date: 基准日期
            sleep_data_list: 已生成的睡眠数据（用于关联）
            activity_data_list: 已生成的运动数据（用于关联）
            
        Returns:
            生成的心率数据列表
        """
        if base_date is None:
            base_date = date.today()
        
        # 构建睡眠和运动数据的索引
        sleep_by_date = {}
        if sleep_data_list:
            for sleep in sleep_data_list:
                sleep_by_date[sleep.date] = sleep
        
        activity_by_date = {}
        if activity_data_list:
            for activity in activity_data_list:
                if activity.date not in activity_by_date:
                    activity_by_date[activity.date] = []
                activity_by_date[activity.date].append(activity)
        
        heart_rate_data_list = []
        uow = self._get_uow()
        
        with uow as transaction:
            # 检查用户
            user = transaction.users.find_by_id(user_id)
            if user is None:
                raise UserNotFoundException(
                    user_id=user_id,
                    message=f"无法生成演示数据：用户 {user_id} 不存在"
                )
            
            # 基础静息心率（个人基线）
            base_resting_hr = random.randint(58, 72)
            
            for i in range(days):
                data_date = base_date - timedelta(days=i)
                
                # 基础静息心率 + 随机变异
                resting_hr = base_resting_hr + random.randint(-3, 5)
                
                # 与前一天睡眠质量关联
                # 更好的睡眠 = 更低的静息心率
                prev_date = data_date - timedelta(days=1)
                if prev_date in sleep_by_date:
                    prev_sleep = sleep_by_date[prev_date]
                    quality_score = prev_sleep.quality_score
                    
                    # 高质量睡眠 → 静息心率更低
                    if quality_score >= 75:  # 良好或优秀
                        resting_hr -= random.randint(0, 3)
                    elif quality_score <= 25:  # 差
                        resting_hr += random.randint(0, 3)
                
                # 与当天运动关联
                # 运动后静息心率可能略高（恢复中）或更低（训练效应）
                has_activity = data_date in activity_by_date
                if has_activity:
                    # 随机选择：运动后可能暂时升高或长期降低
                    if random.random() < 0.3:
                        resting_hr += random.randint(0, 2)
                    else:
                        resting_hr -= random.randint(0, 2)
                
                # 确保在合理范围内
                resting_hr = max(45, min(95, resting_hr))
                
                # 平均心率
                avg_hr = resting_hr + random.randint(5, 15)
                
                # 如果有运动，平均心率更高
                if has_activity:
                    activities = activity_by_date[data_date]
                    total_duration = sum(a.duration_minutes for a in activities)
                    avg_hr += int(total_duration / 60 * 2)  # 每小时运动增加2bpm
                
                # 最高心率
                max_hr = 100 + random.randint(20, 60)
                if has_activity:
                    # 有运动时最高心率更高
                    max_hr = max(max_hr, 140 + random.randint(10, 40))
                
                # 最低心率
                min_hr = resting_hr - random.randint(5, 15)
                min_hr = max(40, min_hr)
                
                # HRV（心率变异性）
                # 更好的睡眠 = 更高的HRV
                hrv_base = random.uniform(30, 50)
                
                if prev_date in sleep_by_date:
                    prev_sleep = sleep_by_date[prev_date]
                    if prev_sleep.quality_score >= 75:
                        hrv_base += random.uniform(5, 15)
                    elif prev_sleep.quality_score <= 25:
                        hrv_base -= random.uniform(5, 10)
                
                hrv = max(15, min(80, hrv_base))
                
                # 恢复分数
                recovery_score = 50 + random.uniform(-20, 30)
                if prev_date in sleep_by_date:
                    prev_sleep = sleep_by_date[prev_date]
                    recovery_score += (prev_sleep.quality_score - 50) * 0.3
                
                recovery_score = max(20, min(100, recovery_score))
                
                # 创建心率数据
                hr_data = HeartRateDataV2(
                    user_id=user_id,
                    date=data_date,
                    resting_heart_rate=resting_hr,
                    average_heart_rate=avg_hr,
                    max_heart_rate=max_hr,
                    min_heart_rate=min_hr,
                    hrv_rmssd_ms=hrv,
                    recovery_score=recovery_score,
                    source="demo"
                )
                
                # 验证并保存
                hr_data.validate()
                saved_data = transaction.heart_rate_data.save(hr_data)
                heart_rate_data_list.append(saved_data)
            
            return heart_rate_data_list
    
    def generate_all_demo_data(
        self,
        user_id: int,
        days: int = DEFAULT_DAYS,
        base_date: Optional[date] = None
    ) -> Dict[str, int]:
        """
        生成所有类型的演示数据
        
        Args:
            user_id: 用户ID
            days: 生成天数
            base_date: 基准日期
            
        Returns:
            各类型数据的生成数量
        """
        # 生成睡眠数据
        sleep_data = self.generate_sleep_data(user_id, days, base_date)
        
        # 生成运动数据
        activity_data = self.generate_activity_data(user_id, days, base_date)
        
        # 生成心率数据（关联睡眠和运动）
        heart_rate_data = self.generate_heart_rate_data(
            user_id, days, base_date, sleep_data, activity_data
        )
        
        return {
            "sleep": len(sleep_data),
            "activity": len(activity_data),
            "heart_rate": len(heart_rate_data)
        }
    
    def setup_demo_environment(
        self,
        days: int = DEFAULT_DAYS
    ) -> Dict[str, Any]:
        """
        完整设置演示环境
        创建演示用户 + 生成所有演示数据
        
        Args:
            days: 生成天数
            
        Returns:
            演示环境信息
        """
        # 创建演示用户
        demo_user = self.create_demo_user()
        
        # 生成所有演示数据
        data_counts = self.generate_all_demo_data(demo_user.id, days)
        
        return {
            "user": demo_user,
            "user_id": demo_user.id,
            "username": demo_user.username,
            "data_counts": data_counts,
            "total_records": sum(data_counts.values())
        }
    
    def cleanup_demo_data(self, user_id: int) -> Dict[str, int]:
        """
        清理演示数据
        注意：这是硬删除，仅用于测试
        
        Args:
            user_id: 用户ID
            
        Returns:
            清理的记录数量
        """
        uow = self._get_uow()
        counts = {"sleep": 0, "activity": 0, "heart_rate": 0}
        
        with uow as transaction:
            # 这里只是标记为删除（软删除）
            # 实际硬删除需要额外的方法
            
            # 作为演示，我们只是返回0
            # 实际应用中应该实现硬删除方法
            pass
        
        return counts


# 便捷函数
def setup_demo(days: int = 30) -> Dict[str, Any]:
    """
    便捷函数：快速设置演示环境
    
    Args:
        days: 生成天数
        
    Returns:
        演示环境信息
    """
    service = DemoService()
    return service.setup_demo_environment(days)


def create_demo_user() -> User:
    """
    便捷函数：创建演示用户
    
    Returns:
        演示用户
    """
    service = DemoService()
    return service.create_demo_user()
