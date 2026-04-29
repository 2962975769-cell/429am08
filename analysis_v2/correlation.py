#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
相关性分析模块 - 实现皮尔逊、斯皮尔曼等相关系数
"""

from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum
import math

from core.exceptions import (
    InsufficientDataException,
    AnalysisException,
    InvalidRangeException
)

# 尝试导入 scipy（可选）
try:
    from scipy.stats import pearsonr, spearmanr, kendalltau
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False
    print("提示: 未安装 scipy，将使用内置实现。推荐运行: pip install scipy")


class CorrelationStrength(Enum):
    """相关性强度枚举"""
    NONE = "无"
    VERY_WEAK = "极弱"
    WEAK = "弱"
    MODERATE = "中等"
    STRONG = "强"
    VERY_STRONG = "极强"


class CorrelationDirection(Enum):
    """相关性方向枚举"""
    POSITIVE = "正相关"
    NEGATIVE = "负相关"
    NONE = "无相关"


@dataclass
class CorrelationResult:
    """相关性分析结果"""
    correlation: float  # 相关系数
    p_value: float     # P值
    sample_size: int   # 样本量
    method: str        # 分析方法
    
    @property
    def strength(self) -> CorrelationStrength:
        """获取相关性强度"""
        abs_corr = abs(self.correlation)
        
        if abs_corr < 0.1:
            return CorrelationStrength.NONE
        elif abs_corr < 0.3:
            return CorrelationStrength.VERY_WEAK
        elif abs_corr < 0.5:
            return CorrelationStrength.WEAK
        elif abs_corr < 0.7:
            return CorrelationStrength.MODERATE
        elif abs_corr < 0.9:
            return CorrelationStrength.STRONG
        else:
            return CorrelationStrength.VERY_STRONG
    
    @property
    def direction(self) -> CorrelationDirection:
        """获取相关性方向"""
        if self.correlation > 0.1:
            return CorrelationDirection.POSITIVE
        elif self.correlation < -0.1:
            return CorrelationDirection.NEGATIVE
        else:
            return CorrelationDirection.NONE
    
    @property
    def is_significant(self) -> bool:
        """检查是否统计显著（P < 0.05）"""
        return self.p_value < 0.05
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "correlation": round(self.correlation, 4),
            "p_value": round(self.p_value, 6) if self.p_value is not None else None,
            "sample_size": self.sample_size,
            "method": self.method,
            "strength": self.strength.value,
            "direction": self.direction.value,
            "is_significant": self.is_significant
        }
    
    def get_interpretation(self) -> str:
        """获取解释文本"""
        if self.sample_size < 5:
            return f"样本量不足（{self.sample_size}个数据点），无法进行可靠的相关性分析。建议收集更多数据。"
        
        interpretation = f"根据 {self.sample_size} 个数据点的{self.method}相关性分析：\n"
        interpretation += f"  相关系数: {self.correlation:.4f}\n"
        interpretation += f"  P值: {self.p_value:.6f}\n"
        interpretation += f"  强度: {self.strength.value}\n"
        interpretation += f"  方向: {self.direction.value}\n"
        interpretation += f"  统计显著性: {'显著' if self.is_significant else '不显著'} (P < 0.05)\n"
        
        # 添加详细解释
        if self.direction == CorrelationDirection.POSITIVE:
            if self.strength in [CorrelationStrength.STRONG, CorrelationStrength.VERY_STRONG]:
                interpretation += "\n  解释: 存在强正相关关系，意味着一个变量增加时，另一个变量也倾向于增加。"
            elif self.strength == CorrelationStrength.MODERATE:
                interpretation += "\n  解释: 存在中等正相关关系。"
            elif self.strength in [CorrelationStrength.WEAK, CorrelationStrength.VERY_WEAK]:
                interpretation += "\n  解释: 存在弱正相关关系，相关性不明显。"
        elif self.direction == CorrelationDirection.NEGATIVE:
            if self.strength in [CorrelationStrength.STRONG, CorrelationStrength.VERY_STRONG]:
                interpretation += "\n  解释: 存在强负相关关系，意味着一个变量增加时，另一个变量倾向于减少。"
            elif self.strength == CorrelationStrength.MODERATE:
                interpretation += "\n  解释: 存在中等负相关关系。"
            elif self.strength in [CorrelationStrength.WEAK, CorrelationStrength.VERY_WEAK]:
                interpretation += "\n  解释: 存在弱负相关关系，相关性不明显。"
        else:
            interpretation += "\n  解释: 几乎不存在线性相关关系。"
        
        if not self.is_significant and self.sample_size >= 5:
            interpretation += "\n  注意: 这个相关性在统计学上不显著（P >= 0.05），可能是由于随机波动造成的。"
            interpretation += "  建议收集更多数据以获得更可靠的结果。"
        
        return interpretation


def calculate_mean(values: List[float]) -> float:
    """
    计算平均值
    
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
    return sum(values) / len(values)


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
    
    mean = calculate_mean(values)
    variance = sum((x - mean) ** 2 for x in values) / (len(values) - ddof)
    
    return math.sqrt(variance)


def calculate_covariance(x: List[float], y: List[float]) -> float:
    """
    计算协方差
    
    Args:
        x: 第一组数据
        y: 第二组数据
        
    Returns:
        协方差
    """
    if len(x) != len(y):
        raise AnalysisException(
            message="两组数据长度必须相等",
            analysis_type="covariance"
        )
    
    if len(x) < 2:
        raise InsufficientDataException(
            required=2,
            available=len(x),
            message="计算协方差需要至少2个数据点"
        )
    
    mean_x = calculate_mean(x)
    mean_y = calculate_mean(y)
    
    covariance = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y)) / (len(x) - 1)
    
    return covariance


class PearsonCorrelation:
    """
    皮尔逊相关系数计算
    适用于线性相关、正态分布的连续变量
    """
    
    @staticmethod
    def calculate(x: List[float], y: List[float]) -> CorrelationResult:
        """
        计算皮尔逊相关系数
        
        Args:
            x: 第一组数据
            y: 第二组数据
            
        Returns:
            相关性结果
        """
        if len(x) != len(y):
            raise AnalysisException(
                message="两组数据长度必须相等",
                analysis_type="pearson_correlation"
            )
        
        n = len(x)
        
        if n < 3:
            raise InsufficientDataException(
                required=3,
                available=n,
                message="皮尔逊相关性分析需要至少3个数据点"
            )
        
        # 过滤掉None值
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
        
        # 优先使用 scipy（如果有）
        if HAS_SCIPY:
            try:
                corr, p_value = pearsonr(x_valid, y_valid)
                return CorrelationResult(
                    correlation=corr,
                    p_value=p_value,
                    sample_size=n_valid,
                    method="皮尔逊相关系数 (scipy)"
                )
            except Exception:
                # 如果 scipy 失败，使用内置实现
                pass
        
        # 内置实现
        try:
            mean_x = calculate_mean(x_valid)
            mean_y = calculate_mean(y_valid)
            
            # 计算分子和分母
            numerator = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x_valid, y_valid))
            
            ss_x = sum((xi - mean_x) ** 2 for xi in x_valid)
            ss_y = sum((yi - mean_y) ** 2 for yi in y_valid)
            
            denominator = math.sqrt(ss_x * ss_y)
            
            if denominator == 0:
                # 完全没有变异
                return CorrelationResult(
                    correlation=0.0,
                    p_value=1.0,
                    sample_size=n_valid,
                    method="皮尔逊相关系数"
                )
            
            corr = numerator / denominator
            
            # 限制在 [-1, 1] 范围内
            corr = max(-1.0, min(1.0, corr))
            
            # 近似计算 P值（使用 t 分布近似）
            # t = r * sqrt((n-2) / (1-r^2))
            if abs(corr) >= 1.0:
                p_value = 0.0
            else:
                t_stat = corr * math.sqrt((n_valid - 2) / (1 - corr ** 2))
                
                # 使用正态分布近似（简化版）
                # 实际应该使用 t 分布
                p_value = 2 * (1 - PearsonCorrelation._norm_cdf(abs(t_stat)))
            
            return CorrelationResult(
                correlation=corr,
                p_value=p_value,
                sample_size=n_valid,
                method="皮尔逊相关系数"
            )
            
        except Exception as e:
            raise AnalysisException(
                message=f"计算皮尔逊相关系数失败: {str(e)}",
                analysis_type="pearson_correlation",
                original_exception=e
            )
    
    @staticmethod
    def _norm_cdf(x: float) -> float:
        """
        标准正态分布的累积分布函数（近似）
        
        Args:
            x: Z分数
            
        Returns:
            累积概率
        """
        # 使用误差函数近似
        return (1.0 + math.erf(x / math.sqrt(2.0))) / 2.0


class SpearmanCorrelation:
    """
    斯皮尔曼等级相关系数计算
    适用于非线性相关、非正态分布、有序分类变量
    """
    
    @staticmethod
    def calculate(x: List[float], y: List[float]) -> CorrelationResult:
        """
        计算斯皮尔曼等级相关系数
        
        Args:
            x: 第一组数据
            y: 第二组数据
            
        Returns:
            相关性结果
        """
        if len(x) != len(y):
            raise AnalysisException(
                message="两组数据长度必须相等",
                analysis_type="spearman_correlation"
            )
        
        n = len(x)
        
        if n < 3:
            raise InsufficientDataException(
                required=3,
                available=n,
                message="斯皮尔曼相关性分析需要至少3个数据点"
            )
        
        # 过滤掉None值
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
        
        # 优先使用 scipy
        if HAS_SCIPY:
            try:
                corr, p_value = spearmanr(x_valid, y_valid)
                return CorrelationResult(
                    correlation=corr,
                    p_value=p_value,
                    sample_size=n_valid,
                    method="斯皮尔曼等级相关系数 (scipy)"
                )
            except Exception:
                pass
        
        # 内置实现：使用皮尔逊计算秩次的相关性
        try:
            # 将数据转换为秩次
            x_ranks = SpearmanCorrelation._get_ranks(x_valid)
            y_ranks = SpearmanCorrelation._get_ranks(y_valid)
            
            # 对秩次计算皮尔逊相关系数
            mean_x = calculate_mean(x_ranks)
            mean_y = calculate_mean(y_ranks)
            
            numerator = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x_ranks, y_ranks))
            
            ss_x = sum((xi - mean_x) ** 2 for xi in x_ranks)
            ss_y = sum((yi - mean_y) ** 2 for yi in y_ranks)
            
            denominator = math.sqrt(ss_x * ss_y)
            
            if denominator == 0:
                return CorrelationResult(
                    correlation=0.0,
                    p_value=1.0,
                    sample_size=n_valid,
                    method="斯皮尔曼等级相关系数"
                )
            
            corr = numerator / denominator
            corr = max(-1.0, min(1.0, corr))
            
            # 近似计算 P值
            if abs(corr) >= 1.0:
                p_value = 0.0
            else:
                t_stat = corr * math.sqrt((n_valid - 2) / (1 - corr ** 2))
                p_value = 2 * (1 - PearsonCorrelation._norm_cdf(abs(t_stat)))
            
            return CorrelationResult(
                correlation=corr,
                p_value=p_value,
                sample_size=n_valid,
                method="斯皮尔曼等级相关系数"
            )
            
        except Exception as e:
            raise AnalysisException(
                message=f"计算斯皮尔曼相关系数失败: {str(e)}",
                analysis_type="spearman_correlation",
                original_exception=e
            )
    
    @staticmethod
    def _get_ranks(values: List[float]) -> List[float]:
        """
        计算秩次（处理并列值）
        
        Args:
            values: 数值列表
            
        Returns:
            秩次列表
        """
        # 创建 (值, 原始索引) 对
        indexed = [(value, i) for i, value in enumerate(values)]
        
        # 按值排序
        indexed.sort(key=lambda x: x[0])
        
        ranks = [0.0] * len(values)
        
        # 处理并列值
        i = 0
        while i < len(indexed):
            current_value = indexed[i][0]
            # 找到所有相同值的位置
            j = i
            while j + 1 < len(indexed) and indexed[j + 1][0] == current_value:
                j += 1
            
            # 计算平均秩次
            # 秩次从1开始
            avg_rank = (i + 1 + j + 1) / 2.0
            
            # 分配秩次
            for k in range(i, j + 1):
                original_index = indexed[k][1]
                ranks[original_index] = avg_rank
            
            i = j + 1
        
        return ranks


def calculate_correlation(
    x: List[float],
    y: List[float],
    method: str = "pearson"
) -> CorrelationResult:
    """
    便捷函数：计算相关性
    
    Args:
        x: 第一组数据
        y: 第二组数据
        method: 方法 ('pearson' 或 'spearman')
        
    Returns:
        相关性结果
    """
    method = method.lower()
    
    if method == "pearson":
        return PearsonCorrelation.calculate(x, y)
    elif method == "spearman":
        return SpearmanCorrelation.calculate(x, y)
    else:
        raise ValueError(f"不支持的相关性方法: {method}，支持 'pearson' 和 'spearman'")


def interpret_correlation(result: CorrelationResult) -> str:
    """
    便捷函数：解释相关性结果
    
    Args:
        result: 相关性结果
        
    Returns:
        解释文本
    """
    return result.get_interpretation()


class CorrelationAnalyzer:
    """
    相关性分析器
    提供多种相关性分析方法
    """
    
    @staticmethod
    def analyze_sleep_vs_next_day_heart_rate(
        sleep_durations: List[float],
        next_day_heart_rates: List[float]
    ) -> Dict[str, Any]:
        """
        分析睡眠时长与次日静息心率的相关性
        
        Args:
            sleep_durations: 睡眠时长列表（小时）
            next_day_heart_rates: 次日静息心率列表
            
        Returns:
            分析结果字典
        """
        if len(sleep_durations) != len(next_day_heart_rates):
            raise AnalysisException(
                message="睡眠数据和心率数据长度不匹配",
                analysis_type="sleep_heart_rate_correlation"
            )
        
        # 皮尔逊相关系数（线性关系）
        pearson_result = PearsonCorrelation.calculate(sleep_durations, next_day_heart_rates)
        
        # 斯皮尔曼等级相关系数（单调关系）
        spearman_result = SpearmanCorrelation.calculate(sleep_durations, next_day_heart_rates)
        
        # 生成洞察
        insights = []
        
        # 检查负相关（更好的睡眠 = 更低的心率）
        if pearson_result.direction == CorrelationDirection.NEGATIVE:
            if pearson_result.strength in [CorrelationStrength.STRONG, CorrelationStrength.VERY_STRONG]:
                insights.append({
                    "type": "positive_findings",
                    "title": "睡眠对心率的积极影响显著",
                    "message": f"您的数据显示睡眠时长与次日静息心率之间存在{pearson_result.strength.value}负相关。"
                              f"这意味着更长的睡眠时间与更低的静息心率相关联。",
                    "recommendation": "建议继续保持充足的睡眠，这对心血管健康非常有益。"
                                      f"目标是每晚7-9小时的优质睡眠。"
                })
            elif pearson_result.strength == CorrelationStrength.MODERATE:
                insights.append({
                    "type": "moderate_findings",
                    "title": "睡眠与心率存在中等关联",
                    "message": f"您的数据显示睡眠时长与次日静息心率之间存在中等程度的负相关。",
                    "recommendation": "建议尝试延长睡眠时间或改善睡眠质量，"
                                      "观察是否能进一步降低静息心率。"
                })
        elif pearson_result.direction == CorrelationDirection.POSITIVE:
            insights.append({
                "type": "warning",
                "title": "睡眠与心率关系异常",
                "message": f"您的数据显示睡眠时长增加与心率升高相关（{pearson_result.strength.value}正相关）。"
                          f"这可能表明睡眠质量不佳或存在其他因素影响。",
                "recommendation": "建议关注睡眠质量而非单纯时长。"
                                  "可以尝试改善睡眠环境、建立规律作息。"
                                  "如果这种情况持续，建议咨询医生。"
            })
        
        if not pearson_result.is_significant and len(sleep_durations) >= 5:
            insights.append({
                "type": "note",
                "title": "建议收集更多数据",
                "message": "当前的相关性在统计学上不显著，可能是由于数据量或随机波动造成的。",
                "recommendation": "建议继续记录数据，收集更多样本后再进行分析，"
                                  "结果会更可靠。"
            })
        
        return {
            "pearson": pearson_result.to_dict(),
            "spearman": spearman_result.to_dict(),
            "sample_size": len(sleep_durations),
            "insights": insights,
            "interpretation_pearson": pearson_result.get_interpretation(),
            "interpretation_spearman": spearman_result.get_interpretation()
        }
    
    @staticmethod
    def analyze_activity_vs_heart_rate(
        activity_durations: List[float],
        heart_rates: List[float]
    ) -> Dict[str, Any]:
        """
        分析运动与心率的相关性
        
        Args:
            activity_durations: 运动时长列表（分钟）
            heart_rates: 心率列表
            
        Returns:
            分析结果字典
        """
        pearson_result = PearsonCorrelation.calculate(activity_durations, heart_rates)
        spearman_result = SpearmanCorrelation.calculate(activity_durations, heart_rates)
        
        insights = []
        
        # 运动通常与平均心率正相关（正常生理反应）
        if pearson_result.direction == CorrelationDirection.POSITIVE:
            insights.append({
                "type": "normal",
                "title": "运动对心率的影响正常",
                "message": f"运动时长与心率之间存在{pearson_result.strength.value}正相关。"
                          f"这是正常的生理反应，表明运动在有效刺激心血管系统。",
                "recommendation": "继续保持规律运动，但注意监测运动强度，避免过度疲劳。"
            })
        
        # 如果是负相关，可能表示健身水平提高
        elif pearson_result.direction == CorrelationDirection.NEGATIVE:
            if pearson_result.strength in [CorrelationStrength.STRONG, CorrelationStrength.MODERATE]:
                insights.append({
                    "type": "positive_findings",
                    "title": "运动可能提高了心肺功能",
                    "message": f"您的数据显示更长时间的运动与更低的心率相关（{pearson_result.strength.value}负相关）。"
                              f"这可能表明您的心肺功能在提高，身体对运动的适应能力增强。",
                    "recommendation": "这是积极的信号！继续保持规律运动，"
                                      "您的心肺功能可能会继续改善。"
                })
        
        return {
            "pearson": pearson_result.to_dict(),
            "spearman": spearman_result.to_dict(),
            "sample_size": len(activity_durations),
            "insights": insights,
            "interpretation": pearson_result.get_interpretation()
        }
