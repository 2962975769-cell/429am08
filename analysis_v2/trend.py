#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
趋势分析模块 - 线性回归、趋势检测、预测
"""

from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum
import math

from core.exceptions import (
    InsufficientDataException,
    InvalidRangeException,
    AnalysisException
)

# 尝试导入 numpy（可选）
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False


class TrendDirection(Enum):
    """趋势方向枚举"""
    UPWARD = "上升"
    DOWNWARD = "下降"
    FLAT = "平稳"
    UNCERTAIN = "不确定"


@dataclass
class TrendResult:
    """趋势分析结果"""
    direction: TrendDirection
    slope: float
    intercept: float
    r_squared: float
    sample_size: int
    trend_strength: str
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "direction": self.direction.value,
            "slope": round(self.slope, 6),
            "intercept": round(self.intercept, 6),
            "r_squared": round(self.r_squared, 4),
            "sample_size": self.sample_size,
            "trend_strength": self.trend_strength
        }


@dataclass
class LinearRegressionResult:
    """线性回归结果"""
    slope: float          # 斜率
    intercept: float      # 截距
    r_squared: float      # R²
    x_values: List[float]
    y_values: List[float]
    predicted_y: List[float]
    
    @property
    def mse(self) -> float:
        """均方误差"""
        return sum((y - py) ** 2 for y, py in zip(self.y_values, self.predicted_y)) / len(self.y_values)
    
    @property
    def rmse(self) -> float:
        """均方根误差"""
        return math.sqrt(self.mse)
    
    @property
    def mae(self) -> float:
        """平均绝对误差"""
        return sum(abs(y - py) for y, py in zip(self.y_values, self.predicted_y)) / len(self.y_values)
    
    def predict(self, x: float) -> float:
        """预测"""
        return self.slope * x + self.intercept
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "equation": f"y = {self.slope:.4f}x + {self.intercept:.4f}",
            "slope": round(self.slope, 6),
            "intercept": round(self.intercept, 6),
            "r_squared": round(self.r_squared, 4),
            "mse": round(self.mse, 4),
            "rmse": round(self.rmse, 4),
            "mae": round(self.mae, 4),
            "sample_size": len(self.x_values)
        }


def calculate_linear_regression(
    x: List[float],
    y: List[float]
) -> LinearRegressionResult:
    """
    计算一元线性回归
    
    y = slope * x + intercept
    
    Args:
        x: 自变量
        y: 因变量
        
    Returns:
        线性回归结果
    """
    if len(x) != len(y):
        raise AnalysisException(
            message="自变量和因变量长度必须相等",
            analysis_type="linear_regression"
        )
    
    n = len(x)
    
    if n < 3:
        raise InsufficientDataException(
            required=3,
            available=n,
            message="线性回归需要至少3个数据点"
        )
    
    # 过滤 None 值
    valid_pairs = [(xi, yi) for xi, yi in zip(x, y) if xi is not None and yi is not None]
    if not valid_pairs:
        raise InsufficientDataException(
            required=3,
            available=0,
            message="没有有效的数据对"
        )
    
    x_valid = [p[0] for p in valid_pairs]
    y_valid = [p[1] for p in valid_pairs]
    n_valid = len(x_valid)
    
    if n_valid < 3:
        raise InsufficientDataException(
            required=3,
            available=n_valid,
            message=f"有效数据点不足，需要至少3个，当前有 {n_valid} 个"
        )
    
    if HAS_NUMPY:
        try:
            # 使用 numpy 进行线性回归
            x_arr = np.array(x_valid)
            y_arr = np.array(y_valid)
            
            # 计算斜率和截距
            slope, intercept = np.polyfit(x_arr, y_arr, 1)
            
            # 计算预测值
            predicted = slope * x_arr + intercept
            
            # 计算 R²
            ss_total = np.sum((y_arr - np.mean(y_arr)) ** 2)
            ss_residual = np.sum((y_arr - predicted) ** 2)
            
            r_squared = 1 - (ss_residual / ss_total) if ss_total > 0 else 0.0
            
            return LinearRegressionResult(
                slope=float(slope),
                intercept=float(intercept),
                r_squared=float(r_squared),
                x_values=x_valid,
                y_values=y_valid,
                predicted_y=predicted.tolist()
            )
        except Exception:
            pass
    
    # 内置实现
    # 计算总和
    sum_x = sum(x_valid)
    sum_y = sum(y_valid)
    sum_xy = sum(xi * yi for xi, yi in zip(x_valid, y_valid))
    sum_x_squared = sum(xi ** 2 for xi in x_valid)
    
    # 计算斜率和截距
    numerator_slope = n_valid * sum_xy - sum_x * sum_y
    denominator = n_valid * sum_x_squared - sum_x ** 2
    
    if denominator == 0:
        # x 值完全相同
        slope = 0.0
        intercept = sum_y / n_valid
    else:
        slope = numerator_slope / denominator
        intercept = (sum_y - slope * sum_x) / n_valid
    
    # 计算预测值
    predicted_y = [slope * xi + intercept for xi in x_valid]
    
    # 计算 R²
    mean_y = sum(y_valid) / n_valid
    
    ss_total = sum((yi - mean_y) ** 2 for yi in y_valid)
    ss_residual = sum((yi - pi) ** 2 for yi, pi in zip(y_valid, predicted_y))
    
    if ss_total == 0:
        r_squared = 0.0
    else:
        r_squared = 1 - (ss_residual / ss_total)
    
    # 确保 R² 在合理范围内
    r_squared = max(0.0, min(1.0, r_squared))
    
    return LinearRegressionResult(
        slope=slope,
        intercept=intercept,
        r_squared=r_squared,
        x_values=x_valid,
        y_values=y_valid,
        predicted_y=predicted_y
    )


def detect_trend(
    values: List[float],
    time_indices: Optional[List[float]] = None
) -> TrendResult:
    """
    检测数据趋势
    
    Args:
        values: 数值序列
        time_indices: 时间索引（可选，默认为 0, 1, 2, ...）
        
    Returns:
        趋势结果
    """
    if not values:
        raise InsufficientDataException(
            required=3,
            available=0,
            message="趋势检测需要至少3个数据点"
        )
    
    # 过滤 None 值
    valid_values = [v for v in values if v is not None]
    n = len(valid_values)
    
    if n < 3:
        raise InsufficientDataException(
            required=3,
            available=n,
            message=f"有效数据点不足，需要至少3个，当前有 {n} 个"
        )
    
    # 生成时间索引
    if time_indices is None:
        x = list(range(n))
    else:
        # 确保时间索引与值长度匹配
        if len(time_indices) != len(values):
            raise AnalysisException(
                message="时间索引长度必须与值长度相等",
                analysis_type="trend_detection"
            )
        
        # 过滤 None 值
        x = []
        filtered_y = []
        for i, (xi, yi) in enumerate(zip(time_indices, values)):
            if xi is not None and yi is not None:
                x.append(xi)
                filtered_y.append(yi)
        
        valid_values = filtered_y
        n = len(valid_values)
        
        if n < 3:
            raise InsufficientDataException(
                required=3,
                available=n,
                message=f"有效数据对不足，需要至少3个，当前有 {n} 个"
            )
    
    # 计算线性回归
    regression = calculate_linear_regression(x, valid_values)
    
    # 确定趋势方向
    slope_threshold = 0.001  # 最小斜率阈值
    
    if abs(regression.slope) < slope_threshold:
        direction = TrendDirection.FLAT
    elif regression.slope > 0:
        direction = TrendDirection.UPWARD
    else:
        direction = TrendDirection.DOWNWARD
    
    # 确定趋势强度（基于 R²）
    r_squared = regression.r_squared
    
    if r_squared < 0.1:
        trend_strength = "无趋势"
    elif r_squared < 0.3:
        trend_strength = "弱趋势"
    elif r_squared < 0.5:
        trend_strength = "中等趋势"
    elif r_squared < 0.7:
        trend_strength = "较强趋势"
    else:
        trend_strength = "强趋势"
    
    # 如果斜率几乎为0，即使 R² 高也认为是平稳
    if abs(regression.slope) < slope_threshold:
        direction = TrendDirection.FLAT
        trend_strength = "平稳"
    
    return TrendResult(
        direction=direction,
        slope=regression.slope,
        intercept=regression.intercept,
        r_squared=regression.r_squared,
        sample_size=n,
        trend_strength=trend_strength
    )


def predict_next_value(
    values: List[float],
    time_indices: Optional[List[float]] = None,
    steps: int = 1
) -> List[float]:
    """
    使用线性回归预测下一个（或多个）值
    
    Args:
        values: 历史值
        time_indices: 时间索引
        steps: 预测步数
        
    Returns:
        预测值列表
    """
    if steps < 1:
        raise InvalidRangeException(
            field_name="steps",
            value=steps,
            min_value=1,
            message="预测步数必须至少为1"
        )
    
    # 检测趋势
    trend = detect_trend(values, time_indices)
    
    # 获取下一个时间索引
    if time_indices is None:
        # 默认时间索引为 0, 1, 2, ...
        n = len([v for v in values if v is not None])
        next_indices = [n + i for i in range(steps)]
    else:
        # 使用提供的时间索引
        valid_indices = [t for t in time_indices if t is not None]
        if not valid_indices:
            raise InsufficientDataException(
                required=1,
                available=0,
                message="没有有效的时间索引"
            )
        
        last_index = max(valid_indices)
        # 假设时间间隔是均匀的
        if len(valid_indices) >= 2:
            sorted_indices = sorted(valid_indices)
            time_step = sorted_indices[1] - sorted_indices[0]
        else:
            time_step = 1.0
        
        next_indices = [last_index + (i + 1) * time_step for i in range(steps)]
    
    # 使用线性回归预测
    regression = calculate_linear_regression(
        list(range(len([v for v in values if v is not None]))) if time_indices is None else time_indices,
        values
    )
    
    predictions = [regression.predict(idx) for idx in next_indices]
    
    return predictions


class TrendAnalyzer:
    """
    趋势分析器
    提供趋势检测、预测和可视化数据准备功能
    """
    
    @staticmethod
    def analyze_health_trend(
        values: List[float],
        metric_name: str,
        time_indices: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """
        分析健康指标趋势
        
        Args:
            values: 指标值列表
            metric_name: 指标名称（如 "静息心率"、"睡眠时长"）
            time_indices: 时间索引
            
        Returns:
            趋势分析结果字典
        """
        from .statistics import StatisticsCalculator
        
        # 检测趋势
        trend = detect_trend(values, time_indices)
        
        # 计算统计摘要
        stats = StatisticsCalculator.summarize(values, include_advanced=True)
        
        # 生成洞察
        insights = []
        
        # 基于趋势方向和强度
        if trend.direction == TrendDirection.UPWARD:
            if "心率" in metric_name or "压力" in metric_name:
                # 心率上升是负面信号
                if trend.trend_strength in ["强趋势", "较强趋势"]:
                    insights.append({
                        "type": "warning",
                        "title": f"{metric_name}呈上升趋势",
                        "message": f"您的{metric_name}近{trend.sample_size}天呈{trend.trend_strength}上升趋势。"
                                  f"平均每天增加 {abs(trend.slope):.4f} 单位。",
                        "recommendation": "建议关注可能导致心率上升的因素，如压力、睡眠质量、咖啡因摄入等。"
                                          "如果这种趋势持续，建议咨询医生。"
                    })
                else:
                    insights.append({
                        "type": "note",
                        "title": f"{metric_name}呈轻度上升",
                        "message": f"您的{metric_name}近{trend.sample_size}天呈{trend.trend_strength}上升趋势。",
                        "recommendation": "建议继续观察，如果上升趋势加强，请关注相关影响因素。"
                    })
            
            elif "运动" in metric_name or "步数" in metric_name:
                # 运动量上升是正面信号
                insights.append({
                    "type": "positive_findings",
                    "title": f"{metric_name}呈上升趋势",
                    "message": f"太棒了！您的{metric_name}近{trend.sample_size}天呈{trend.trend_strength}上升趋势。"
                              f"平均每天增加 {abs(trend.slope):.4f} 单位。",
                    "recommendation": "继续保持！逐渐增加运动量对健康非常有益，但要注意避免过度疲劳。"
                })
        
        elif trend.direction == TrendDirection.DOWNWARD:
            if "心率" in metric_name:
                # 心率下降通常是正面信号（心肺功能改善）
                insights.append({
                    "type": "positive_findings",
                    "title": f"{metric_name}呈下降趋势",
                    "message": f"您的{metric_name}近{trend.sample_size}天呈{trend.trend_strength}下降趋势。"
                              f"这通常表明心肺功能在改善！",
                    "recommendation": "继续保持规律的运动和良好的作息，您的心血管健康正在改善！"
                })
            
            elif "睡眠" in metric_name:
                # 睡眠时长下降需要关注
                if trend.trend_strength in ["强趋势", "较强趋势"]:
                    insights.append({
                        "type": "warning",
                        "title": f"{metric_name}呈下降趋势",
                        "message": f"您的{metric_name}近{trend.sample_size}天呈{trend.trend_strength}下降趋势。",
                        "recommendation": "建议关注睡眠质量和时长是否足够。"
                                          "成人建议每晚7-9小时睡眠。"
                    })
        
        elif trend.direction == TrendDirection.FLAT:
            insights.append({
                "type": "normal",
                "title": f"{metric_name}保持平稳",
                "message": f"您的{metric_name}近{trend.sample_size}天保持{trend.trend_strength}状态，没有明显的上升或下降趋势。",
                "recommendation": "继续保持当前的健康习惯，稳定的状态也是健康的表现。"
            })
        
        # 添加 R² 解释
        if trend.r_squared < 0.3:
            insights.append({
                "type": "note",
                "title": "趋势不确定性说明",
                "message": f"当前趋势的拟合度 (R² = {trend.r_squared:.4f}) 较低，说明数据波动较大，"
                          f"当前的趋势可能不够稳定或不够明显。",
                "recommendation": "建议继续收集更多数据，更长时间的观察会让趋势分析更可靠。"
            })
        
        return {
            "metric_name": metric_name,
            "trend": trend.to_dict(),
            "statistics": stats.to_dict(),
            "insights": insights,
            "interpretation": TrendAnalyzer._generate_interpretation(trend, metric_name)
        }
    
    @staticmethod
    def _generate_interpretation(trend: TrendResult, metric_name: str) -> str:
        """生成趋势解释文本"""
        interpretation = f"## {metric_name}趋势分析\n\n"
        interpretation += f"**趋势方向**: {trend.direction.value}\n"
        interpretation += f"**趋势强度**: {trend.trend_strength}\n"
        interpretation += f"**斜率**: {trend.slope:.6f}\n"
        interpretation += f"**R² (拟合度)**: {trend.r_squared:.4f}\n"
        interpretation += f"**样本量**: {trend.sample_size}\n\n"
        
        # 添加详细解释
        if trend.direction == TrendDirection.UPWARD:
            direction_desc = "上升"
        elif trend.direction == TrendDirection.DOWNWARD:
            direction_desc = "下降"
        else:
            direction_desc = "平稳"
        
        interpretation += f"### 详细解释\n"
        interpretation += f"根据 {trend.sample_size} 个数据点的分析，{metric_name}呈现{trend.trend_strength}的{direction_desc}趋势。\n\n"
        
        if abs(trend.slope) > 0.001:
            interpretation += f"平均每个时间单位的变化量为 {trend.slope:.4f}。\n\n"
        
        # R² 解释
        if trend.r_squared >= 0.7:
            r2_desc = "非常好"
            r2_explain = "趋势线能够很好地拟合数据点，趋势可信度高。"
        elif trend.r_squared >= 0.5:
            r2_desc = "较好"
            r2_explain = "趋势线能够较好地拟合数据点，趋势有一定可信度。"
        elif trend.r_squared >= 0.3:
            r2_desc = "一般"
            r2_explain = "趋势线拟合效果一般，数据存在一定波动。"
        else:
            r2_desc = "较低"
            r2_explain = "趋势线拟合效果较差，数据波动较大，当前趋势可能不够稳定。"
        
        interpretation += f"拟合度 (R²) 为 {trend.r_squared:.4f}，属于{r2_desc}水平。{r2_explain}\n"
        
        if trend.r_squared < 0.3:
            interpretation += "\n建议继续收集更多数据，以获得更可靠的趋势分析结果。"
        
        return interpretation
