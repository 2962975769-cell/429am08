#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图表渲染模块 - 集成 Matplotlib 实现可视化
"""

from typing import List, Tuple, Optional, Dict, Any, Union
from dataclasses import dataclass
from datetime import date, datetime
import io
import base64

# 尝试导入 matplotlib
try:
    import matplotlib
    matplotlib.use('Agg')  # 使用非交互式后端
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.figure import Figure
    from matplotlib.axes import Axes
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False
    print("提示: 未安装 matplotlib，将无法生成图表。推荐运行: pip install matplotlib")

# 尝试导入 numpy
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

from core.exceptions import (
    InsufficientDataException,
    AnalysisException,
    DependencyMissingException
)


# 自定义颜色主题
class ColorTheme:
    """颜色主题"""
    
    # 主色调
    PRIMARY = '#1f77b4'      # 蓝色
    SECONDARY = '#ff7f0e'    # 橙色
    SUCCESS = '#2ca02c'      # 绿色
    WARNING = '#d62728'      # 红色
    INFO = '#9467bd'         # 紫色
    
    # 睡眠相关颜色
    SLEEP_GOOD = '#2ecc71'
    SLEEP_FAIR = '#f39c12'
    SLEEP_POOR = '#e74c3c'
    
    # 中性色
    NEUTRAL_1 = '#7f7f7f'
    NEUTRAL_2 = '#bcbd22'
    NEUTRAL_3 = '#17becf'
    
    # 渐变色
    @staticmethod
    def get_gradient(n: int, start: str = '#2ecc71', end: str = '#e74c3c') -> List[str]:
        """生成渐变色列表"""
        if not HAS_MATPLOTLIB:
            return ['#1f77b4'] * n
        
        from matplotlib.colors import LinearSegmentedColormap
        
        cmap = LinearSegmentedColormap.from_list('custom', [start, end], N=n)
        return [matplotlib.colors.rgb2hex(cmap(i)) for i in range(n)]


@dataclass
class ChartResult:
    """图表渲染结果"""
    success: bool
    base64_image: Optional[str] = None
    file_path: Optional[str] = None
    error_message: Optional[str] = None
    figure: Optional[Any] = None  # matplotlib Figure 对象
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "success": self.success,
            "has_image": self.base64_image is not None,
            "file_path": self.file_path,
            "error_message": self.error_message
        }


class ChartRenderer:
    """
    图表渲染器基类
    封装 Matplotlib 的通用功能
    """
    
    # 中文字体配置
    FONT_CONFIG = {
        'family': ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'sans-serif'],
        'size': 10
    }
    
    # DPI设置
    DEFAULT_DPI = 100
    DEFAULT_SIZE = (12, 8)  # 宽高（英寸）
    
    def __init__(self, style: str = 'bmh'):
        """
        初始化图表渲染器
        
        Args:
            style: matplotlib 样式名称
        """
        if not HAS_MATPLOTLIB:
            raise DependencyMissingException(
                dependency="matplotlib",
                package_name="matplotlib",
                message="需要安装 matplotlib 才能使用图表渲染功能"
            )
        
        self.style = style
        self._setup_style()
    
    def _setup_style(self):
        """设置 matplotlib 样式"""
        try:
            plt.style.use(self.style)
        except Exception:
            pass  # 样式不存在，使用默认
        
        # 设置中文字体
        plt.rcParams['font.family'] = self.FONT_CONFIG['family']
        plt.rcParams['font.size'] = self.FONT_CONFIG['size']
        plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
    
    def create_figure(
        self,
        figsize: Optional[Tuple[float, float]] = None,
        dpi: Optional[int] = None
    ) -> Tuple[Figure, Axes]:
        """
        创建图表和坐标轴
        
        Args:
            figsize: 图表尺寸 (宽, 高)
            dpi: DPI
            
        Returns:
            (Figure, Axes)
        """
        if figsize is None:
            figsize = self.DEFAULT_SIZE
        if dpi is None:
            dpi = self.DEFAULT_DPI
        
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        return fig, ax
    
    def save_figure(
        self,
        fig: Figure,
        file_path: Optional[str] = None,
        format: str = 'png',
        bbox_inches: str = 'tight',
        pad_inches: float = 0.2
    ) -> ChartResult:
        """
        保存图表
        
        Args:
            fig: matplotlib Figure 对象
            file_path: 文件路径（可选）
            format: 格式 ('png', 'svg', 'pdf' 等)
            bbox_inches: 边界框
            pad_inches: 内边距
            
        Returns:
            ChartResult
        """
        try:
            # 如果提供了文件路径，保存到文件
            if file_path:
                fig.savefig(
                    file_path,
                    format=format,
                    dpi=self.DEFAULT_DPI,
                    bbox_inches=bbox_inches,
                    pad_inches=pad_inches
                )
            
            # 始终生成 base64 编码
            buffer = io.BytesIO()
            fig.savefig(
                buffer,
                format=format,
                dpi=self.DEFAULT_DPI,
                bbox_inches=bbox_inches,
                pad_inches=pad_inches
            )
            buffer.seek(0)
            base64_image = base64.b64encode(buffer.getvalue()).decode('utf-8')
            
            plt.close(fig)
            
            return ChartResult(
                success=True,
                base64_image=base64_image,
                file_path=file_path,
                figure=None
            )
            
        except Exception as e:
            plt.close(fig)
            return ChartResult(
                success=False,
                error_message=str(e)
            )
    
    def close_figure(self, fig: Figure):
        """关闭图表，释放资源"""
        try:
            plt.close(fig)
        except Exception:
            pass


class SleepChart(ChartRenderer):
    """
    睡眠数据图表
    """
    
    def render_trend(
        self,
        dates: List[date],
        durations: List[float],
        qualities: Optional[List[str]] = None,
        title: str = "睡眠趋势",
        file_path: Optional[str] = None
    ) -> ChartResult:
        """
        渲染睡眠趋势图
        
        Args:
            dates: 日期列表
            durations: 睡眠时长列表（小时）
            qualities: 睡眠质量列表（可选）
            title: 图表标题
            file_path: 文件路径（可选）
            
        Returns:
            ChartResult
        """
        if len(dates) != len(durations):
            raise AnalysisException(
                message="日期列表和睡眠时长列表长度不匹配",
                analysis_type="sleep_chart"
            )
        
        if len(dates) < 2:
            raise InsufficientDataException(
                required=2,
                available=len(dates),
                message="睡眠趋势图需要至少2个数据点"
            )
        
        # 过滤 None 值
        valid_data = [(d, du) for d, du in zip(dates, durations) if d is not None and du is not None]
        if not valid_data:
            raise InsufficientDataException(
                required=2,
                available=0,
                message="没有有效的睡眠数据"
            )
        
        dates_valid = [d for d, du in valid_data]
        durations_valid = [du for d, du in valid_data]
        
        if len(dates_valid) < 2:
            raise InsufficientDataException(
                required=2,
                available=len(dates_valid),
                message="有效数据点不足，睡眠趋势图需要至少2个数据点"
            )
        
        # 创建图表
        fig, ax = self.create_figure(figsize=(14, 8))
        
        # 绘制柱状图
        bars = ax.bar(dates_valid, durations_valid, color=ColorTheme.PRIMARY, alpha=0.7)
        
        # 根据睡眠质量设置颜色（如果提供）
        if qualities and len(qualities) == len(durations):
            for i, bar in enumerate(bars):
                if i < len(qualities):
                    quality = qualities[i]
                    if quality in ['良好', '优秀', 'GOOD', 'EXCELLENT']:
                        bar.set_color(ColorTheme.SLEEP_GOOD)
                    elif quality in ['一般', 'FAIR']:
                        bar.set_color(ColorTheme.SLEEP_FAIR)
                    elif quality in ['差', 'POOR']:
                        bar.set_color(ColorTheme.SLEEP_POOR)
        
        # 添加参考线
        ax.axhline(y=7, color=ColorTheme.SUCCESS, linestyle='--', 
                   alpha=0.6, linewidth=1.5, label='推荐下限 (7小时)')
        ax.axhline(y=9, color=ColorTheme.SUCCESS, linestyle='--', 
                   alpha=0.6, linewidth=1.5, label='推荐上限 (9小时)')
        
        # 添加平均线
        avg_duration = sum(durations_valid) / len(durations_valid)
        ax.axhline(y=avg_duration, color=ColorTheme.WARNING, linestyle='-', 
                   alpha=0.8, linewidth=2, label=f'平均值 ({avg_duration:.1f}小时)')
        
        # 设置标题和标签
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('日期', fontsize=12, labelpad=10)
        ax.set_ylabel('睡眠时长 (小时)', fontsize=12, labelpad=10)
        
        # 设置 Y 轴范围
        ax.set_ylim(bottom=0, top=max(max(durations_valid) * 1.1, 12))
        
        # 设置 X 轴日期格式
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, len(dates_valid) // 10)))
        fig.autofmt_xdate()  # 自动旋转日期标签
        
        # 添加网格
        ax.grid(True, linestyle='--', alpha=0.3)
        
        # 添加图例
        ax.legend(loc='upper right')
        
        # 添加数据标签
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.annotate(
                    f'{height:.1f}h',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),  # 3 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom',
                    fontsize=8, alpha=0.7
                )
        
        # 保存图表
        return self.save_figure(fig, file_path)
    
    def render_quality_distribution(
        self,
        qualities: List[str],
        title: str = "睡眠质量分布",
        file_path: Optional[str] = None
    ) -> ChartResult:
        """
        渲染睡眠质量分布图（饼图）
        
        Args:
            qualities: 睡眠质量列表
            title: 图表标题
            file_path: 文件路径（可选）
            
        Returns:
            ChartResult
        """
        if not qualities:
            raise InsufficientDataException(
                required=1,
                available=0,
                message="睡眠质量分布图需要至少1个数据点"
            )
        
        # 统计各质量等级的数量
        quality_counts: Dict[str, int] = {}
        for q in qualities:
            if q is None:
                continue
            # 标准化质量名称
            if q in ['优秀', 'EXCELLENT', 'excellent']:
                key = '优秀'
            elif q in ['良好', 'GOOD', 'good']:
                key = '良好'
            elif q in ['一般', 'FAIR', 'fair']:
                key = '一般'
            elif q in ['差', 'POOR', 'poor']:
                key = '差'
            else:
                key = str(q)
            
            quality_counts[key] = quality_counts.get(key, 0) + 1
        
        if not quality_counts:
            raise InsufficientDataException(
                required=1,
                available=0,
                message="没有有效的睡眠质量数据"
            )
        
        # 排序
        order = ['优秀', '良好', '一般', '差']
        sorted_labels = sorted(quality_counts.keys(), key=lambda x: order.index(x) if x in order else 99)
        sizes = [quality_counts[label] for label in sorted_labels]
        
        # 颜色映射
        color_map = {
            '优秀': ColorTheme.SLEEP_GOOD,
            '良好': ColorTheme.PRIMARY,
            '一般': ColorTheme.SLEEP_FAIR,
            '差': ColorTheme.SLEEP_POOR
        }
        colors = [color_map.get(label, ColorTheme.NEUTRAL_1) for label in sorted_labels]
        
        # 创建图表
        fig, ax = self.create_figure(figsize=(10, 8))
        
        # 绘制饼图
        wedges, texts, autotexts = ax.pie(
            sizes,
            labels=sorted_labels,
            colors=colors,
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontsize': 11},
            wedgeprops={'width': 0.4, 'edgecolor': 'white'}  # 环形图
        )
        
        # 确保饼图是圆形
        ax.axis('equal')
        
        # 设置标题
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        
        # 添加中心文本
        total = sum(sizes)
        ax.text(0, 0, f'总计: {total}天', ha='center', va='center', fontsize=14, fontweight='bold')
        
        # 保存图表
        return self.save_figure(fig, file_path)


class HeartRateChart(ChartRenderer):
    """
    心率数据图表
    """
    
    def render_trend(
        self,
        dates: List[date],
        resting_hr: List[int],
        average_hr: Optional[List[int]] = None,
        title: str = "心率趋势",
        file_path: Optional[str] = None
    ) -> ChartResult:
        """
        渲染心率趋势图
        
        Args:
            dates: 日期列表
            resting_hr: 静息心率列表
            average_hr: 平均心率列表（可选）
            title: 图表标题
            file_path: 文件路径（可选）
            
        Returns:
            ChartResult
        """
        if len(dates) != len(resting_hr):
            raise AnalysisException(
                message="日期列表和心率列表长度不匹配",
                analysis_type="heart_rate_chart"
            )
        
        if len(dates) < 2:
            raise InsufficientDataException(
                required=2,
                available=len(dates),
                message="心率趋势图需要至少2个数据点"
            )
        
        # 过滤 None 值
        valid_data = [(d, r) for d, r in zip(dates, resting_hr) if d is not None and r is not None]
        if not valid_data:
            raise InsufficientDataException(
                required=2,
                available=0,
                message="没有有效的心率数据"
            )
        
        dates_valid = [d for d, r in valid_data]
        resting_valid = [r for d, r in valid_data]
        
        if len(dates_valid) < 2:
            raise InsufficientDataException(
                required=2,
                available=len(dates_valid),
                message="有效数据点不足，心率趋势图需要至少2个数据点"
            )
        
        # 创建图表
        fig, ax = self.create_figure(figsize=(14, 8))
        
        # 绘制静息心率线
        ax.plot(dates_valid, resting_valid, color=ColorTheme.PRIMARY, 
                linewidth=2.5, marker='o', markersize=6, label='静息心率')
        
        # 填充区域
        ax.fill_between(dates_valid, resting_valid, alpha=0.15, color=ColorTheme.PRIMARY)
        
        # 绘制平均心率（如果提供）
        if average_hr and len(average_hr) == len(dates):
            average_valid = [a for d, a in zip(dates, average_hr) if d is not None and a is not None]
            if average_valid and len(average_valid) == len(dates_valid):
                ax.plot(dates_valid, average_valid, color=ColorTheme.SECONDARY,
                        linewidth=1.5, linestyle='--', marker='s', markersize=4, label='平均心率')
        
        # 添加参考线
        ax.axhline(y=60, color=ColorTheme.SUCCESS, linestyle='--', 
                   alpha=0.6, linewidth=1.5, label='理想范围下限 (60 bpm)')
        ax.axhline(y=80, color=ColorTheme.WARNING, linestyle='--', 
                   alpha=0.6, linewidth=1.5, label='理想范围上限 (80 bpm)')
        
        # 添加平均线
        avg_hr = sum(resting_valid) / len(resting_valid)
        ax.axhline(y=avg_hr, color=ColorTheme.INFO, linestyle='-', 
                   alpha=0.8, linewidth=2, label=f'平均值 ({avg_hr:.0f} bpm)')
        
        # 设置标题和标签
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('日期', fontsize=12, labelpad=10)
        ax.set_ylabel('心率 (bpm)', fontsize=12, labelpad=10)
        
        # 设置 Y 轴范围
        all_hrs = resting_valid.copy()
        if average_hr:
            all_hrs.extend([a for a in average_hr if a is not None])
        
        y_min = max(30, min(all_hrs) * 0.9) if all_hrs else 30
        y_max = min(120, max(all_hrs) * 1.1) if all_hrs else 120
        ax.set_ylim(bottom=y_min, top=y_max)
        
        # 设置 X 轴日期格式
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, len(dates_valid) // 10)))
        fig.autofmt_xdate()
        
        # 添加网格
        ax.grid(True, linestyle='--', alpha=0.3)
        
        # 添加图例
        ax.legend(loc='upper right')
        
        # 保存图表
        return self.save_figure(fig, file_path)


class ActivityChart(ChartRenderer):
    """
    运动数据图表
    """
    
    def render_daily_summary(
        self,
        dates: List[date],
        steps: List[int],
        durations: Optional[List[int]] = None,
        calories: Optional[List[int]] = None,
        title: str = "每日运动概览",
        file_path: Optional[str] = None
    ) -> ChartResult:
        """
        渲染每日运动概览图
        
        Args:
            dates: 日期列表
            steps: 步数列表
            durations: 运动时长列表（分钟，可选）
            calories: 消耗卡路里列表（可选）
            title: 图表标题
            file_path: 文件路径（可选）
            
        Returns:
            ChartResult
        """
        if len(dates) != len(steps):
            raise AnalysisException(
                message="日期列表和步数列表长度不匹配",
                analysis_type="activity_chart"
            )
        
        if len(dates) < 2:
            raise InsufficientDataException(
                required=2,
                available=len(dates),
                message="运动概览图需要至少2个数据点"
            )
        
        # 过滤 None 值
        valid_data = [(d, s) for d, s in zip(dates, steps) if d is not None and s is not None]
        if not valid_data:
            raise InsufficientDataException(
                required=2,
                available=0,
                message="没有有效的运动数据"
            )
        
        dates_valid = [d for d, s in valid_data]
        steps_valid = [s for d, s in valid_data]
        
        if len(dates_valid) < 2:
            raise InsufficientDataException(
                required=2,
                available=len(dates_valid),
                message="有效数据点不足，运动概览图需要至少2个数据点"
            )
        
        # 创建多子图布局
        fig = plt.figure(figsize=(16, 12))
        
        # 子图1: 步数柱状图
        ax1 = fig.add_subplot(3, 1, 1)
        bars = ax1.bar(dates_valid, steps_valid, color=ColorTheme.PRIMARY, alpha=0.7)
        
        # 添加参考线（每日目标：10000步）
        ax1.axhline(y=10000, color=ColorTheme.SUCCESS, linestyle='--', 
                    alpha=0.6, linewidth=1.5, label='目标 (10000步)')
        
        # 添加平均线
        avg_steps = sum(steps_valid) / len(steps_valid)
        ax1.axhline(y=avg_steps, color=ColorTheme.WARNING, linestyle='-', 
                    alpha=0.8, linewidth=2, label=f'平均值 ({avg_steps:.0f}步)')
        
        ax1.set_title(f'{title} - 步数', fontsize=14, fontweight='bold', pad=15)
        ax1.set_ylabel('步数', fontsize=11, labelpad=8)
        ax1.grid(True, linestyle='--', alpha=0.3, axis='y')
        ax1.legend(loc='upper right')
        
        # 子图2: 运动时长（如果提供）
        if durations and len(durations) == len(dates):
            durations_valid = [d for dt, d in zip(dates, durations) if dt is not None and d is not None]
            if durations_valid and len(durations_valid) == len(dates_valid):
                ax2 = fig.add_subplot(3, 1, 2)
                ax2.bar(dates_valid, durations_valid, color=ColorTheme.SECONDARY, alpha=0.7)
                
                ax2.axhline(y=30, color=ColorTheme.SUCCESS, linestyle='--', 
                            alpha=0.6, linewidth=1.5, label='推荐目标 (30分钟)')
                
                avg_duration = sum(durations_valid) / len(durations_valid)
                ax2.axhline(y=avg_duration, color=ColorTheme.INFO, linestyle='-', 
                            alpha=0.8, linewidth=2, label=f'平均值 ({avg_duration:.0f}分钟)')
                
                ax2.set_title('运动时长', fontsize=14, fontweight='bold', pad=15)
                ax2.set_ylabel('分钟', fontsize=11, labelpad=8)
                ax2.grid(True, linestyle='--', alpha=0.3, axis='y')
                ax2.legend(loc='upper right')
        
        # 子图3: 卡路里消耗（如果提供）
        if calories and len(calories) == len(dates):
            calories_valid = [c for dt, c in zip(dates, calories) if dt is not None and c is not None]
            if calories_valid and len(calories_valid) == len(dates_valid):
                ax3 = fig.add_subplot(3, 1, 3)
                ax3.bar(dates_valid, calories_valid, color=ColorTheme.SUCCESS, alpha=0.7)
                
                avg_calories = sum(calories_valid) / len(calories_valid)
                ax3.axhline(y=avg_calories, color=ColorTheme.INFO, linestyle='-', 
                            alpha=0.8, linewidth=2, label=f'平均值 ({avg_calories:.0f}卡)')
                
                ax3.set_title('卡路里消耗', fontsize=14, fontweight='bold', pad=15)
                ax3.set_xlabel('日期', fontsize=11, labelpad=8)
                ax3.set_ylabel('卡路里', fontsize=11, labelpad=8)
                ax3.grid(True, linestyle='--', alpha=0.3, axis='y')
                ax3.legend(loc='upper right')
        
        # 设置 X 轴日期格式
        for ax in fig.axes:
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, len(dates_valid) // 10)))
        
        fig.autofmt_xdate()
        plt.tight_layout()
        
        # 保存图表
        return self.save_figure(fig, file_path)


class CorrelationChart(ChartRenderer):
    """
    相关性图表
    """
    
    def render_scatter(
        self,
        x_values: List[float],
        y_values: List[float],
        x_label: str = "X轴",
        y_label: str = "Y轴",
        title: str = "相关性散点图",
        correlation_coefficient: Optional[float] = None,
        show_trendline: bool = True,
        file_path: Optional[str] = None
    ) -> ChartResult:
        """
        渲染相关性散点图
        
        Args:
            x_values: X轴数据
            y_values: Y轴数据
            x_label: X轴标签
            y_label: Y轴标签
            title: 图表标题
            correlation_coefficient: 相关系数（可选）
            show_trendline: 是否显示趋势线
            file_path: 文件路径（可选）
            
        Returns:
            ChartResult
        """
        if len(x_values) != len(y_values):
            raise AnalysisException(
                message="X轴和Y轴数据长度不匹配",
                analysis_type="correlation_chart"
            )
        
        if len(x_values) < 3:
            raise InsufficientDataException(
                required=3,
                available=len(x_values),
                message="相关性散点图需要至少3个数据点"
            )
        
        # 过滤 None 值
        valid_pairs = [(x, y) for x, y in zip(x_values, y_values) if x is not None and y is not None]
        if not valid_pairs:
            raise InsufficientDataException(
                required=3,
                available=0,
                message="没有有效的数据对"
            )
        
        x_valid = [p[0] for p in valid_pairs]
        y_valid = [p[1] for p in valid_pairs]
        
        if len(x_valid) < 3:
            raise InsufficientDataException(
                required=3,
                available=len(x_valid),
                message=f"有效数据点不足，需要至少3个，当前有 {len(x_valid)} 个"
            )
        
        # 创建图表
        fig, ax = self.create_figure(figsize=(12, 10))
        
        # 绘制散点
        scatter = ax.scatter(x_valid, y_valid, c=ColorTheme.PRIMARY, alpha=0.6, 
                             s=60, edgecolors='white', linewidth=0.5)
        
        # 添加趋势线
        if show_trendline and len(x_valid) >= 3:
            if HAS_NUMPY:
                try:
                    x_arr = np.array(x_valid)
                    y_arr = np.array(y_valid)
                    
                    # 计算线性回归
                    slope, intercept = np.polyfit(x_arr, y_arr, 1)
                    
                    # 生成趋势线
                    x_sorted = np.sort(x_arr)
                    y_trend = slope * x_sorted + intercept
                    
                    # 绘制趋势线
                    ax.plot(x_sorted, y_trend, color=ColorTheme.WARNING, 
                            linewidth=2, linestyle='-', 
                            label=f'趋势线: y = {slope:.4f}x + {intercept:.4f}')
                    
                    # 计算 R²
                    y_pred = slope * x_arr + intercept
                    ss_total = np.sum((y_arr - np.mean(y_arr)) ** 2)
                    ss_residual = np.sum((y_arr - y_pred) ** 2)
                    r_squared = 1 - (ss_residual / ss_total) if ss_total > 0 else 0
                    
                    # 在图表中显示 R²
                    ax.text(0.05, 0.95, f'R² = {r_squared:.4f}', 
                           transform=ax.transAxes, fontsize=12,
                           verticalalignment='top',
                           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
                    
                except Exception:
                    pass
        
        # 设置标题和标签
        full_title = title
        if correlation_coefficient is not None:
            full_title = f'{title}\n(相关系数: {correlation_coefficient:.4f})'
        
        ax.set_title(full_title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel(x_label, fontsize=12, labelpad=10)
        ax.set_ylabel(y_label, fontsize=12, labelpad=10)
        
        # 添加网格
        ax.grid(True, linestyle='--', alpha=0.3)
        
        # 添加图例
        ax.legend(loc='upper right')
        
        # 保存图表
        return self.save_figure(fig, file_path)


class TrendChart(ChartRenderer):
    """
    趋势分析图表
    """
    
    def render_multi_metric_trend(
        self,
        dates: List[date],
        metrics: Dict[str, List[float]],
        title: str = "多指标趋势对比",
        file_path: Optional[str] = None
    ) -> ChartResult:
        """
        渲染多指标趋势对比图
        
        Args:
            dates: 日期列表
            metrics: 指标字典，键为指标名称，值为数值列表
            title: 图表标题
            file_path: 文件路径（可选）
            
        Returns:
            ChartResult
        """
        if not metrics:
            raise InsufficientDataException(
                required=1,
                available=0,
                message="需要至少一个指标数据"
            )
        
        # 验证数据长度
        for name, values in metrics.items():
            if len(values) != len(dates):
                raise AnalysisException(
                    message=f"指标 '{name}' 的数据长度与日期列表不匹配",
                    analysis_type="multi_metric_trend_chart"
                )
        
        # 颜色列表
        colors = [
            ColorTheme.PRIMARY,
            ColorTheme.SECONDARY,
            ColorTheme.SUCCESS,
            ColorTheme.WARNING,
            ColorTheme.INFO,
            ColorTheme.NEUTRAL_1,
            ColorTheme.NEUTRAL_2,
            ColorTheme.NEUTRAL_3
        ]
        
        # 创建图表
        fig, ax = self.create_figure(figsize=(14, 8))
        
        # 绘制每个指标
        for i, (name, values) in enumerate(metrics.items()):
            color = colors[i % len(colors)]
            
            # 过滤 None 值
            valid_data = [(d, v) for d, v in zip(dates, values) if d is not None and v is not None]
            
            if len(valid_data) < 2:
                continue
            
            x_valid = [d for d, v in valid_data]
            y_valid = [v for d, v in valid_data]
            
            # 绘制折线
            ax.plot(x_valid, y_valid, color=color, 
                    linewidth=2, marker='o', markersize=5, label=name)
        
        # 设置标题和标签
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('日期', fontsize=12, labelpad=10)
        ax.set_ylabel('数值', fontsize=12, labelpad=10)
        
        # 设置 X 轴日期格式
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, len(dates) // 10)))
        fig.autofmt_xdate()
        
        # 添加网格
        ax.grid(True, linestyle='--', alpha=0.3)
        
        # 添加图例
        ax.legend(loc='upper right', fontsize=10)
        
        # 保存图表
        return self.save_figure(fig, file_path)


class SummaryDashboard(ChartRenderer):
    """
    综合仪表盘
    """
    
    def render_weekly_summary(
        self,
        sleep_data: Dict[str, Any],
        heart_rate_data: Dict[str, Any],
        activity_data: Dict[str, Any],
        start_date: date,
        end_date: date,
        file_path: Optional[str] = None
    ) -> ChartResult:
        """
        渲染周综合报表仪表盘
        
        Args:
            sleep_data: 睡眠数据统计
            heart_rate_data: 心率数据统计
            activity_data: 运动数据统计
            start_date: 开始日期
            end_date: 结束日期
            file_path: 文件路径（可选）
            
        Returns:
            ChartResult
        """
        # 创建大图
        fig = plt.figure(figsize=(16, 14))
        
        # 标题
        fig.suptitle(
            f'健康数据周报\n{start_date.strftime("%Y-%m-%d")} 至 {end_date.strftime("%Y-%m-%d")}',
            fontsize=18, fontweight='bold', y=0.98
        )
        
        # 子图1: 睡眠质量概览 (左上)
        ax1 = fig.add_subplot(3, 2, 1)
        
        sleep_qualities = sleep_data.get('qualities', [])
        if sleep_qualities:
            quality_counts: Dict[str, int] = {}
            for q in sleep_qualities:
                if q is None:
                    continue
                key = str(q)
                quality_counts[key] = quality_counts.get(key, 0) + 1
            
            if quality_counts:
                labels = list(quality_counts.keys())
                sizes = list(quality_counts.values())
                colors = [ColorTheme.SLEEP_GOOD if '优秀' in l or '良好' in l else 
                          ColorTheme.SLEEP_FAIR if '一般' in l else 
                          ColorTheme.SLEEP_POOR for l in labels]
                
                ax1.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
                        startangle=90, textprops={'fontsize': 10})
                ax1.axis('equal')
        
        ax1.set_title('睡眠质量分布', fontsize=12, fontweight='bold')
        
        # 子图2: 心率趋势 (右上)
        ax2 = fig.add_subplot(3, 2, 2)
        
        hr_dates = heart_rate_data.get('dates', [])
        hr_values = heart_rate_data.get('resting_hr', [])
        
        if hr_dates and hr_values and len(hr_dates) >= 2:
            valid_data = [(d, h) for d, h in zip(hr_dates, hr_values) if d is not None and h is not None]
            if len(valid_data) >= 2:
                x_valid = [d for d, h in valid_data]
                y_valid = [h for d, h in valid_data]
                
                ax2.plot(x_valid, y_valid, color=ColorTheme.PRIMARY, linewidth=2, marker='o')
                ax2.axhline(y=sum(y_valid) / len(y_valid), color=ColorTheme.WARNING, 
                           linestyle='--', alpha=0.7, label='平均值')
                ax2.set_ylim(bottom=max(40, min(y_valid) - 5), top=min(100, max(y_valid) + 5))
                ax2.legend(loc='upper right')
        
        ax2.set_title('静息心率趋势', fontsize=12, fontweight='bold')
        ax2.grid(True, linestyle='--', alpha=0.3)
        
        # 子图3: 运动数据 (左下)
        ax3 = fig.add_subplot(3, 2, 3)
        
        activity_dates = activity_data.get('dates', [])
        activity_steps = activity_data.get('steps', [])
        
        if activity_dates and activity_steps and len(activity_dates) >= 2:
            valid_data = [(d, s) for d, s in zip(activity_dates, activity_steps) if d is not None and s is not None]
            if len(valid_data) >= 2:
                x_valid = [d for d, s in valid_data]
                y_valid = [s for d, s in valid_data]
                
                bars = ax3.bar(x_valid, y_valid, color=ColorTheme.SECONDARY, alpha=0.7)
                ax3.axhline(y=10000, color=ColorTheme.SUCCESS, linestyle='--', 
                           alpha=0.6, label='目标 (10000步)')
                ax3.legend(loc='upper right')
        
        ax3.set_title('每日步数', fontsize=12, fontweight='bold')
        ax3.grid(True, linestyle='--', alpha=0.3, axis='y')
        
        # 子图4: 关键指标卡片 (右下)
        ax4 = fig.add_subplot(3, 2, 4)
        ax4.set_axis_off()  # 隐藏坐标轴
        
        # 准备关键指标数据
        key_metrics = []
        
        # 睡眠指标
        sleep_avg = sleep_data.get('avg_duration', None)
        if sleep_avg:
            key_metrics.append({
                'label': '平均睡眠时长',
                'value': f'{sleep_avg:.1f} 小时',
                'color': ColorTheme.PRIMARY
            })
        
        sleep_quality_score = sleep_data.get('avg_quality_score', None)
        if sleep_quality_score:
            key_metrics.append({
                'label': '平均睡眠质量评分',
                'value': f'{sleep_quality_score:.1f}/100',
                'color': ColorTheme.SLEEP_GOOD
            })
        
        # 心率指标
        hr_avg = heart_rate_data.get('avg_resting_hr', None)
        if hr_avg:
            key_metrics.append({
                'label': '平均静息心率',
                'value': f'{hr_avg:.0f} bpm',
                'color': ColorTheme.WARNING
            })
        
        # 运动指标
        activity_avg_steps = activity_data.get('avg_steps', None)
        if activity_avg_steps:
            key_metrics.append({
                'label': '平均每日步数',
                'value': f'{activity_avg_steps:.0f} 步',
                'color': ColorTheme.SUCCESS
            })
        
        total_activity = activity_data.get('total_days', None)
        if total_activity:
            key_metrics.append({
                'label': '运动天数',
                'value': f'{total_activity} 天',
                'color': ColorTheme.SECONDARY
            })
        
        # 绘制指标卡片
        if key_metrics:
            n_metrics = len(key_metrics)
            cols = 2
            rows = (n_metrics + cols - 1) // cols
            
            for i, metric in enumerate(key_metrics):
                row = i // cols
                col = i % cols
                
                # 计算位置
                x_start = 0.1 + col * 0.45
                y_start = 0.85 - row * 0.45
                
                # 绘制背景框
                rect = plt.Rectangle((x_start, y_start - 0.35), 0.4, 0.35,
                                     fill=True, facecolor=metric['color'], alpha=0.15,
                                     edgecolor=metric['color'], linewidth=2)
                ax4.add_patch(rect)
                
                # 添加标签
                ax4.text(x_start + 0.02, y_start - 0.08, metric['label'],
                        fontsize=10, fontweight='bold', verticalalignment='center')
                
                # 添加值
                ax4.text(x_start + 0.02, y_start - 0.25, metric['value'],
                        fontsize=16, fontweight='bold', color=metric['color'],
                        verticalalignment='center')
        
        ax4.set_title('关键指标概览', fontsize=12, fontweight='bold')
        
        # 子图5: 相关性摘要 (底部)
        ax5 = fig.add_subplot(3, 2, 5)
        ax5.set_axis_off()
        
        # 准备相关性信息
        correlation_info = []
        
        sleep_hr_corr = sleep_data.get('correlation_with_hr', None)
        if sleep_hr_corr is not None:
            abs_corr = abs(sleep_hr_corr)
            if abs_corr >= 0.7:
                strength = "强"
            elif abs_corr >= 0.5:
                strength = "中等"
            elif abs_corr >= 0.3:
                strength = "弱"
            else:
                strength = "极弱"
            
            direction = "正" if sleep_hr_corr > 0 else "负"
            
            correlation_info.append(
                f"• 睡眠时长与心率: {sleep_hr_corr:.4f} ({strength}{direction}相关)"
            )
        
        if correlation_info:
            ax5.text(0.05, 0.95, "相关性分析摘要:",
                    fontsize=11, fontweight='bold',
                    transform=ax5.transAxes, verticalalignment='top')
            
            for i, info in enumerate(correlation_info):
                ax5.text(0.08, 0.85 - i * 0.2, info,
                        fontsize=10, transform=ax5.transAxes, verticalalignment='top')
        
        # 子图6: 建议 (底部)
        ax6 = fig.add_subplot(3, 2, 6)
        ax6.set_axis_off()
        
        recommendations = []
        
        # 根据数据生成建议
        if sleep_avg and sleep_avg < 7:
            recommendations.append(
                "• 建议延长睡眠时间，目标每晚7-9小时。"
                "可以尝试提前30分钟上床，建立规律的作息习惯。"
            )
        
        if hr_avg and hr_avg > 80:
            recommendations.append(
                "• 静息心率偏高，建议增加有氧运动（如快走、游泳），"
                "注意压力管理，保持充足睡眠。"
            )
        
        if activity_avg_steps and activity_avg_steps < 7000:
            recommendations.append(
                "• 每日步数偏低，建议增加日常活动量。"
                "可以尝试每天多走1000步，逐步增加到目标10000步。"
            )
        
        if not recommendations:
            recommendations.append(
                "• 您的各项指标表现良好！继续保持当前的健康习惯。"
                "定期监测数据，及时调整生活方式。"
            )
        
        ax6.text(0.05, 0.95, "健康建议:",
                fontsize=11, fontweight='bold',
                transform=ax6.transAxes, verticalalignment='top')
        
        for i, rec in enumerate(recommendations):
            # 自动换行
            words = rec.split()
            lines = []
            current_line = ""
            for word in words:
                if len(current_line) + len(word) + 1 <= 45:
                    current_line += " " + word if current_line else word
                else:
                    lines.append(current_line)
                    current_line = word
            if current_line:
                lines.append(current_line)
            
            for j, line in enumerate(lines):
                y_pos = 0.85 - i * 0.35 - j * 0.12
                ax6.text(0.08, y_pos, line,
                        fontsize=10, transform=ax6.transAxes, verticalalignment='top')
        
        plt.tight_layout(rect=[0, 0, 1, 0.96])
        
        # 保存图表
        return self.save_figure(fig, file_path)


# 便捷函数
def render_sleep_trend(
    dates: List[date],
    durations: List[float],
    qualities: Optional[List[str]] = None,
    title: str = "睡眠趋势",
    file_path: Optional[str] = None
) -> ChartResult:
    """便捷函数：渲染睡眠趋势图"""
    renderer = SleepChart()
    return renderer.render_trend(dates, durations, qualities, title, file_path)


def render_heart_rate_trend(
    dates: List[date],
    resting_hr: List[int],
    average_hr: Optional[List[int]] = None,
    title: str = "心率趋势",
    file_path: Optional[str] = None
) -> ChartResult:
    """便捷函数：渲染心率趋势图"""
    renderer = HeartRateChart()
    return renderer.render_trend(dates, resting_hr, average_hr, title, file_path)


def render_activity_trend(
    dates: List[date],
    steps: List[int],
    durations: Optional[List[int]] = None,
    calories: Optional[List[int]] = None,
    title: str = "每日运动概览",
    file_path: Optional[str] = None
) -> ChartResult:
    """便捷函数：渲染运动趋势图"""
    renderer = ActivityChart()
    return renderer.render_daily_summary(dates, steps, durations, calories, title, file_path)


def render_correlation_scatter(
    x_values: List[float],
    y_values: List[float],
    x_label: str = "X轴",
    y_label: str = "Y轴",
    title: str = "相关性散点图",
    correlation_coefficient: Optional[float] = None,
    show_trendline: bool = True,
    file_path: Optional[str] = None
) -> ChartResult:
    """便捷函数：渲染相关性散点图"""
    renderer = CorrelationChart()
    return renderer.render_scatter(
        x_values, y_values, x_label, y_label, title,
        correlation_coefficient, show_trendline, file_path
    )


def render_summary_dashboard(
    sleep_data: Dict[str, Any],
    heart_rate_data: Dict[str, Any],
    activity_data: Dict[str, Any],
    start_date: date,
    end_date: date,
    file_path: Optional[str] = None
) -> ChartResult:
    """便捷函数：渲染综合仪表盘"""
    dashboard = SummaryDashboard()
    return dashboard.render_weekly_summary(
        sleep_data, heart_rate_data, activity_data, start_date, end_date, file_path
    )
