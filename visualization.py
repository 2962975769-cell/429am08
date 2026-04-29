#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可视化模块 - 实现图表生成和数据可视化
"""

from datetime import date
from typing import List, Dict, Any, Optional
from collections import defaultdict

try:
    import matplotlib
    matplotlib.use('Agg')  # 使用非交互式后端
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False
    print("警告: 未安装 matplotlib，图表功能将不可用")

try:
    import seaborn as sns
    HAS_SEABORN = True
except ImportError:
    HAS_SEABORN = False

from models import (
    SleepData, ActivityData, HeartRateData, 
    SleepQuality, ActivityType
)


class ChartGenerator:
    """图表生成器类"""
    
    def __init__(self):
        """初始化图表生成器"""
        if HAS_MATPLOTLIB:
            # 设置中文字体支持
            plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
            plt.rcParams['axes.unicode_minus'] = False
            
            if HAS_SEABORN:
                sns.set_style("whitegrid")
    
    def plot_sleep_trend(
        self, 
        sleep_data: List[SleepData], 
        output_path: str,
        title: str = "睡眠数据趋势"
    ) -> bool:
        """
        绘制睡眠数据趋势图
        
        Args:
            sleep_data: 睡眠数据列表
            output_path: 输出文件路径
            title: 图表标题
        
        Returns:
            是否成功生成图表
        """
        if not HAS_MATPLOTLIB:
            print("错误: matplotlib 未安装，无法生成图表")
            return False
        
        if not sleep_data:
            print("错误: 没有睡眠数据可绘制")
            return False
        
        try:
            # 按日期排序
            sorted_data = sorted(sleep_data, key=lambda x: x.date)
            
            dates = [d.date for d in sorted_data]
            durations = [d.duration_hours for d in sorted_data]
            
            # 睡眠质量到数值的映射
            quality_mapping = {
                SleepQuality.POOR: 1,
                SleepQuality.FAIR: 2,
                SleepQuality.GOOD: 3,
                SleepQuality.EXCELLENT: 4
            }
            qualities = [quality_mapping.get(d.quality, 2) for d in sorted_data]
            
            # 创建图表
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
            fig.suptitle(title, fontsize=14, fontweight='bold')
            
            # 第一子图：睡眠时长趋势
            ax1.plot(dates, durations, marker='o', linewidth=2, color='#2E86AB', markersize=6)
            ax1.axhline(y=7, color='r', linestyle='--', alpha=0.7, label='推荐最低时长 (7小时)')
            ax1.axhline(y=9, color='g', linestyle='--', alpha=0.7, label='推荐最高时长 (9小时)')
            ax1.fill_between(dates, 7, 9, alpha=0.1, color='green')
            
            ax1.set_ylabel('睡眠时长 (小时)')
            ax1.set_title('睡眠时长趋势')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            
            # 设置日期格式
            ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)
            
            # 第二子图：睡眠质量趋势
            quality_colors = []
            for q in qualities:
                if q == 1:
                    quality_colors.append('#E74C3C')  # 红色 - 差
                elif q == 2:
                    quality_colors.append('#F39C12')  # 橙色 - 一般
                elif q == 3:
                    quality_colors.append('#27AE60')  # 绿色 - 良好
                else:
                    quality_colors.append('#2ECC71')  # 深绿 - 优秀
            
            ax2.bar(dates, qualities, color=quality_colors, alpha=0.7)
            ax2.set_ylabel('睡眠质量')
            ax2.set_title('睡眠质量趋势')
            ax2.set_ylim(0.5, 4.5)
            ax2.set_yticks([1, 2, 3, 4])
            ax2.set_yticklabels(['差', '一般', '良好', '优秀'])
            ax2.grid(True, alpha=0.3, axis='y')
            
            # 设置日期格式
            ax2.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45)
            
            # 调整布局
            plt.tight_layout()
            
            # 保存图表
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return True
            
        except Exception as e:
            print(f"生成睡眠趋势图失败: {e}")
            return False
    
    def plot_heart_rate_trend(
        self, 
        heart_rate_data: List[HeartRateData], 
        output_path: str,
        title: str = "心率数据趋势"
    ) -> bool:
        """
        绘制心率数据趋势图
        
        Args:
            heart_rate_data: 心率数据列表
            output_path: 输出文件路径
            title: 图表标题
        
        Returns:
            是否成功生成图表
        """
        if not HAS_MATPLOTLIB:
            print("错误: matplotlib 未安装，无法生成图表")
            return False
        
        if not heart_rate_data:
            print("错误: 没有心率数据可绘制")
            return False
        
        try:
            # 按日期排序
            sorted_data = sorted(heart_rate_data, key=lambda x: x.date)
            
            dates = [d.date for d in sorted_data]
            resting_hrs = [d.resting_heart_rate for d in sorted_data]
            avg_hrs = [d.average_heart_rate if d.average_heart_rate else d.resting_heart_rate for d in sorted_data]
            max_hrs = [d.max_heart_rate if d.max_heart_rate else d.resting_heart_rate + 30 for d in sorted_data]
            
            # 创建图表
            fig, ax = plt.subplots(figsize=(12, 6))
            fig.suptitle(title, fontsize=14, fontweight='bold')
            
            # 绘制各类心率
            ax.plot(dates, resting_hrs, marker='o', linewidth=2, color='#27AE60', label='静息心率', markersize=6)
            ax.plot(dates, avg_hrs, marker='s', linewidth=2, color='#3498DB', label='平均心率', markersize=5, alpha=0.7)
            ax.plot(dates, max_hrs, marker='^', linewidth=2, color='#E74C3C', label='最高心率', markersize=5, alpha=0.7)
            
            # 添加正常静息心率范围
            ax.axhspan(60, 100, alpha=0.1, color='green', label='正常静息心率范围')
            
            ax.set_ylabel('心率 (次/分钟)')
            ax.set_xlabel('日期')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            # 设置日期格式
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
            
            # 如果有HRV数据，绘制第二个图表
            has_hrv = any(d.hrv_ms is not None for d in sorted_data)
            
            if has_hrv:
                fig2, ax2 = plt.subplots(figsize=(12, 4))
                hrv_values = [d.hrv_ms if d.hrv_ms else 0 for d in sorted_data]
                
                ax2.bar(dates, hrv_values, color='#9B59B6', alpha=0.7)
                ax2.set_ylabel('HRV (毫秒)')
                ax2.set_xlabel('日期')
                ax2.set_title('心率变异性 (HRV) 趋势')
                ax2.grid(True, alpha=0.3, axis='y')
                
                ax2.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
                plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45)
                
                # 保存HRV图表
                hrv_path = output_path.replace('.png', '_hrv.png')
                plt.tight_layout()
                plt.savefig(hrv_path, dpi=150, bbox_inches='tight')
                plt.close(fig2)
            
            # 调整布局并保存主图表
            plt.tight_layout()
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close(fig)
            
            return True
            
        except Exception as e:
            print(f"生成心率趋势图失败: {e}")
            return False
    
    def plot_activity_stats(
        self, 
        activity_data: List[ActivityData], 
        output_path: str,
        title: str = "运动数据统计"
    ) -> bool:
        """
        绘制运动数据统计图表
        
        Args:
            activity_data: 运动数据列表
            output_path: 输出文件路径
            title: 图表标题
        
        Returns:
            是否成功生成图表
        """
        if not HAS_MATPLOTLIB:
            print("错误: matplotlib 未安装，无法生成图表")
            return False
        
        if not activity_data:
            print("错误: 没有运动数据可绘制")
            return False
        
        try:
            # 按日期聚合数据
            daily_duration = defaultdict(int)
            daily_calories = defaultdict(int)
            daily_steps = defaultdict(int)
            activity_type_counts = defaultdict(int)
            
            for activity in activity_data:
                daily_duration[activity.date] += activity.duration_minutes
                daily_calories[activity.date] += activity.calories_burned
                if activity.steps:
                    daily_steps[activity.date] += activity.steps
                activity_type_counts[activity.activity_type.value] += 1
            
            # 创建图表
            fig, axes = plt.subplots(2, 2, figsize=(14, 10))
            fig.suptitle(title, fontsize=14, fontweight='bold')
            
            # 子图1：每日运动时长
            dates1 = sorted(daily_duration.keys())
            durations = [daily_duration[d] for d in dates1]
            
            ax1 = axes[0, 0]
            ax1.bar(dates1, durations, color='#3498DB', alpha=0.7)
            ax1.axhline(y=30, color='r', linestyle='--', alpha=0.7, label='推荐每日30分钟')
            ax1.set_ylabel('时长 (分钟)')
            ax1.set_title('每日运动时长')
            ax1.legend()
            ax1.grid(True, alpha=0.3, axis='y')
            ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)
            
            # 子图2：每日消耗卡路里
            dates2 = sorted(daily_calories.keys())
            calories = [daily_calories[d] for d in dates2]
            
            ax2 = axes[0, 1]
            ax2.bar(dates2, calories, color='#E74C3C', alpha=0.7)
            ax2.set_ylabel('卡路里')
            ax2.set_title('每日消耗卡路里')
            ax2.grid(True, alpha=0.3, axis='y')
            ax2.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45)
            
            # 子图3：每日步数（如果有数据）
            ax3 = axes[1, 0]
            if daily_steps:
                dates3 = sorted(daily_steps.keys())
                steps = [daily_steps[d] for d in dates3]
                
                ax3.bar(dates3, steps, color='#27AE60', alpha=0.7)
                ax3.axhline(y=10000, color='r', linestyle='--', alpha=0.7, label='推荐每日10000步')
                ax3.set_ylabel('步数')
                ax3.set_title('每日步数')
                ax3.legend()
                ax3.grid(True, alpha=0.3, axis='y')
                ax3.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
                plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45)
            else:
                ax3.text(0.5, 0.5, '暂无步数数据', ha='center', va='center', transform=ax3.transAxes, fontsize=12)
                ax3.set_title('每日步数')
            
            # 子图4：运动类型分布
            ax4 = axes[1, 1]
            if activity_type_counts:
                types = list(activity_type_counts.keys())
                counts = list(activity_type_counts.values())
                colors = plt.cm.Set3(range(len(types)))
                
                wedges, texts, autotexts = ax4.pie(
                    counts, labels=types, colors=colors, autopct='%1.1f%%',
                    startangle=90
                )
                ax4.set_title('运动类型分布')
                ax4.axis('equal')  # 保证饼图是圆形
            else:
                ax4.text(0.5, 0.5, '暂无运动类型数据', ha='center', va='center', transform=ax4.transAxes, fontsize=12)
                ax4.set_title('运动类型分布')
            
            # 调整布局
            plt.tight_layout()
            
            # 保存图表
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return True
            
        except Exception as e:
            print(f"生成运动统计图失败: {e}")
            return False
    
    def plot_correlation(
        self, 
        data_points: List[Dict[str, Any]],
        x_label: str,
        y_label: str,
        output_path: str,
        title: str = "相关性分析"
    ) -> bool:
        """
        绘制相关性散点图
        
        Args:
            data_points: 数据点列表，每个点包含x和y值
            x_label: X轴标签
            y_label: Y轴标签
            output_path: 输出文件路径
            title: 图表标题
        
        Returns:
            是否成功生成图表
        """
        if not HAS_MATPLOTLIB:
            print("错误: matplotlib 未安装，无法生成图表")
            return False
        
        if not data_points or len(data_points) < 3:
            print("错误: 数据点不足，无法绘制相关性图")
            return False
        
        try:
            # 提取数据
            x_values = []
            y_values = []
            
            for point in data_points:
                # 根据数据点的键提取值
                if "sleep_duration" in point and "resting_hr" in point:
                    x_values.append(point["sleep_duration"])
                    y_values.append(point["resting_hr"])
                elif "activity_duration" in point and "average_hr" in point:
                    x_values.append(point["activity_duration"])
                    y_values.append(point["average_hr"])
                else:
                    # 尝试获取前两个数值
                    values = [v for v in point.values() if isinstance(v, (int, float))]
                    if len(values) >= 2:
                        x_values.append(values[0])
                        y_values.append(values[1])
            
            if len(x_values) < 3:
                print("错误: 无法提取足够的数据点")
                return False
            
            # 创建图表
            fig, ax = plt.subplots(figsize=(10, 6))
            fig.suptitle(title, fontsize=14, fontweight='bold')
            
            # 绘制散点图
            ax.scatter(x_values, y_values, color='#2E86AB', alpha=0.7, s=60, edgecolors='black')
            
            # 如果有seaborn，添加回归线
            if HAS_SEABORN:
                import pandas as pd
                df = pd.DataFrame({'x': x_values, 'y': y_values})
                sns.regplot(x='x', y='y', data=df, ax=ax, scatter=False, color='red', ci=95)
            
            ax.set_xlabel(x_label, fontsize=12)
            ax.set_ylabel(y_label, fontsize=12)
            ax.grid(True, alpha=0.3)
            
            # 调整布局
            plt.tight_layout()
            
            # 保存图表
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return True
            
        except Exception as e:
            print(f"生成相关性图失败: {e}")
            return False
    
    def plot_weekly_summary(
        self, 
        sleep_data: List[SleepData],
        activity_data: List[ActivityData],
        heart_rate_data: List[HeartRateData],
        output_path: str,
        title: str = "周健康数据汇总"
    ) -> bool:
        """
        绘制周健康数据汇总图表
        
        Args:
            sleep_data: 睡眠数据列表
            activity_data: 运动数据列表
            heart_rate_data: 心率数据列表
            output_path: 输出文件路径
            title: 图表标题
        
        Returns:
            是否成功生成图表
        """
        if not HAS_MATPLOTLIB:
            print("错误: matplotlib 未安装，无法生成图表")
            return False
        
        try:
            # 创建3x1的子图布局
            fig, axes = plt.subplots(3, 1, figsize=(12, 12))
            fig.suptitle(title, fontsize=14, fontweight='bold')
            
            # 子图1：睡眠数据
            if sleep_data:
                sorted_sleep = sorted(sleep_data, key=lambda x: x.date)
                dates = [d.date for d in sorted_sleep]
                durations = [d.duration_hours for d in sorted_sleep]
                
                ax1 = axes[0]
                ax1.plot(dates, durations, marker='o', linewidth=2, color='#2E86AB', markersize=6)
                ax1.axhspan(7, 9, alpha=0.1, color='green', label='推荐睡眠时长')
                ax1.set_ylabel('睡眠时长 (小时)')
                ax1.set_title('本周睡眠情况')
                ax1.legend()
                ax1.grid(True, alpha=0.3)
                ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            else:
                axes[0].text(0.5, 0.5, '暂无睡眠数据', ha='center', va='center', transform=axes[0].transAxes)
                axes[0].set_title('本周睡眠情况')
            
            # 子图2：运动数据
            if activity_data:
                # 按日期聚合
                daily_duration = defaultdict(int)
                for activity in activity_data:
                    daily_duration[activity.date] += activity.duration_minutes
                
                dates = sorted(daily_duration.keys())
                durations = [daily_duration[d] for d in dates]
                
                ax2 = axes[1]
                ax2.bar(dates, durations, color='#3498DB', alpha=0.7)
                ax2.axhline(y=30, color='r', linestyle='--', alpha=0.7, label='每日推荐30分钟')
                ax2.set_ylabel('运动时长 (分钟)')
                ax2.set_title('本周运动情况')
                ax2.legend()
                ax2.grid(True, alpha=0.3, axis='y')
                ax2.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            else:
                axes[1].text(0.5, 0.5, '暂无运动数据', ha='center', va='center', transform=axes[1].transAxes)
                axes[1].set_title('本周运动情况')
            
            # 子图3：心率数据
            if heart_rate_data:
                sorted_hr = sorted(heart_rate_data, key=lambda x: x.date)
                dates = [d.date for d in sorted_hr]
                resting_hrs = [d.resting_heart_rate for d in sorted_hr]
                
                ax3 = axes[2]
                ax3.plot(dates, resting_hrs, marker='o', linewidth=2, color='#27AE60', markersize=6)
                ax3.axhspan(60, 100, alpha=0.1, color='green', label='正常范围')
                ax3.set_ylabel('静息心率 (次/分)')
                ax3.set_title('本周心率情况')
                ax3.legend()
                ax3.grid(True, alpha=0.3)
                ax3.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            else:
                axes[2].text(0.5, 0.5, '暂无心率数据', ha='center', va='center', transform=axes[2].transAxes)
                axes[2].set_title('本周心率情况')
            
            # 调整布局
            plt.tight_layout()
            
            # 保存图表
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return True
            
        except Exception as e:
            print(f"生成周汇总图失败: {e}")
            return False
