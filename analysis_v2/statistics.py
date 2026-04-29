#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统计计算模块 - 提供基础统计功能
"""

from typing import List, Tuple, Optional, Dict, Any, Union
from dataclasses import dataclass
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
    print("提示: 未安装 numpy，将使用内置实现。推荐运行: pip install numpy")


@dataclass
class StatisticsSummary:
    """统计摘要"""
    count: int = 0
    mean: float = 0.0
    median: float = 0.0
    mode: Optional[List[float]] = None
    std: float = 0.0
    variance: float = 0.0
    min: float = 0.0
    max: float = 0.0
    range_: float = 0.0
    q1: float = 0.0
    q2: float = 0.0
    q3: float = 0.0
    iqr: float = 0.0
    skewness: Optional[float] = None
    kurtosis: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "count": self.count,
            "mean": round(self.mean, 4) if self.mean is not None else None,
            "median": round(self.median, 4) if self.median is not None else None,
            "mode": [round(m, 4) for m in self.mode] if self.mode else None,
            "std": round(self.std, 4) if self.std is not None else None,
            "variance": round(self.variance, 4) if self.variance is not None else None,
            "min": round(self.min, 4) if self.min is not None else None,
            "max": round(self.max, 4) if self.max is not None else None,
            "range": round(self.range_, 4) if self.range_ is not None else None,
            "q1": round(self.q1, 4) if self.q1 is not None else None,
            "q2": round(self.q2, 4) if self.q2 is not None else None,
            "q3": round(self.q3, 4) if self.q3 is not None else None,
            "iqr": round(self.iqr, 4) if self.iqr is not None else None,
            "skewness": round(self.skewness, 4) if self.skewness is not None else None,
            "kurtosis": round(self.kurtosis, 4) if self.kurtosis is not None else None
        }


def calculate_mean(values: List[float]) -> float:
    """
    计算算术平均值
    
    Args:
        values: 数值列表
        
    Returns:
        平均值
    """
    if not values:
        raise InsufficientDataException(
            required=1,
            available=0,
            message="计算平均值需要至少1个数据点"
        )
    
    # 过滤 None 值
    valid_values = [v for v in values if v is not None]
    if not valid_values:
        raise InsufficientDataException(
            required=1,
            available=0,
            message="没有有效的数值"
        )
    
    if HAS_NUMPY:
        return float(np.mean(valid_values))
    
    return sum(valid_values) / len(valid_values)


def calculate_median(values: List[float]) -> float:
    """
    计算中位数
    
    Args:
        values: 数值列表
        
    Returns:
        中位数
    """
    if not values:
        raise InsufficientDataException(
            required=1,
            available=0,
            message="计算中位数需要至少1个数据点"
        )
    
    # 过滤 None 值
    valid_values = sorted([v for v in values if v is not None])
    if not valid_values:
        raise InsufficientDataException(
            required=1,
            available=0,
            message="没有有效的数值"
        )
    
    if HAS_NUMPY:
        return float(np.median(valid_values))
    
    n = len(valid_values)
    mid = n // 2
    
    if n % 2 == 0:
        return (valid_values[mid - 1] + valid_values[mid]) / 2
    else:
        return valid_values[mid]


def calculate_mode(values: List[float]) -> List[float]:
    """
    计算众数
    支持多众数情况
    
    Args:
        values: 数值列表
        
    Returns:
        众数列表
    """
    if not values:
        raise InsufficientDataException(
            required=1,
            available=0,
            message="计算众数需要至少1个数据点"
        )
    
    # 过滤 None 值
    valid_values = [v for v in values if v is not None]
    if not valid_values:
        raise InsufficientDataException(
            required=1,
            available=0,
            message="没有有效的数值"
        )
    
    # 计算频率
    frequency: Dict[float, int] = {}
    for v in valid_values:
        frequency[v] = frequency.get(v, 0) + 1
    
    max_freq = max(frequency.values())
    
    # 找出所有频率等于最大频率的数值
    modes = [k for k, v in frequency.items() if v == max_freq]
    
    return modes


def calculate_std(values: List[float], ddof: int = 1) -> float:
    """
    计算标准差
    
    Args:
        values: 数值列表
        ddof: 自由度修正（1=样本标准差，0=总体标准差）
        
    Returns:
        标准差
    """
    if len(values) < 2:
        raise InsufficientDataException(
            required=2,
            available=len(values),
            message="计算标准差需要至少2个数据点"
        )
    
    # 过滤 None 值
    valid_values = [v for v in values if v is not None]
    if len(valid_values) < 2:
        raise InsufficientDataException(
            required=2,
            available=len(valid_values),
            message="有效数据点不足，计算标准差需要至少2个数据点"
        )
    
    if HAS_NUMPY:
        return float(np.std(valid_values, ddof=ddof))
    
    mean = calculate_mean(valid_values)
    variance = sum((x - mean) ** 2 for x in valid_values) / (len(valid_values) - ddof)
    
    return math.sqrt(variance)


def calculate_variance(values: List[float], ddof: int = 1) -> float:
    """
    计算方差
    
    Args:
        values: 数值列表
        ddof: 自由度修正
        
    Returns:
        方差
    """
    std = calculate_std(values, ddof)
    return std ** 2


def calculate_min_max(values: List[float]) -> Tuple[float, float]:
    """
    计算最小值和最大值
    
    Args:
        values: 数值列表
        
    Returns:
        (最小值, 最大值)
    """
    if not values:
        raise InsufficientDataException(
            required=1,
            available=0,
            message="计算极值需要至少1个数据点"
        )
    
    # 过滤 None 值
    valid_values = [v for v in values if v is not None]
    if not valid_values:
        raise InsufficientDataException(
            required=1,
            available=0,
            message="没有有效的数值"
        )
    
    return min(valid_values), max(valid_values)


def calculate_percentile(values: List[float], percentile: float) -> float:
    """
    计算百分位数
    
    Args:
        values: 数值列表
        percentile: 百分位数 (0-100)
        
    Returns:
        百分位数值
    """
    if percentile < 0 or percentile > 100:
        raise InvalidRangeException(
            field_name="percentile",
            value=percentile,
            min_value=0,
            max_value=100,
            message="百分位数必须在 0 到 100 之间"
        )
    
    if not values:
        raise InsufficientDataException(
            required=1,
            available=0,
            message="计算百分位数需要至少1个数据点"
        )
    
    # 过滤 None 值
    valid_values = sorted([v for v in values if v is not None])
    if not valid_values:
        raise InsufficientDataException(
            required=1,
            available=0,
            message="没有有效的数值"
        )
    
    n = len(valid_values)
    
    if HAS_NUMPY:
        return float(np.percentile(valid_values, percentile))
    
    # 线性插值法
    if percentile == 0:
        return valid_values[0]
    if percentile == 100:
        return valid_values[-1]
    
    # 计算索引
    index = (n - 1) * percentile / 100
    lower_idx = int(index)
    upper_idx = lower_idx + 1
    fraction = index - lower_idx
    
    if upper_idx >= n:
        return valid_values[-1]
    
    return valid_values[lower_idx] + fraction * (valid_values[upper_idx] - valid_values[lower_idx])


def calculate_quartiles(values: List[float]) -> Tuple[float, float, float, float]:
    """
    计算四分位数和四分位距
    
    Args:
        values: 数值列表
        
    Returns:
        (Q1, Q2, Q3, IQR)
    """
    q1 = calculate_percentile(values, 25)
    q2 = calculate_percentile(values, 50)  # 中位数
    q3 = calculate_percentile(values, 75)
    iqr = q3 - q1
    
    return q1, q2, q3, iqr


def calculate_skewness(values: List[float]) -> float:
    """
    计算偏度（样本偏度）
    
    偏度 > 0: 右偏（正偏），长尾在右侧
    偏度 < 0: 左偏（负偏），长尾在左侧
    偏度 ≈ 0: 近似对称
    
    Args:
        values: 数值列表
        
    Returns:
        偏度值
    """
    if len(values) < 3:
        raise InsufficientDataException(
            required=3,
            available=len(values),
            message="计算偏度需要至少3个数据点"
        )
    
    # 过滤 None 值
    valid_values = [v for v in values if v is not None]
    if len(valid_values) < 3:
        raise InsufficientDataException(
            required=3,
            available=len(valid_values),
            message="有效数据点不足，计算偏度需要至少3个数据点"
        )
    
    if HAS_NUMPY:
        try:
            from scipy.stats import skew
            return float(skew(valid_values, bias=False))
        except ImportError:
            pass
    
    mean = calculate_mean(valid_values)
    std = calculate_std(valid_values, ddof=1)
    
    if std == 0:
        return 0.0
    
    n = len(valid_values)
    
    # 样本偏度
    numerator = sum(((x - mean) / std) ** 3 for x in valid_values)
    numerator *= n / ((n - 1) * (n - 2))
    
    return numerator


def calculate_kurtosis(values: List[float]) -> float:
    """
    计算峰度（超额峰度，即相对于正态分布的峰度）
    
    峰度 > 0: 尖峰分布（比正态分布更尖，尾巴更重）
    峰度 < 0: 平峰分布（比正态分布更平，尾巴更轻）
    峰度 ≈ 0: 近似正态分布
    
    Args:
        values: 数值列表
        
    Returns:
        超额峰度值
    """
    if len(values) < 4:
        raise InsufficientDataException(
            required=4,
            available=len(values),
            message="计算峰度需要至少4个数据点"
        )
    
    # 过滤 None 值
    valid_values = [v for v in values if v is not None]
    if len(valid_values) < 4:
        raise InsufficientDataException(
            required=4,
            available=len(valid_values),
            message="有效数据点不足，计算峰度需要至少4个数据点"
        )
    
    if HAS_NUMPY:
        try:
            from scipy.stats import kurtosis
            return float(kurtosis(valid_values, bias=False, fisher=True))
        except ImportError:
            pass
    
    mean = calculate_mean(valid_values)
    std = calculate_std(valid_values, ddof=1)
    
    if std == 0:
        return 0.0
    
    n = len(valid_values)
    
    # 样本峰度（超额峰度）
    fourth_moment = sum(((x - mean) / std) ** 4 for x in valid_values)
    
    # 无偏估计
    term1 = (n * (n + 1)) / ((n - 1) * (n - 2) * (n - 3))
    term2 = fourth_moment
    term3 = (3 * (n - 1) ** 2) / ((n - 2) * (n - 3))
    
    kurt = term1 * term2 - term3
    
    return kurt


class StatisticsCalculator:
    """
    统计计算器
    提供完整的统计分析功能
    """
    
    @staticmethod
    def summarize(values: List[float], include_advanced: bool = False) -> StatisticsSummary:
        """
        生成完整的统计摘要
        
        Args:
            values: 数值列表
            include_advanced: 是否包含高级统计（偏度、峰度）
            
        Returns:
            统计摘要
        """
        if not values:
            raise InsufficientDataException(
                required=1,
                available=0,
                message="生成统计摘要需要至少1个数据点"
            )
        
        # 过滤 None 值
        valid_values = [v for v in values if v is not None]
        if not valid_values:
            raise InsufficientDataException(
                required=1,
                available=0,
                message="没有有效的数值"
            )
        
        count = len(valid_values)
        min_val, max_val = calculate_min_max(valid_values)
        
        summary = StatisticsSummary(
            count=count,
            min=min_val,
            max=max_val,
            range_=max_val - min_val
        )
        
        if count >= 1:
            summary.mean = calculate_mean(valid_values)
            summary.median = calculate_median(valid_values)
            summary.mode = calculate_mode(valid_values)
        
        if count >= 2:
            summary.std = calculate_std(valid_values)
            summary.variance = calculate_variance(valid_values)
        
        if count >= 2:
            q1, q2, q3, iqr = calculate_quartiles(valid_values)
            summary.q1 = q1
            summary.q2 = q2
            summary.q3 = q3
            summary.iqr = iqr
        
        if include_advanced:
            if count >= 3:
                summary.skewness = calculate_skewness(valid_values)
            if count >= 4:
                summary.kurtosis = calculate_kurtosis(valid_values)
        
        return summary
    
    @staticmethod
    def compare_groups(
        group1: List[float],
        group2: List[float]
    ) -> Dict[str, Any]:
        """
        比较两组数据
        
        Args:
            group1: 第一组数据
            group2: 第二组数据
            
        Returns:
            比较结果字典
        """
        summary1 = StatisticsCalculator.summarize(group1, include_advanced=True)
        summary2 = StatisticsCalculator.summarize(group2, include_advanced=True)
        
        # 计算差异
        mean_diff = summary1.mean - summary2.mean
        median_diff = summary1.median - summary2.median
        std_ratio = summary1.std / summary2.std if summary2.std > 0 else None
        
        # 计算效应量（Cohen's d）
        pooled_std = None
        cohens_d = None
        
        if len(group1) >= 2 and len(group2) >= 2:
            var1 = summary1.variance
            var2 = summary2.variance
            n1 = summary1.count
            n2 = summary2.count
            
            # 合并标准差
            pooled_var = ((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2)
            pooled_std = math.sqrt(pooled_var) if pooled_var >= 0 else 0
            
            if pooled_std > 0:
                cohens_d = mean_diff / pooled_std
        
        # 效应量解释
        effect_size_interpretation = None
        if cohens_d is not None:
            abs_d = abs(cohens_d)
            if abs_d < 0.2:
                effect_size_interpretation = "极小"
            elif abs_d < 0.5:
                effect_size_interpretation = "小"
            elif abs_d < 0.8:
                effect_size_interpretation = "中等"
            else:
                effect_size_interpretation = "大"
        
        return {
            "group1_summary": summary1.to_dict(),
            "group2_summary": summary2.to_dict(),
            "differences": {
                "mean_difference": round(mean_diff, 4),
                "median_difference": round(median_diff, 4),
                "std_ratio": round(std_ratio, 4) if std_ratio else None
            },
            "effect_size": {
                "cohens_d": round(cohens_d, 4) if cohens_d else None,
                "interpretation": effect_size_interpretation,
                "pooled_std": round(pooled_std, 4) if pooled_std else None
            }
        }
    
    @staticmethod
    def detect_outliers(values: List[float], method: str = "iqr") -> List[float]:
        """
        检测异常值
        
        Args:
            values: 数值列表
            method: 检测方法 ('iqr' 或 'zscore')
            
        Returns:
            异常值列表
        """
        if not values:
            return []
        
        # 过滤 None 值
        valid_values = [v for v in values if v is not None]
        if not valid_values:
            return []
        
        method = method.lower()
        
        if method == "iqr":
            # 四分位距法
            q1, q2, q3, iqr = calculate_quartiles(valid_values)
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            
            outliers = [v for v in valid_values if v < lower_bound or v > upper_bound]
            
        elif method == "zscore":
            # Z分数法
            if len(valid_values) < 2:
                return []
            
            mean = calculate_mean(valid_values)
            std = calculate_std(valid_values)
            
            if std == 0:
                return []
            
            # Z分数 > 3 或 < -3 视为异常值
            outliers = [v for v in valid_values if abs((v - mean) / std) > 3]
            
        else:
            raise ValueError(f"不支持的异常值检测方法: {method}，支持 'iqr' 和 'zscore'")
        
        return outliers
