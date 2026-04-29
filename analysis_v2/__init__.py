# 分析引擎 v2
from .correlation import (
    CorrelationAnalyzer,
    PearsonCorrelation,
    SpearmanCorrelation,
    calculate_correlation,
    interpret_correlation
)
from .statistics import (
    StatisticsCalculator,
    calculate_mean,
    calculate_median,
    calculate_std,
    calculate_variance,
    calculate_min_max,
    calculate_percentile
)
from .trend import (
    TrendAnalyzer,
    detect_trend,
    calculate_linear_regression,
    predict_next_value
)
from .insights import (
    InsightGenerator,
    generate_health_insights
)

__all__ = [
    # 相关性分析
    'CorrelationAnalyzer',
    'PearsonCorrelation',
    'SpearmanCorrelation',
    'calculate_correlation',
    'interpret_correlation',
    
    # 统计计算
    'StatisticsCalculator',
    'calculate_mean',
    'calculate_median',
    'calculate_std',
    'calculate_variance',
    'calculate_min_max',
    'calculate_percentile',
    
    # 趋势分析
    'TrendAnalyzer',
    'detect_trend',
    'calculate_linear_regression',
    'predict_next_value',
    
    # 洞察生成
    'InsightGenerator',
    'generate_health_insights'
]
