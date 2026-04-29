#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据输入模块 - 实现API导入和手动输入功能
"""

import csv
import os
from datetime import datetime, date, time, timedelta
from typing import List, Optional, Dict, Any

from models import (
    SleepData, ActivityData, HeartRateData, 
    SleepQuality, ActivityType
)
from storage import DataStorage


class ManualInput:
    """手动输入数据类"""
    
    def __init__(self, storage: DataStorage):
        """
        初始化手动输入类
        
        Args:
            storage: 数据存储管理器
        """
        self.storage = storage
    
    def input_sleep_data(self):
        """手动输入睡眠数据"""
        print("\n" + "=" * 60)
        print("输入睡眠数据")
        print("=" * 60)
        
        # 获取日期
        date_input = input("请输入日期 (YYYY-MM-DD，默认今天): ").strip()
        if not date_input:
            target_date = date.today()
        else:
            try:
                target_date = datetime.strptime(date_input, "%Y-%m-%d").date()
            except ValueError:
                print("错误: 无效的日期格式。")
                return
        
        # 获取入睡时间
        bedtime_input = input("请输入入睡时间 (HH:MM): ").strip()
        bedtime = None
        if bedtime_input:
            try:
                bedtime = datetime.strptime(bedtime_input, "%H:%M").time()
            except ValueError:
                print("警告: 无效的时间格式，入睡时间将设为空。")
        
        # 获取醒来时间
        wake_time_input = input("请输入醒来时间 (HH:MM): ").strip()
        wake_time = None
        if wake_time_input:
            try:
                wake_time = datetime.strptime(wake_time_input, "%H:%M").time()
            except ValueError:
                print("警告: 无效的时间格式，醒来时间将设为空。")
        
        # 获取睡眠时长
        duration_input = input("请输入睡眠时长 (小时，如7.5): ").strip()
        duration_hours = 0.0
        if duration_input:
            try:
                duration_hours = float(duration_input)
            except ValueError:
                print("警告: 无效的时长格式，睡眠时长将设为0。")
        
        # 获取睡眠质量
        print("\n睡眠质量选项:")
        print("1. 差")
        print("2. 一般")
        print("3. 良好 (默认)")
        print("4. 优秀")
        quality_input = input("请选择睡眠质量 (1-4): ").strip()
        
        quality = SleepQuality.GOOD
        if quality_input == "1":
            quality = SleepQuality.POOR
        elif quality_input == "2":
            quality = SleepQuality.FAIR
        elif quality_input == "4":
            quality = SleepQuality.EXCELLENT
        
        # 深度睡眠时长
        deep_sleep_input = input("请输入深度睡眠时长 (分钟，可选): ").strip()
        deep_sleep_minutes = None
        if deep_sleep_input:
            try:
                deep_sleep_minutes = int(deep_sleep_input)
            except ValueError:
                print("警告: 无效的深度睡眠时长格式。")
        
        # 夜间醒来次数
        awakenings_input = input("请输入夜间醒来次数 (默认0): ").strip()
        awakenings = 0
        if awakenings_input:
            try:
                awakenings = int(awakenings_input)
            except ValueError:
                print("警告: 无效的醒来次数格式。")
        
        # 睡眠效率
        efficiency_input = input("请输入睡眠效率 (0-100，可选): ").strip()
        sleep_efficiency = None
        if efficiency_input:
            try:
                sleep_efficiency = float(efficiency_input)
            except ValueError:
                print("警告: 无效的睡眠效率格式。")
        
        # 创建睡眠数据对象
        sleep_data = SleepData(
            date=target_date,
            bedtime=bedtime,
            wake_time=wake_time,
            duration_hours=duration_hours,
            quality=quality,
            deep_sleep_minutes=deep_sleep_minutes,
            awakenings=awakenings,
            sleep_efficiency=sleep_efficiency,
            source="manual"
        )
        
        # 保存数据
        if self.storage.save_sleep_data(sleep_data):
            print("\n睡眠数据保存成功！")
        else:
            print("\n睡眠数据保存失败！")
    
    def input_activity_data(self):
        """手动输入运动数据"""
        print("\n" + "=" * 60)
        print("输入运动数据")
        print("=" * 60)
        
        # 获取日期
        date_input = input("请输入日期 (YYYY-MM-DD，默认今天): ").strip()
        if not date_input:
            target_date = date.today()
        else:
            try:
                target_date = datetime.strptime(date_input, "%Y-%m-%d").date()
            except ValueError:
                print("错误: 无效的日期格式。")
                return
        
        # 获取运动类型
        print("\n运动类型选项:")
        print("1. 步行 (默认)")
        print("2. 跑步")
        print("3. 骑行")
        print("4. 游泳")
        print("5. 健身")
        print("6. 瑜伽")
        print("7. 其他")
        type_input = input("请选择运动类型 (1-7): ").strip()
        
        activity_type = ActivityType.WALKING
        if type_input == "2":
            activity_type = ActivityType.RUNNING
        elif type_input == "3":
            activity_type = ActivityType.CYCLING
        elif type_input == "4":
            activity_type = ActivityType.SWIMMING
        elif type_input == "5":
            activity_type = ActivityType.GYM
        elif type_input == "6":
            activity_type = ActivityType.YOGA
        elif type_input == "7":
            activity_type = ActivityType.OTHER
        
        # 获取运动时长
        duration_input = input("请输入运动时长 (分钟): ").strip()
        duration_minutes = 0
        if duration_input:
            try:
                duration_minutes = int(duration_input)
            except ValueError:
                print("警告: 无效的时长格式。")
        
        # 获取消耗卡路里
        calories_input = input("请输入消耗卡路里 (可选): ").strip()
        calories_burned = 0
        if calories_input:
            try:
                calories_burned = int(calories_input)
            except ValueError:
                print("警告: 无效的卡路里格式。")
        
        # 获取步数
        steps_input = input("请输入步数 (可选，适用于步行/跑步): ").strip()
        steps = None
        if steps_input:
            try:
                steps = int(steps_input)
            except ValueError:
                print("警告: 无效的步数格式。")
        
        # 获取距离
        distance_input = input("请输入距离 (公里，可选): ").strip()
        distance_km = None
        if distance_input:
            try:
                distance_km = float(distance_input)
            except ValueError:
                print("警告: 无效的距离格式。")
        
        # 获取运动强度
        print("\n运动强度选项:")
        print("1. 低强度")
        print("2. 中等强度 (默认)")
        print("3. 高强度")
        intensity_input = input("请选择运动强度 (1-3): ").strip()
        
        intensity = "moderate"
        if intensity_input == "1":
            intensity = "low"
        elif intensity_input == "3":
            intensity = "high"
        
        # 创建运动数据对象
        activity_data = ActivityData(
            date=target_date,
            activity_type=activity_type,
            duration_minutes=duration_minutes,
            calories_burned=calories_burned,
            steps=steps,
            distance_km=distance_km,
            intensity=intensity,
            source="manual"
        )
        
        # 保存数据
        if self.storage.save_activity_data(activity_data):
            print("\n运动数据保存成功！")
        else:
            print("\n运动数据保存失败！")
    
    def input_heart_rate_data(self):
        """手动输入心率数据"""
        print("\n" + "=" * 60)
        print("输入心率数据")
        print("=" * 60)
        
        # 获取日期
        date_input = input("请输入日期 (YYYY-MM-DD，默认今天): ").strip()
        if not date_input:
            target_date = date.today()
        else:
            try:
                target_date = datetime.strptime(date_input, "%Y-%m-%d").date()
            except ValueError:
                print("错误: 无效的日期格式。")
                return
        
        # 获取静息心率
        resting_input = input("请输入静息心率 (默认70): ").strip()
        resting_heart_rate = 70
        if resting_input:
            try:
                resting_heart_rate = int(resting_input)
            except ValueError:
                print("警告: 无效的静息心率格式。")
        
        # 获取平均心率
        avg_input = input("请输入平均心率 (可选): ").strip()
        average_heart_rate = None
        if avg_input:
            try:
                average_heart_rate = int(avg_input)
            except ValueError:
                print("警告: 无效的平均心率格式。")
        
        # 获取最高心率
        max_input = input("请输入最高心率 (可选): ").strip()
        max_heart_rate = None
        if max_input:
            try:
                max_heart_rate = int(max_input)
            except ValueError:
                print("警告: 无效的最高心率格式。")
        
        # 获取最低心率
        min_input = input("请输入最低心率 (可选): ").strip()
        min_heart_rate = None
        if min_input:
            try:
                min_heart_rate = int(min_input)
            except ValueError:
                print("警告: 无效的最低心率格式。")
        
        # 获取心率变异性
        hrv_input = input("请输入心率变异性 (毫秒，可选): ").strip()
        hrv_ms = None
        if hrv_input:
            try:
                hrv_ms = float(hrv_input)
            except ValueError:
                print("警告: 无效的心率变异性格式。")
        
        # 创建心率数据对象
        heart_rate_data = HeartRateData(
            date=target_date,
            resting_heart_rate=resting_heart_rate,
            average_heart_rate=average_heart_rate,
            max_heart_rate=max_heart_rate,
            min_heart_rate=min_heart_rate,
            hrv_ms=hrv_ms,
            source="manual"
        )
        
        # 保存数据
        if self.storage.save_heart_rate_data(heart_rate_data):
            print("\n心率数据保存成功！")
        else:
            print("\n心率数据保存失败！")


class DataImporter:
    """数据导入器类"""
    
    def __init__(self, storage: DataStorage):
        """
        初始化数据导入器
        
        Args:
            storage: 数据存储管理器
        """
        self.storage = storage
    
    def import_from_csv(self, file_path: str, data_type: str) -> int:
        """
        从CSV文件导入数据
        
        Args:
            file_path: CSV文件路径
            data_type: 数据类型 (sleep, activity, heart_rate)
        
        Returns:
            导入的记录数量
        
        Raises:
            ValueError: 当数据类型无效时
            FileNotFoundError: 当文件不存在时
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件 '{file_path}' 不存在")
        
        if data_type not in ["sleep", "activity", "heart_rate"]:
            raise ValueError(f"无效的数据类型: {data_type}")
        
        imported_count = 0
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                try:
                    if data_type == "sleep":
                        sleep_data = self._parse_sleep_row(row)
                        if self.storage.save_sleep_data(sleep_data):
                            imported_count += 1
                    elif data_type == "activity":
                        activity_data = self._parse_activity_row(row)
                        if self.storage.save_activity_data(activity_data):
                            imported_count += 1
                    elif data_type == "heart_rate":
                        heart_rate_data = self._parse_heart_rate_row(row)
                        if self.storage.save_heart_rate_data(heart_rate_data):
                            imported_count += 1
                except Exception as e:
                    print(f"跳过无效行: {str(e)}")
                    continue
        
        return imported_count
    
    def _parse_sleep_row(self, row: Dict[str, str]) -> SleepData:
        """解析睡眠数据行"""
        # 必需字段
        date_str = row.get('date', row.get('日期', ''))
        if not date_str:
            raise ValueError("缺少日期字段")
        
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        
        # 可选字段
        bedtime = None
        bedtime_str = row.get('bedtime', row.get('入睡时间', ''))
        if bedtime_str:
            bedtime = datetime.strptime(bedtime_str, "%H:%M").time()
        
        wake_time = None
        wake_time_str = row.get('wake_time', row.get('醒来时间', ''))
        if wake_time_str:
            wake_time = datetime.strptime(wake_time_str, "%H:%M").time()
        
        duration_hours = 0.0
        duration_str = row.get('duration_hours', row.get('睡眠时长', ''))
        if duration_str:
            duration_hours = float(duration_str)
        
        quality = SleepQuality.GOOD
        quality_str = row.get('quality', row.get('睡眠质量', ''))
        if quality_str:
            try:
                quality = SleepQuality(quality_str)
            except ValueError:
                pass
        
        deep_sleep_minutes = None
        deep_str = row.get('deep_sleep_minutes', row.get('深度睡眠', ''))
        if deep_str:
            deep_sleep_minutes = int(deep_str)
        
        awakenings = 0
        awakenings_str = row.get('awakenings', row.get('醒来次数', ''))
        if awakenings_str:
            awakenings = int(awakenings_str)
        
        sleep_efficiency = None
        efficiency_str = row.get('sleep_efficiency', row.get('睡眠效率', ''))
        if efficiency_str:
            sleep_efficiency = float(efficiency_str)
        
        return SleepData(
            date=target_date,
            bedtime=bedtime,
            wake_time=wake_time,
            duration_hours=duration_hours,
            quality=quality,
            deep_sleep_minutes=deep_sleep_minutes,
            awakenings=awakenings,
            sleep_efficiency=sleep_efficiency,
            source=row.get('source', 'csv')
        )
    
    def _parse_activity_row(self, row: Dict[str, str]) -> ActivityData:
        """解析运动数据行"""
        # 必需字段
        date_str = row.get('date', row.get('日期', ''))
        if not date_str:
            raise ValueError("缺少日期字段")
        
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        
        # 运动类型
        activity_type = ActivityType.WALKING
        type_str = row.get('activity_type', row.get('运动类型', ''))
        if type_str:
            try:
                activity_type = ActivityType(type_str)
            except ValueError:
                pass
        
        # 运动时长
        duration_minutes = 0
        duration_str = row.get('duration_minutes', row.get('运动时长', ''))
        if duration_str:
            duration_minutes = int(duration_str)
        
        # 消耗卡路里
        calories_burned = 0
        calories_str = row.get('calories_burned', row.get('消耗卡路里', ''))
        if calories_str:
            calories_burned = int(calories_str)
        
        # 步数
        steps = None
        steps_str = row.get('steps', row.get('步数', ''))
        if steps_str:
            steps = int(steps_str)
        
        # 距离
        distance_km = None
        distance_str = row.get('distance_km', row.get('距离', ''))
        if distance_str:
            distance_km = float(distance_str)
        
        # 运动强度
        intensity = row.get('intensity', row.get('运动强度', 'moderate'))
        
        return ActivityData(
            date=target_date,
            activity_type=activity_type,
            duration_minutes=duration_minutes,
            calories_burned=calories_burned,
            steps=steps,
            distance_km=distance_km,
            intensity=intensity,
            source=row.get('source', 'csv')
        )
    
    def _parse_heart_rate_row(self, row: Dict[str, str]) -> HeartRateData:
        """解析心率数据行"""
        # 必需字段
        date_str = row.get('date', row.get('日期', ''))
        if not date_str:
            raise ValueError("缺少日期字段")
        
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        
        # 静息心率
        resting_heart_rate = 70
        resting_str = row.get('resting_heart_rate', row.get('静息心率', ''))
        if resting_str:
            resting_heart_rate = int(resting_str)
        
        # 平均心率
        average_heart_rate = None
        avg_str = row.get('average_heart_rate', row.get('平均心率', ''))
        if avg_str:
            average_heart_rate = int(avg_str)
        
        # 最高心率
        max_heart_rate = None
        max_str = row.get('max_heart_rate', row.get('最高心率', ''))
        if max_str:
            max_heart_rate = int(max_str)
        
        # 最低心率
        min_heart_rate = None
        min_str = row.get('min_heart_rate', row.get('最低心率', ''))
        if min_str:
            min_heart_rate = int(min_str)
        
        # 心率变异性
        hrv_ms = None
        hrv_str = row.get('hrv_ms', row.get('心率变异性', ''))
        if hrv_str:
            hrv_ms = float(hrv_str)
        
        return HeartRateData(
            date=target_date,
            resting_heart_rate=resting_heart_rate,
            average_heart_rate=average_heart_rate,
            max_heart_rate=max_heart_rate,
            min_heart_rate=min_heart_rate,
            hrv_ms=hrv_ms,
            source=row.get('source', 'csv')
        )
    
    def generate_sample_data(self, days: int = 30) -> int:
        """
        生成示例数据（用于测试）
        
        Args:
            days: 生成数据的天数
        
        Returns:
            生成的记录总数
        """
        total_count = 0
        today = date.today()
        
        for i in range(days):
            target_date = today - timedelta(days=i)
            
            # 生成睡眠数据
            sleep_duration = 6.5 + (i % 3) * 0.5  # 6.5-8.0小时
            bedtime_hour = 22 + (i % 3)  # 22:00-24:00
            wake_hour = 6 + (i % 2)  # 6:00-7:00
            
            quality_index = i % 4
            if quality_index == 0:
                quality = SleepQuality.POOR
            elif quality_index == 1:
                quality = SleepQuality.FAIR
            elif quality_index == 2:
                quality = SleepQuality.GOOD
            else:
                quality = SleepQuality.EXCELLENT
            
            sleep_data = SleepData(
                date=target_date,
                bedtime=time(hour=bedtime_hour, minute=0),
                wake_time=time(hour=wake_hour, minute=30),
                duration_hours=sleep_duration,
                quality=quality,
                deep_sleep_minutes=int(sleep_duration * 60 * 0.25),
                light_sleep_minutes=int(sleep_duration * 60 * 0.55),
                rem_sleep_minutes=int(sleep_duration * 60 * 0.20),
                awakenings=i % 3,
                sleep_efficiency=80 + (i % 20),
                source="sample"
            )
            
            if self.storage.save_sleep_data(sleep_data):
                total_count += 1
            
            # 生成运动数据（每隔一天）
            if i % 2 == 0:
                activity_types = [ActivityType.WALKING, ActivityType.RUNNING, ActivityType.CYCLING]
                activity_type = activity_types[i % 3]
                
                duration = 30 + (i % 3) * 15  # 30-60分钟
                calories = 200 + (i % 3) * 100  # 200-400卡路里
                steps = 5000 + (i % 5) * 1000 if activity_type in [ActivityType.WALKING, ActivityType.RUNNING] else None
                
                activity_data = ActivityData(
                    date=target_date,
                    activity_type=activity_type,
                    duration_minutes=duration,
                    calories_burned=calories,
                    steps=steps,
                    distance_km=steps / 1300 if steps else None,
                    intensity="moderate" if i % 3 == 0 else ("low" if i % 3 == 1 else "high"),
                    source="sample"
                )
                
                if self.storage.save_activity_data(activity_data):
                    total_count += 1
            
            # 生成心率数据
            resting_hr = 65 + (i % 10)  # 65-74
            avg_hr = 75 + (i % 10)  # 75-84
            max_hr = 120 + (i % 20)  # 120-139
            min_hr = 55 + (i % 5)  # 55-59
            hrv = 35 + (i % 15)  # 35-49
            
            heart_rate_data = HeartRateData(
                date=target_date,
                resting_heart_rate=resting_hr,
                average_heart_rate=avg_hr,
                max_heart_rate=max_hr,
                min_heart_rate=min_hr,
                hrv_ms=hrv,
                source="sample"
            )
            
            if self.storage.save_heart_rate_data(heart_rate_data):
                total_count += 1
        
        return total_count
