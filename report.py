#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报告生成模块 - 实现健康周报生成器
核心功能：汇总数据、生成个性化改善建议
"""

from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Any
from collections import defaultdict

from models import (
    SleepData, ActivityData, HeartRateData, 
    DailyHealthSummary, SleepQuality, ActivityType
)
from storage import DataStorage
from analysis import CorrelationAnalyzer


class WeeklyReportGenerator:
    """健康周报生成器类"""
    
    def __init__(self, storage: DataStorage, analyzer: CorrelationAnalyzer):
        """
        初始化健康周报生成器
        
        Args:
            storage: 数据存储管理器
            analyzer: 关联分析引擎
        """
        self.storage = storage
        self.analyzer = analyzer
    
    def generate_report(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> str:
        """
        生成健康周报
        
        Args:
            start_date: 报告开始日期
            end_date: 报告结束日期
        
        Returns:
            格式化的报告文本
        """
        # 获取数据
        sleep_data = self.storage.get_sleep_data(start_date, end_date)
        activity_data = self.storage.get_activity_data(start_date, end_date)
        heart_rate_data = self.storage.get_heart_rate_data(start_date, end_date)
        
        # 生成报告
        report_lines = []
        
        # 报告标题
        report_lines.append("=" * 80)
        report_lines.append("                          个 人 健 康 周 报")
        report_lines.append("=" * 80)
        report_lines.append("")
        report_lines.append(f"报告周期: {start_date.strftime('%Y年%m月%d日')} - {end_date.strftime('%Y年%m月%d日')}")
        report_lines.append(f"生成时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}")
        report_lines.append("")
        
        # 1. 数据概览
        report_lines.append("-" * 80)
        report_lines.append("一、数据概览")
        report_lines.append("-" * 80)
        report_lines.append("")
        
        # 睡眠数据概览
        sleep_summary = self._generate_sleep_summary(sleep_data)
        report_lines.extend(sleep_summary)
        report_lines.append("")
        
        # 运动数据概览
        activity_summary = self._generate_activity_summary(activity_data)
        report_lines.extend(activity_summary)
        report_lines.append("")
        
        # 心率数据概览
        hr_summary = self._generate_heart_rate_summary(heart_rate_data)
        report_lines.extend(hr_summary)
        report_lines.append("")
        
        # 2. 健康评分
        report_lines.append("-" * 80)
        report_lines.append("二、健康评分")
        report_lines.append("-" * 80)
        report_lines.append("")
        
        health_scores = self._calculate_health_scores(sleep_data, activity_data, heart_rate_data)
        report_lines.extend(health_scores)
        report_lines.append("")
        
        # 3. 相关性分析
        report_lines.append("-" * 80)
        report_lines.append("三、跨维度关联分析")
        report_lines.append("-" * 80)
        report_lines.append("")
        
        correlation_analysis = self._generate_correlation_analysis(start_date, end_date)
        report_lines.extend(correlation_analysis)
        report_lines.append("")
        
        # 4. 健康洞察
        report_lines.append("-" * 80)
        report_lines.append("四、健康洞察")
        report_lines.append("-" * 80)
        report_lines.append("")
        
        insights = self._generate_insights(start_date, end_date)
        report_lines.extend(insights)
        report_lines.append("")
        
        # 5. 个性化建议
        report_lines.append("-" * 80)
        report_lines.append("五、个性化改善建议")
        report_lines.append("-" * 80)
        report_lines.append("")
        
        recommendations = self._generate_recommendations(
            sleep_data, activity_data, heart_rate_data, 
            start_date, end_date
        )
        report_lines.extend(recommendations)
        report_lines.append("")
        
        # 6. 下周目标
        report_lines.append("-" * 80)
        report_lines.append("六、下周目标建议")
        report_lines.append("-" * 80)
        report_lines.append("")
        
        goals = self._generate_weekly_goals(sleep_data, activity_data, heart_rate_data)
        report_lines.extend(goals)
        report_lines.append("")
        
        # 报告底部
        report_lines.append("=" * 80)
        report_lines.append("                          报告结束")
        report_lines.append("=" * 80)
        
        return "\n".join(report_lines)
    
    def _generate_sleep_summary(self, sleep_data: List[SleepData]) -> List[str]:
        """生成睡眠数据摘要"""
        lines = []
        
        if not sleep_data:
            lines.append("【睡眠数据】暂无数据")
            return lines
        
        # 计算统计数据
        total_days = len(sleep_data)
        avg_duration = sum(d.duration_hours for d in sleep_data) / total_days
        
        # 统计睡眠质量
        quality_counts = defaultdict(int)
        for d in sleep_data:
            quality_counts[d.quality.value] += 1
        
        # 计算平均睡眠分数
        avg_sleep_score = sum(d.get_sleep_score() for d in sleep_data) / total_days
        
        lines.append(f"【睡眠数据】共 {total_days} 天有记录")
        lines.append(f"  平均睡眠时长: {avg_duration:.1f} 小时/天")
        lines.append(f"  平均睡眠分数: {avg_sleep_score:.1f}/100")
        lines.append(f"  睡眠质量分布:")
        
        for quality, count in sorted(quality_counts.items()):
            percentage = (count / total_days) * 100
            lines.append(f"    - {quality}: {count} 天 ({percentage:.1f}%)")
        
        # 找出最佳和最差睡眠日
        if sleep_data:
            best_sleep = max(sleep_data, key=lambda x: x.get_sleep_score())
            worst_sleep = min(sleep_data, key=lambda x: x.get_sleep_score())
            
            lines.append(f"")
            lines.append(f"  最佳睡眠日: {best_sleep.date.strftime('%Y-%m-%d')} (分数: {best_sleep.get_sleep_score():.1f})")
            lines.append(f"  最差睡眠日: {worst_sleep.date.strftime('%Y-%m-%d')} (分数: {worst_sleep.get_sleep_score():.1f})")
        
        return lines
    
    def _generate_activity_summary(self, activity_data: List[ActivityData]) -> List[str]:
        """生成运动数据摘要"""
        lines = []
        
        if not activity_data:
            lines.append("【运动数据】暂无数据")
            return lines
        
        # 计算统计数据
        total_sessions = len(activity_data)
        
        # 按日期统计
        days_with_activity = set()
        total_duration = 0
        total_calories = 0
        total_steps = 0
        
        activity_type_counts = defaultdict(int)
        
        for activity in activity_data:
            days_with_activity.add(activity.date)
            total_duration += activity.duration_minutes
            total_calories += activity.calories_burned
            if activity.steps:
                total_steps += activity.steps
            activity_type_counts[activity.activity_type.value] += 1
        
        days_count = len(days_with_activity)
        avg_duration_per_day = total_duration / days_count if days_count > 0 else 0
        
        lines.append(f"【运动数据】共 {days_count} 天有记录，{total_sessions} 次运动")
        lines.append(f"  总运动时长: {total_duration} 分钟")
        lines.append(f"  平均每日运动时长: {avg_duration_per_day:.1f} 分钟")
        lines.append(f"  总消耗卡路里: {total_calories} kcal")
        
        if total_steps > 0:
            avg_steps_per_day = total_steps / days_count if days_count > 0 else 0
            lines.append(f"  总步数: {total_steps} 步")
            lines.append(f"  平均每日步数: {avg_steps_per_day:.0f} 步")
        
        lines.append(f"  运动类型分布:")
        for activity_type, count in sorted(activity_type_counts.items()):
            percentage = (count / total_sessions) * 100
            lines.append(f"    - {activity_type}: {count} 次 ({percentage:.1f}%)")
        
        return lines
    
    def _generate_heart_rate_summary(self, heart_rate_data: List[HeartRateData]) -> List[str]:
        """生成心率数据摘要"""
        lines = []
        
        if not heart_rate_data:
            lines.append("【心率数据】暂无数据")
            return lines
        
        # 计算统计数据
        total_days = len(heart_rate_data)
        
        avg_resting_hr = sum(d.resting_heart_rate for d in heart_rate_data) / total_days
        
        # 计算有平均心率数据的统计
        avg_hr_list = [d.average_heart_rate for d in heart_rate_data if d.average_heart_rate]
        avg_avg_hr = sum(avg_hr_list) / len(avg_hr_list) if avg_hr_list else None
        
        # 计算有HRV数据的统计
        hrv_list = [d.hrv_ms for d in heart_rate_data if d.hrv_ms]
        avg_hrv = sum(hrv_list) / len(hrv_list) if hrv_list else None
        
        # 计算平均心率分数
        avg_hr_score = sum(d.get_heart_rate_score() for d in heart_rate_data) / total_days
        
        lines.append(f"【心率数据】共 {total_days} 天有记录")
        lines.append(f"  平均静息心率: {avg_resting_hr:.1f} 次/分钟")
        lines.append(f"  平均心率分数: {avg_hr_score:.1f}/100")
        
        if avg_avg_hr:
            lines.append(f"  平均日常心率: {avg_avg_hr:.1f} 次/分钟")
        
        if avg_hrv:
            lines.append(f"  平均心率变异性(HRV): {avg_hrv:.1f} ms")
        
        # 分析静息心率趋势
        if len(heart_rate_data) >= 3:
            sorted_hr = sorted(heart_rate_data, key=lambda x: x.date)
            first_half = sorted_hr[:len(sorted_hr)//2]
            second_half = sorted_hr[len(sorted_hr)//2:]
            
            avg_first = sum(d.resting_heart_rate for d in first_half) / len(first_half)
            avg_second = sum(d.resting_heart_rate for d in second_half) / len(second_half)
            
            diff = avg_second - avg_first
            
            if diff < -2:
                lines.append(f"")
                lines.append(f"  趋势分析: 静息心率呈下降趋势 ({abs(diff):.1f} 次/分钟)，心血管健康可能在改善")
            elif diff > 2:
                lines.append(f"")
                lines.append(f"  趋势分析: 静息心率呈上升趋势 ({diff:.1f} 次/分钟)，建议关注")
            else:
                lines.append(f"")
                lines.append(f"  趋势分析: 静息心率相对稳定")
        
        return lines
    
    def _calculate_health_scores(
        self,
        sleep_data: List[SleepData],
        activity_data: List[ActivityData],
        heart_rate_data: List[HeartRateData]
    ) -> List[str]:
        """计算健康评分"""
        lines = []
        
        # 计算各维度分数
        sleep_score = 0.0
        if sleep_data:
            sleep_score = sum(d.get_sleep_score() for d in sleep_data) / len(sleep_data)
        
        activity_score = 0.0
        if activity_data:
            # 按日期聚合
            daily_scores = defaultdict(list)
            for activity in activity_data:
                daily_scores[activity.date].append(activity.get_activity_score())
            
            if daily_scores:
                avg_daily_scores = [max(scores) for scores in daily_scores.values()]
                activity_score = sum(avg_daily_scores) / len(avg_daily_scores)
        
        hr_score = 0.0
        if heart_rate_data:
            hr_score = sum(d.get_heart_rate_score() for d in heart_rate_data) / len(heart_rate_data)
        
        # 计算总分
        total_score = 0.0
        weights = []
        
        if sleep_score > 0:
            total_score += sleep_score * 0.35
            weights.append(0.35)
        if activity_score > 0:
            total_score += activity_score * 0.35
            weights.append(0.35)
        if hr_score > 0:
            total_score += hr_score * 0.30
            weights.append(0.30)
        
        if weights:
            total_score = total_score / sum(weights)
        
        # 生成评分描述
        lines.append(f"【整体健康评分】{total_score:.1f}/100")
        lines.append("")
        
        # 等级评价
        if total_score >= 90:
            grade = "优秀"
            description = "您的健康状况非常好！继续保持当前的生活方式。"
        elif total_score >= 75:
            grade = "良好"
            description = "您的健康状况良好，还有一些可以改进的空间。"
        elif total_score >= 60:
            grade = "一般"
            description = "您的健康状况一般，建议关注以下建议进行改善。"
        else:
            grade = "需要关注"
            description = "您的健康状况需要关注，建议认真阅读以下建议并采取行动。"
        
        lines.append(f"  评价等级: {grade}")
        lines.append(f"  总体评价: {description}")
        lines.append("")
        
        # 各维度详细评分
        lines.append("  各维度评分:")
        
        if sleep_score > 0:
            lines.append(f"    - 睡眠健康: {sleep_score:.1f}/100 (权重 35%)")
        else:
            lines.append(f"    - 睡眠健康: 暂无数据")
        
        if activity_score > 0:
            lines.append(f"    - 运动健康: {activity_score:.1f}/100 (权重 35%)")
        else:
            lines.append(f"    - 运动健康: 暂无数据")
        
        if hr_score > 0:
            lines.append(f"    - 心血管健康: {hr_score:.1f}/100 (权重 30%)")
        else:
            lines.append(f"    - 心血管健康: 暂无数据")
        
        return lines
    
    def _generate_correlation_analysis(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> List[str]:
        """生成相关性分析"""
        lines = []
        
        # 执行所有相关性分析
        all_results = self.analyzer.analyze_all_correlations(start_date, end_date)
        
        for analysis_name, result in all_results.items():
            lines.append(f"【{analysis_name}】")
            
            if result.get("status") == "success":
                sample_size = result.get("sample_size", 0)
                lines.append(f"  样本量: {sample_size} 天")
                
                # 显示所有相关性指标
                for key, value in result.items():
                    if key not in ["status", "message", "sample_size", "data_points"] and isinstance(value, (int, float)):
                        # 解释相关性
                        corr = value
                        if abs(corr) > 0.7:
                            strength = "强"
                        elif abs(corr) > 0.5:
                            strength = "中等"
                        elif abs(corr) > 0.3:
                            strength = "弱"
                        else:
                            strength = "几乎没有"
                        
                        direction = "正相关" if corr > 0 else "负相关"
                        
                        lines.append(f"  {key}: {corr:.3f} ({strength}{direction})")
                
                # 添加解释
                p_value = result.get("p_value")
                if p_value is not None:
                    if p_value < 0.05:
                        lines.append(f"  统计显著性: 显著 (P = {p_value:.4f})")
                    else:
                        lines.append(f"  统计显著性: 不显著 (P = {p_value:.4f})")
            else:
                lines.append(f"  分析失败: {result.get('message', '未知错误')}")
            
            lines.append("")
        
        return lines
    
    def _generate_insights(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> List[str]:
        """生成健康洞察"""
        lines = []
        
        # 获取洞察
        insights = self.analyzer.get_insights(start_date, end_date)
        
        if not insights:
            lines.append("  暂无足够数据生成健康洞察，建议继续收集更多数据。")
            return lines
        
        for i, insight in enumerate(insights, 1):
            # 根据类型添加标记
            type_marker = {
                "positive": "✨",
                "warning": "⚠️",
                "info": "ℹ️"
            }
            marker = type_marker.get(insight.get("type", "info"), "ℹ️")
            
            lines.append(f"{i}. {marker} {insight['title']}")
            lines.append(f"   {insight['message']}")
            lines.append(f"   💡 建议: {insight['recommendation']}")
            lines.append("")
        
        return lines
    
    def _generate_recommendations(
        self,
        sleep_data: List[SleepData],
        activity_data: List[ActivityData],
        heart_rate_data: List[HeartRateData],
        start_date: datetime,
        end_date: datetime
    ) -> List[str]:
        """生成个性化改善建议"""
        lines = []
        
        # 1. 睡眠建议
        sleep_recommendations = self._generate_sleep_recommendations(sleep_data)
        lines.extend(sleep_recommendations)
        lines.append("")
        
        # 2. 运动建议
        activity_recommendations = self._generate_activity_recommendations(activity_data)
        lines.extend(activity_recommendations)
        lines.append("")
        
        # 3. 心率/心血管建议
        hr_recommendations = self._generate_heart_rate_recommendations(heart_rate_data)
        lines.extend(hr_recommendations)
        lines.append("")
        
        # 4. 基于相关性的综合建议
        correlation_recommendations = self._generate_correlation_based_recommendations(
            start_date, end_date
        )
        lines.extend(correlation_recommendations)
        
        return lines
    
    def _generate_sleep_recommendations(self, sleep_data: List[SleepData]) -> List[str]:
        """生成睡眠相关建议"""
        lines = []
        lines.append("【睡眠改善建议】")
        
        if not sleep_data:
            lines.append("  暂无睡眠数据，建议开始记录您的睡眠情况。")
            return lines
        
        # 计算平均睡眠时长
        avg_duration = sum(d.duration_hours for d in sleep_data) / len(sleep_data)
        
        recommendations = []
        
        # 睡眠时长建议
        if avg_duration < 6:
            recommendations.append(
                f"您的平均睡眠时长为 {avg_duration:.1f} 小时，低于推荐的7-9小时。"
                f"建议提前15-30分钟上床，逐步增加睡眠时长。"
            )
        elif avg_duration > 10:
            recommendations.append(
                f"您的平均睡眠时长为 {avg_duration:.1f} 小时，略长于推荐的7-9小时。"
                f"如果白天感到困倦，建议咨询医生。"
            )
        else:
            recommendations.append(
                f"您的平均睡眠时长为 {avg_duration:.1f} 小时，处于推荐范围内。"
                f"继续保持规律的作息时间。"
            )
        
        # 睡眠质量建议
        quality_counts = defaultdict(int)
        for d in sleep_data:
            quality_counts[d.quality] += 1
        
        poor_count = quality_counts.get(SleepQuality.POOR, 0)
        fair_count = quality_counts.get(SleepQuality.FAIR, 0)
        total_count = len(sleep_data)
        
        if (poor_count + fair_count) / total_count > 0.3:
            recommendations.append(
                "您有超过30%的夜晚睡眠质量不佳。建议："
                "1) 保持规律的就寝和起床时间；"
                "2) 睡前1小时避免使用电子设备；"
                "3) 保持卧室安静、黑暗、凉爽；"
                "4) 避免睡前摄入咖啡因或大量液体。"
            )
        
        # 夜间醒来次数
        high_awakenings = [d for d in sleep_data if d.awakenings > 2]
        if high_awakenings:
            recommendations.append(
                f"您有 {len(high_awakenings)} 个夜晚夜间醒来超过2次。"
                f"建议减少睡前液体摄入，避免晚餐过饱，保持卧室温度适宜。"
            )
        
        for i, rec in enumerate(recommendations, 1):
            lines.append(f"  {i}. {rec}")
        
        return lines
    
    def _generate_activity_recommendations(self, activity_data: List[ActivityData]) -> List[str]:
        """生成运动相关建议"""
        lines = []
        lines.append("【运动改善建议】")
        
        if not activity_data:
            lines.append("  暂无运动数据。建议每周至少进行150分钟中等强度有氧运动。")
            return lines
        
        # 按日期统计
        daily_duration = defaultdict(int)
        for activity in activity_data:
            daily_duration[activity.date] += activity.duration_minutes
        
        total_days = len(daily_duration)
        avg_duration = sum(daily_duration.values()) / total_days if total_days > 0 else 0
        
        recommendations = []
        
        # 运动频率建议
        if total_days < 3:
            recommendations.append(
                f"本周您只有 {total_days} 天进行了运动。"
                f"建议每周至少运动3-5天，每次30分钟以上。"
            )
        
        # 运动时长建议
        if avg_duration < 30:
            recommendations.append(
                f"您每次运动的平均时长为 {avg_duration:.1f} 分钟。"
                f"建议每次运动至少30分钟，或分多次进行（每次至少10分钟）。"
            )
        else:
            recommendations.append(
                f"您每次运动的平均时长为 {avg_duration:.1f} 分钟，达到推荐标准。"
                f"继续保持！"
            )
        
        # 运动多样性建议
        activity_types = set(a.activity_type for a in activity_data)
        if len(activity_types) < 2:
            recommendations.append(
                f"您的运动类型相对单一（主要是{list(activity_types)[0].value}）。"
                f"建议尝试多种运动类型，如结合有氧运动、力量训练和柔韧性训练。"
            )
        
        # 步数建议（如果有数据）
        total_steps = sum(a.steps or 0 for a in activity_data)
        if total_steps > 0:
            avg_daily_steps = total_steps / total_days if total_days > 0 else 0
            
            if avg_daily_steps < 5000:
                recommendations.append(
                    f"您的平均每日步数为 {avg_daily_steps:.0f} 步。"
                    f"建议每天至少走5000步，目标是10000步。"
                    f"可以尝试：步行上下班、午休散步、少乘电梯多走楼梯。"
                )
            elif avg_daily_steps < 10000:
                recommendations.append(
                    f"您的平均每日步数为 {avg_daily_steps:.0f} 步。"
                    f"表现不错！再增加一些步数就能达到每日10000步的目标。"
                )
            else:
                recommendations.append(
                    f"您的平均每日步数为 {avg_daily_steps:.0f} 步。"
                    f"非常优秀！继续保持积极的生活方式。"
                )
        
        for i, rec in enumerate(recommendations, 1):
            lines.append(f"  {i}. {rec}")
        
        return lines
    
    def _generate_heart_rate_recommendations(self, heart_rate_data: List[HeartRateData]) -> List[str]:
        """生成心率/心血管相关建议"""
        lines = []
        lines.append("【心血管健康建议】")
        
        if not heart_rate_data:
            lines.append("  暂无心率数据。建议定期监测静息心率，了解心血管健康状况。")
            return lines
        
        # 计算平均静息心率
        avg_resting_hr = sum(d.resting_heart_rate for d in heart_rate_data) / len(heart_rate_data)
        
        recommendations = []
        
        # 静息心率建议
        if avg_resting_hr < 50:
            recommendations.append(
                f"您的平均静息心率为 {avg_resting_hr:.1f} 次/分钟，偏低。"
                f"如果您是运动员，这可能是正常的。"
                f"如果不是，建议咨询医生，排除心动过缓的可能。"
            )
        elif avg_resting_hr > 80:
            recommendations.append(
                f"您的平均静息心率为 {avg_resting_hr:.1f} 次/分钟，偏高。"
                f"建议：1) 增加规律有氧运动；2) 学会放松技巧，减轻压力；"
                f"3) 减少咖啡因摄入；4) 保证充足睡眠。"
                f"如果持续偏高，建议咨询医生。"
            )
        else:
            recommendations.append(
                f"您的平均静息心率为 {avg_resting_hr:.1f} 次/分钟，处于正常范围内（60-80）。"
                f"继续保持健康的生活方式！"
            )
        
        # HRV建议（如果有数据）
        hrv_list = [d.hrv_ms for d in heart_rate_data if d.hrv_ms]
        if hrv_list:
            avg_hrv = sum(hrv_list) / len(hrv_list)
            
            if avg_hrv < 30:
                recommendations.append(
                    f"您的平均心率变异性(HRV)为 {avg_hrv:.1f} ms，偏低。"
                    f"低HRV可能与压力、疲劳或健康状况有关。"
                    f"建议：1) 练习深呼吸或冥想；2) 保证充足睡眠；"
                    f"3) 适度运动；4) 减少压力源。"
                )
            elif avg_hrv < 50:
                recommendations.append(
                    f"您的平均心率变异性(HRV)为 {avg_hrv:.1f} ms，处于正常范围。"
                    f"继续保持良好的生活习惯，可以尝试一些放松技巧来进一步提高HRV。"
                )
            else:
                recommendations.append(
                    f"您的平均心率变异性(HRV)为 {avg_hrv:.1f} ms，非常好！"
                    f"高HRV表明您的自主神经系统功能良好，继续保持！"
                )
        
        for i, rec in enumerate(recommendations, 1):
            lines.append(f"  {i}. {rec}")
        
        return lines
    
    def _generate_correlation_based_recommendations(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[str]:
        """基于相关性分析生成综合建议"""
        lines = []
        lines.append("【基于数据模式的个性化建议】")
        
        # 分析睡眠与心率的关系
        sleep_hr_result = self.analyzer.analyze_sleep_vs_next_day_resting_hr(start_date, end_date)
        
        recommendations = []
        
        if sleep_hr_result.get("status") == "success":
            corr = sleep_hr_result.get("correlation", 0)
            
            if corr < -0.3:
                recommendations.append(
                    "您的数据显示睡眠时长与次日静息心率呈负相关。"
                    "这意味着充足的睡眠对您的心血管健康特别有益。"
                    "建议优先保证每晚7-9小时的优质睡眠。"
                )
            elif corr > 0.3:
                recommendations.append(
                    "您的数据显示睡眠时长增加与次日静息心率升高相关。"
                    "这可能表明睡眠质量不佳或存在其他因素。"
                    "建议关注睡眠质量而非单纯时长，考虑进行睡眠监测。"
                )
        
        # 分析运动与睡眠质量的关系
        sleep_quality_result = self.analyzer.analyze_sleep_quality_vs_activity(start_date, end_date)
        
        if sleep_quality_result.get("status") == "success":
            corr = sleep_quality_result.get("duration_vs_sleep_quality", 0)
            
            if corr > 0.3:
                recommendations.append(
                    "您的数据显示运动时长与睡眠质量呈正相关。"
                    "运动对您的睡眠有显著改善作用！"
                    "建议保持规律运动，尤其是在下午或傍晚进行。"
                )
            elif corr < -0.3:
                recommendations.append(
                    "您的数据显示运动时长增加与睡眠质量下降相关。"
                    "这可能是由于运动时间过晚或强度过大。"
                    "建议避免在睡前3小时内进行高强度运动，"
                    "可尝试将运动时间调整到早晨或下午。"
                )
        
        if not recommendations:
            lines.append("  暂无显著的数据模式可生成个性化建议。")
            lines.append("  建议继续收集更多数据，以便进行更深入的分析。")
        else:
            for i, rec in enumerate(recommendations, 1):
                lines.append(f"  {i}. {rec}")
        
        return lines
    
    def _generate_weekly_goals(
        self,
        sleep_data: List[SleepData],
        activity_data: List[ActivityData],
        heart_rate_data: List[HeartRateData]
    ) -> List[str]:
        """生成下周目标建议"""
        lines = []
        
        goals = []
        
        # 睡眠目标
        if sleep_data:
            avg_duration = sum(d.duration_hours for d in sleep_data) / len(sleep_data)
            
            if avg_duration < 7:
                goals.append({
                    "category": "睡眠",
                    "goal": f"将平均睡眠时长从 {avg_duration:.1f} 小时提高到 7 小时",
                    "action": "每天提前15-30分钟上床，建立睡前放松仪式"
                })
            else:
                goals.append({
                    "category": "睡眠",
                    "goal": "保持规律的睡眠作息",
                    "action": "每天同一时间上床和起床，包括周末"
                })
        
        # 运动目标
        if activity_data:
            # 按日期统计
            daily_duration = defaultdict(int)
            for activity in activity_data:
                daily_duration[activity.date] += activity.duration_minutes
            
            active_days = len(daily_duration)
            avg_duration = sum(daily_duration.values()) / active_days if active_days > 0 else 0
            
            if active_days < 5:
                goals.append({
                    "category": "运动",
                    "goal": f"将运动天数从 {active_days} 天增加到 5 天",
                    "action": "每天安排30分钟运动时间，可以是步行、骑车或其他喜欢的活动"
                })
            elif avg_duration < 30:
                goals.append({
                    "category": "运动",
                    "goal": f"将每次运动时长从 {avg_duration:.0f} 分钟增加到 30 分钟",
                    "action": "每次运动增加5-10分钟，循序渐进"
                })
            else:
                goals.append({
                    "category": "运动",
                    "goal": "尝试新的运动类型",
                    "action": "本周尝试一种新的运动，如游泳、瑜伽或力量训练"
                })
        else:
            goals.append({
                "category": "运动",
                "goal": "开始运动计划",
                "action": "本周至少运动3天，每次20-30分钟，从步行开始"
            })
        
        # 心率目标
        if heart_rate_data:
            avg_resting_hr = sum(d.resting_heart_rate for d in heart_rate_data) / len(heart_rate_data)
            
            if avg_resting_hr > 75:
                goals.append({
                    "category": "心血管健康",
                    "goal": f"将静息心率从 {avg_resting_hr:.0f} 次/分钟降低到 70 次/分钟以下",
                    "action": "增加有氧运动，练习深呼吸，保证充足睡眠"
                })
            else:
                goals.append({
                    "category": "心血管健康",
                    "goal": "维持心血管健康",
                    "action": "继续保持规律运动和健康饮食，定期监测心率"
                })
        
        # 输出目标
        for i, goal in enumerate(goals, 1):
            lines.append(f"{i}. 【{goal['category']}】{goal['goal']}")
            lines.append(f"   📋 行动计划: {goal['action']}")
            lines.append("")
        
        # 添加通用建议
        lines.append("💡 小贴士:")
        lines.append("   - 设置提醒，帮助您坚持目标")
        lines.append("   - 记录每天的进展，追踪目标完成情况")
        lines.append("   - 如果目标太难，可以适当调整，循序渐进")
        lines.append("   - 庆祝每一个小成就，保持动力！")
        
        return lines
    
    def save_report(self, report: str, output_path: str) -> bool:
        """
        保存报告到文件
        
        Args:
            report: 报告文本
            output_path: 输出文件路径
        
        Returns:
            是否保存成功
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(report)
            return True
        except Exception as e:
            print(f"保存报告失败: {e}")
            return False
