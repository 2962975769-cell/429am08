#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
关联分析模块 - 实现跨维度关联分析引擎
核心创新点：自动计算不同指标间的相关性
"""

from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Any, Tuple
from collections import defaultdict

try:
    import numpy as np
    from scipy.stats import pearsonr, spearmanr
    HAS_STATS = True
except ImportError:
    HAS_STATS = False
    print("警告: 未安装 numpy 或 scipy，部分统计功能可能受限")

from models import (
    SleepData, ActivityData, HeartRateData, 
    DailyHealthSummary, SleepQuality, ActivityType
)
from storage import DataStorage


class CorrelationAnalyzer:
    """关联分析引擎类"""
    
    def __init__(self, storage: DataStorage):
        """
        初始化关联分析引擎
        
        Args:
            storage: 数据存储管理器
        """
        self.storage = storage
    
    def analyze_sleep_vs_next_day_resting_hr(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, Any]:
        """
        分析睡眠时长与次日静息心率的相关性
        
        Args:
            start_date: 分析开始日期
            end_date: 分析结束日期
        
        Returns:
            包含相关性分析结果的字典
        """
        result = {
            "status": "success",
            "message": "",
            "correlation": 0.0,
            "p_value": 1.0,
            "sample_size": 0,
            "data_points": []
        }
        
        # 获取睡眠数据和次日的心率数据
        sleep_data = self.storage.get_sleep_data(start_date, end_date)
        
        if len(sleep_data) < 3:
            result["status"] = "error"
            result["message"] = "睡眠数据不足，需要至少3天的数据"
            return result
        
        # 构建数据对：(睡眠时长, 次日静息心率)
        data_pairs = []
        
        for sleep in sleep_data:
            # 计算次日日期
            next_day = sleep.date + timedelta(days=1)
            
            # 获取次日的心率数据
            next_day_start = datetime.combine(next_day, datetime.min.time())
            next_day_end = datetime.combine(next_day, datetime.max.time())
            
            heart_rate_data = self.storage.get_heart_rate_data(next_day_start, next_day_end)
            
            if heart_rate_data:
                hr = heart_rate_data[0]
                data_pairs.append({
                    "sleep_duration": sleep.duration_hours,
                    "resting_hr": hr.resting_heart_rate,
                    "sleep_date": sleep.date.isoformat(),
                    "hr_date": next_day.isoformat(),
                    "sleep_quality": sleep.quality.value
                })
        
        if len(data_pairs) < 3:
            result["status"] = "error"
            result["message"] = "匹配的睡眠和心率数据不足，需要至少3天的匹配数据"
            return result
        
        # 提取数值数据
        sleep_durations = [p["sleep_duration"] for p in data_pairs]
        resting_hrs = [p["resting_hr"] for p in data_pairs]
        
        result["sample_size"] = len(data_pairs)
        result["data_points"] = data_pairs
        
        # 计算相关性
        if HAS_STATS:
            # 使用皮尔逊相关系数
            correlation, p_value = pearsonr(sleep_durations, resting_hrs)
            result["correlation"] = float(correlation)
            result["p_value"] = float(p_value)
        else:
            # 简单的相关性计算（如果没有统计库）
            result["correlation"] = self._simple_correlation(sleep_durations, resting_hrs)
            result["p_value"] = 0.5  # 占位值
            result["message"] = "使用简单相关性计算（未安装scipy）"
        
        return result
    
    def analyze_activity_vs_heart_rate(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, Any]:
        """
        分析运动与心率变化的相关性
        
        Args:
            start_date: 分析开始日期
            end_date: 分析结束日期
        
        Returns:
            包含相关性分析结果的字典
        """
        result = {
            "status": "success",
            "message": "",
            "duration_vs_avg_hr": 0.0,
            "calories_vs_avg_hr": 0.0,
            "sample_size": 0,
            "data_points": []
        }
        
        # 获取运动数据和同日的心率数据
        activity_data = self.storage.get_activity_data(start_date, end_date)
        heart_rate_data = self.storage.get_heart_rate_data(start_date, end_date)
        
        if len(activity_data) < 3 or len(heart_rate_data) < 3:
            result["status"] = "error"
            result["message"] = "数据不足，需要至少3天的运动和心率数据"
            return result
        
        # 按日期聚合运动数据
        daily_activity = defaultdict(lambda: {"duration": 0, "calories": 0})
        
        for activity in activity_data:
            daily_activity[activity.date]["duration"] += activity.duration_minutes
            daily_activity[activity.date]["calories"] += activity.calories_burned
        
        # 构建数据对
        data_pairs = []
        
        for hr in heart_rate_data:
            if hr.date in daily_activity:
                activity = daily_activity[hr.date]
                data_pairs.append({
                    "date": hr.date.isoformat(),
                    "activity_duration": activity["duration"],
                    "calories_burned": activity["calories"],
                    "resting_hr": hr.resting_heart_rate,
                    "average_hr": hr.average_heart_rate if hr.average_heart_rate else hr.resting_heart_rate
                })
        
        if len(data_pairs) < 3:
            result["status"] = "error"
            result["message"] = "匹配的运动和心率数据不足"
            return result
        
        result["sample_size"] = len(data_pairs)
        result["data_points"] = data_pairs
        
        # 提取数值数据
        durations = [p["activity_duration"] for p in data_pairs]
        calories = [p["calories_burned"] for p in data_pairs]
        avg_hrs = [p["average_hr"] for p in data_pairs]
        
        # 计算相关性
        if HAS_STATS:
            duration_corr, _ = pearsonr(durations, avg_hrs)
            calories_corr, _ = pearsonr(calories, avg_hrs)
            result["duration_vs_avg_hr"] = float(duration_corr)
            result["calories_vs_avg_hr"] = float(calories_corr)
        else:
            result["duration_vs_avg_hr"] = self._simple_correlation(durations, avg_hrs)
            result["calories_vs_avg_hr"] = self._simple_correlation(calories, avg_hrs)
            result["message"] = "使用简单相关性计算（未安装scipy）"
        
        return result
    
    def analyze_sleep_quality_vs_activity(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, Any]:
        """
        分析睡眠质量与运动的相关性
        
        Args:
            start_date: 分析开始日期
            end_date: 分析结束日期
        
        Returns:
            包含相关性分析结果的字典
        """
        result = {
            "status": "success",
            "message": "",
            "duration_vs_sleep_quality": 0.0,
            "calories_vs_sleep_quality": 0.0,
            "sample_size": 0,
            "data_points": []
        }
        
        # 获取睡眠数据和同日的运动数据
        sleep_data = self.storage.get_sleep_data(start_date, end_date)
        activity_data = self.storage.get_activity_data(start_date, end_date)
        
        if len(sleep_data) < 3:
            result["status"] = "error"
            result["message"] = "睡眠数据不足，需要至少3天的数据"
            return result
        
        # 睡眠质量到数值的映射
        quality_mapping = {
            SleepQuality.POOR: 1,
            SleepQuality.FAIR: 2,
            SleepQuality.GOOD: 3,
            SleepQuality.EXCELLENT: 4
        }
        
        # 按日期聚合运动数据
        daily_activity = defaultdict(lambda: {"duration": 0, "calories": 0})
        
        for activity in activity_data:
            daily_activity[activity.date]["duration"] += activity.duration_minutes
            daily_activity[activity.date]["calories"] += activity.calories_burned
        
        # 构建数据对
        data_pairs = []
        
        for sleep in sleep_data:
            activity = daily_activity.get(sleep.date, {"duration": 0, "calories": 0})
            data_pairs.append({
                "date": sleep.date.isoformat(),
                "sleep_quality": quality_mapping.get(sleep.quality, 2),
                "sleep_quality_name": sleep.quality.value,
                "sleep_duration": sleep.duration_hours,
                "activity_duration": activity["duration"],
                "calories_burned": activity["calories"]
            })
        
        if len(data_pairs) < 3:
            result["status"] = "error"
            result["message"] = "数据不足"
            return result
        
        result["sample_size"] = len(data_pairs)
        result["data_points"] = data_pairs
        
        # 提取数值数据
        qualities = [p["sleep_quality"] for p in data_pairs]
        durations = [p["activity_duration"] for p in data_pairs]
        calories = [p["calories_burned"] for p in data_pairs]
        
        # 计算相关性
        if HAS_STATS:
            # 使用斯皮尔曼等级相关（因为睡眠质量是有序分类变量）
            duration_corr, _ = spearmanr(durations, qualities)
            calories_corr, _ = spearmanr(calories, qualities)
            result["duration_vs_sleep_quality"] = float(duration_corr)
            result["calories_vs_sleep_quality"] = float(calories_corr)
        else:
            result["duration_vs_sleep_quality"] = self._simple_correlation(durations, qualities)
            result["calories_vs_sleep_quality"] = self._simple_correlation(calories, qualities)
            result["message"] = "使用简单相关性计算（未安装scipy）"
        
        return result
    
    def analyze_hrv_vs_sleep(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, Any]:
        """
        分析心率变异性(HRV)与睡眠的相关性
        
        Args:
            start_date: 分析开始日期
            end_date: 分析结束日期
        
        Returns:
            包含相关性分析结果的字典
        """
        result = {
            "status": "success",
            "message": "",
            "hrv_vs_sleep_duration": 0.0,
            "hrv_vs_sleep_quality": 0.0,
            "sample_size": 0,
            "data_points": []
        }
        
        # 获取心率数据（包含HRV）和同日的睡眠数据
        heart_rate_data = self.storage.get_heart_rate_data(start_date, end_date)
        sleep_data = self.storage.get_sleep_data(start_date, end_date)
        
        # 过滤出有HRV数据的记录
        hr_with_hrv = [hr for hr in heart_rate_data if hr.hrv_ms is not None]
        
        if len(hr_with_hrv) < 3 or len(sleep_data) < 3:
            result["status"] = "error"
            result["message"] = "数据不足，需要至少3天的HRV和睡眠数据"
            return result
        
        # 睡眠质量到数值的映射
        quality_mapping = {
            SleepQuality.POOR: 1,
            SleepQuality.FAIR: 2,
            SleepQuality.GOOD: 3,
            SleepQuality.EXCELLENT: 4
        }
        
        # 按日期索引睡眠数据
        sleep_by_date = {sleep.date: sleep for sleep in sleep_data}
        
        # 构建数据对
        data_pairs = []
        
        for hr in hr_with_hrv:
            if hr.date in sleep_by_date:
                sleep = sleep_by_date[hr.date]
                data_pairs.append({
                    "date": hr.date.isoformat(),
                    "hrv_ms": hr.hrv_ms,
                    "sleep_duration": sleep.duration_hours,
                    "sleep_quality": quality_mapping.get(sleep.quality, 2),
                    "sleep_quality_name": sleep.quality.value,
                    "resting_hr": hr.resting_heart_rate
                })
        
        if len(data_pairs) < 3:
            result["status"] = "error"
            result["message"] = "匹配的HRV和睡眠数据不足"
            return result
        
        result["sample_size"] = len(data_pairs)
        result["data_points"] = data_pairs
        
        # 提取数值数据
        hrv_values = [p["hrv_ms"] for p in data_pairs]
        sleep_durations = [p["sleep_duration"] for p in data_pairs]
        sleep_qualities = [p["sleep_quality"] for p in data_pairs]
        
        # 计算相关性
        if HAS_STATS:
            duration_corr, _ = pearsonr(hrv_values, sleep_durations)
            quality_corr, _ = spearmanr(hrv_values, sleep_qualities)
            result["hrv_vs_sleep_duration"] = float(duration_corr)
            result["hrv_vs_sleep_quality"] = float(quality_corr)
        else:
            result["hrv_vs_sleep_duration"] = self._simple_correlation(hrv_values, sleep_durations)
            result["hrv_vs_sleep_quality"] = self._simple_correlation(hrv_values, sleep_qualities)
            result["message"] = "使用简单相关性计算（未安装scipy）"
        
        return result
    
    def analyze_all_correlations(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, Dict[str, Any]]:
        """
        执行所有相关性分析
        
        Args:
            start_date: 分析开始日期
            end_date: 分析结束日期
        
        Returns:
            包含所有分析结果的字典
        """
        results = {}
        
        # 1. 睡眠时长 vs 次日静息心率
        results["睡眠时长与次日静息心率"] = self.analyze_sleep_vs_next_day_resting_hr(
            start_date, end_date
        )
        
        # 2. 运动 vs 心率变化
        results["运动与心率变化"] = self.analyze_activity_vs_heart_rate(
            start_date, end_date
        )
        
        # 3. 睡眠质量 vs 运动
        results["睡眠质量与运动"] = self.analyze_sleep_quality_vs_activity(
            start_date, end_date
        )
        
        # 4. HRV vs 睡眠
        results["心率变异性与睡眠"] = self.analyze_hrv_vs_sleep(
            start_date, end_date
        )
        
        return results
    
    def get_insights(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> List[Dict[str, Any]]:
        """
        基于相关性分析生成健康洞察
        
        Args:
            start_date: 分析开始日期
            end_date: 分析结束日期
        
        Returns:
            健康洞察列表
        """
        insights = []
        
        # 执行所有分析
        all_results = self.analyze_all_correlations(start_date, end_date)
        
        # 1. 分析睡眠与心率的关系
        sleep_hr_result = all_results.get("睡眠时长与次日静息心率", {})
        if sleep_hr_result.get("status") == "success":
            corr = sleep_hr_result.get("correlation", 0)
            
            if corr < -0.3:
                insights.append({
                    "category": "睡眠与心率",
                    "type": "positive",
                    "title": "睡眠改善心率效果明显",
                    "message": f"您的数据显示，睡眠时长每增加1小时，次日静息心率平均降低约{abs(corr)*10:.1f}%。这表明充足的睡眠对您的心血管健康非常有益。",
                    "recommendation": "建议继续保持7-9小时的优质睡眠，这将有助于维持健康的静息心率。"
                })
            elif corr > 0.3:
                insights.append({
                    "category": "睡眠与心率",
                    "type": "warning",
                    "title": "睡眠与心率关系异常",
                    "message": f"您的数据显示，睡眠时长增加与次日静息心率升高相关。这可能表明睡眠质量不佳或存在其他健康因素。",
                    "recommendation": "建议关注睡眠质量，考虑进行睡眠监测或咨询医生。"
                })
        
        # 2. 分析运动与心率的关系
        activity_hr_result = all_results.get("运动与心率变化", {})
        if activity_hr_result.get("status") == "success":
            duration_corr = activity_hr_result.get("duration_vs_avg_hr", 0)
            
            if duration_corr > 0.3:
                insights.append({
                    "category": "运动与心率",
                    "type": "info",
                    "title": "运动对心率的即时影响",
                    "message": f"您的数据显示，运动时长与当日平均心率呈正相关。这是正常的生理反应，表明运动在有效刺激心血管系统。",
                    "recommendation": "继续保持规律运动，但注意监测运动强度，避免过度疲劳。"
                })
        
        # 3. 分析睡眠质量与运动的关系
        sleep_quality_result = all_results.get("睡眠质量与运动", {})
        if sleep_quality_result.get("status") == "success":
            duration_corr = sleep_quality_result.get("duration_vs_sleep_quality", 0)
            
            if duration_corr > 0.3:
                insights.append({
                    "category": "运动与睡眠质量",
                    "type": "positive",
                    "title": "运动显著改善睡眠质量",
                    "message": f"您的数据显示，运动时长与睡眠质量呈正相关。这表明规律运动对您的睡眠有积极影响。",
                    "recommendation": "建议继续保持每日运动，尤其是在下午或傍晚进行适度运动，可能会进一步改善睡眠质量。"
                })
            elif duration_corr < -0.3:
                insights.append({
                    "category": "运动与睡眠质量",
                    "type": "warning",
                    "title": "运动时间可能影响睡眠",
                    "message": f"您的数据显示，运动时长增加与睡眠质量下降相关。这可能是由于运动时间过晚或运动强度过大。",
                    "recommendation": "建议避免在睡前3小时内进行高强度运动，可尝试将运动时间调整到早晨或下午。"
                })
        
        # 4. 分析HRV与睡眠的关系
        hrv_result = all_results.get("心率变异性与睡眠", {})
        if hrv_result.get("status") == "success":
            duration_corr = hrv_result.get("hrv_vs_sleep_duration", 0)
            quality_corr = hrv_result.get("hrv_vs_sleep_quality", 0)
            
            if duration_corr > 0.3 or quality_corr > 0.3:
                insights.append({
                    "category": "心率变异性与睡眠",
                    "type": "positive",
                    "title": "睡眠对自主神经功能的积极影响",
                    "message": f"您的数据显示，更好的睡眠（时长或质量）与更高的心率变异性(HRV)相关。HRV升高是自主神经功能良好的标志。",
                    "recommendation": "继续重视睡眠健康，优质睡眠对自主神经系统的平衡和整体健康至关重要。"
                })
        
        return insights
    
    def _simple_correlation(self, x: List[float], y: List[float]) -> float:
        """
        简单的相关性计算（当没有scipy时使用）
        
        Args:
            x: 第一组数据
            y: 第二组数据
        
        Returns:
            相关系数（-1到1之间）
        """
        if len(x) != len(y) or len(x) < 2:
            return 0.0
        
        try:
            n = len(x)
            
            # 计算均值
            mean_x = sum(x) / n
            mean_y = sum(y) / n
            
            # 计算协方差和标准差
            covariance = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y))
            
            std_x = (sum((xi - mean_x) ** 2 for xi in x) / n) ** 0.5
            std_y = (sum((yi - mean_y) ** 2 for yi in y) / n) ** 0.5
            
            if std_x == 0 or std_y == 0:
                return 0.0
            
            # 计算皮尔逊相关系数
            correlation = covariance / (n * std_x * std_y)
            
            # 限制在-1到1之间
            return max(-1.0, min(1.0, correlation))
        except Exception:
            return 0.0
