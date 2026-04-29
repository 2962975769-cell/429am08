#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
核心异常类 - 统一异常处理机制
"""

from typing import Optional, Dict, Any


class HealthDashboardException(Exception):
    """健康仪表盘基础异常类"""
    
    def __init__(
        self, 
        message: str = "健康仪表盘发生未知错误",
        error_code: str = "UNKNOWN_ERROR",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.original_exception = original_exception
    
    def __str__(self) -> str:
        base = f"[{self.error_code}] {self.message}"
        if self.details:
            base += f" | 详情: {self.details}"
        if self.original_exception:
            base += f" | 原始异常: {type(self.original_exception).__name__}: {str(self.original_exception)}"
        return base
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "error_code": self.error_code,
            "message": self.message,
            "details": self.details,
            "original_exception": str(self.original_exception) if self.original_exception else None
        }


class DatabaseException(HealthDashboardException):
    """数据库操作异常"""
    
    def __init__(
        self,
        message: str = "数据库操作失败",
        operation: str = "unknown",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code="DATABASE_ERROR",
            details={"operation": operation, **(details or {})},
            original_exception=original_exception
        )


class ConnectionException(DatabaseException):
    """数据库连接异常"""
    
    def __init__(
        self,
        message: str = "数据库连接失败",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            operation="connection",
            details=details,
            original_exception=original_exception
        )
        self.error_code = "CONNECTION_ERROR"


class QueryException(DatabaseException):
    """数据库查询异常"""
    
    def __init__(
        self,
        message: str = "数据库查询执行失败",
        query: str = "unknown",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            operation="query",
            details={"query": query, **(details or {})},
            original_exception=original_exception
        )
        self.error_code = "QUERY_ERROR"


class DataValidationException(HealthDashboardException):
    """数据验证异常"""
    
    def __init__(
        self,
        message: str = "数据验证失败",
        field: str = "unknown",
        value: Any = None,
        validation_rule: str = "unknown",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code="VALIDATION_ERROR",
            details={
                "field": field,
                "value": str(value) if value is not None else None,
                "validation_rule": validation_rule,
                **(details or {})
            },
            original_exception=original_exception
        )
        self.field = field
        self.value = value
        self.validation_rule = validation_rule


class InvalidDateException(DataValidationException):
    """无效日期异常"""
    
    def __init__(
        self,
        date_value: str,
        message: str = "无效的日期格式",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            field="date",
            value=date_value,
            validation_rule="date_format",
            details=details,
            original_exception=original_exception
        )
        self.error_code = "INVALID_DATE"


class InvalidRangeException(DataValidationException):
    """数值范围异常"""
    
    def __init__(
        self,
        field: str,
        value: Any,
        min_value: Any,
        max_value: Any,
        message: str = "数值超出有效范围",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            field=field,
            value=value,
            validation_rule="range",
            details={"min": min_value, "max": max_value, **(details or {})},
            original_exception=original_exception
        )
        self.error_code = "OUT_OF_RANGE"
        self.min_value = min_value
        self.max_value = max_value


class FileOperationException(HealthDashboardException):
    """文件操作异常"""
    
    def __init__(
        self,
        message: str = "文件操作失败",
        file_path: str = "unknown",
        operation: str = "unknown",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code="FILE_ERROR",
            details={
                "file_path": file_path,
                "operation": operation,
                **(details or {})
            },
            original_exception=original_exception
        )
        self.file_path = file_path
        self.operation = operation


class FileNotFoundException(FileOperationException):
    """文件未找到异常"""
    
    def __init__(
        self,
        file_path: str,
        message: str = "文件不存在",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            file_path=file_path,
            operation="read",
            details=details,
            original_exception=original_exception
        )
        self.error_code = "FILE_NOT_FOUND"


class InvalidFileFormatException(FileOperationException):
    """无效文件格式异常"""
    
    def __init__(
        self,
        file_path: str,
        expected_format: str,
        message: str = "文件格式无效",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            file_path=file_path,
            operation="parse",
            details={"expected_format": expected_format, **(details or {})},
            original_exception=original_exception
        )
        self.error_code = "INVALID_FILE_FORMAT"
        self.expected_format = expected_format


class UserNotFoundException(HealthDashboardException):
    """用户未找到异常"""
    
    def __init__(
        self,
        user_id: int,
        message: str = "用户不存在",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code="USER_NOT_FOUND",
            details={"user_id": user_id, **(details or {})},
            original_exception=original_exception
        )
        self.user_id = user_id


class APIIntegrationException(HealthDashboardException):
    """API集成异常"""
    
    def __init__(
        self,
        message: str = "API集成失败",
        api_name: str = "unknown",
        endpoint: str = "unknown",
        status_code: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code="API_ERROR",
            details={
                "api_name": api_name,
                "endpoint": endpoint,
                "status_code": status_code,
                **(details or {})
            },
            original_exception=original_exception
        )
        self.api_name = api_name
        self.endpoint = endpoint
        self.status_code = status_code


class AppleHealthException(APIIntegrationException):
    """Apple Health API异常"""
    
    def __init__(
        self,
        message: str = "Apple Health API调用失败",
        **kwargs
    ):
        super().__init__(
            message=message,
            api_name="Apple Health",
            **kwargs
        )
        self.error_code = "APPLE_HEALTH_ERROR"


class GoogleFitException(APIIntegrationException):
    """Google Fit API异常"""
    
    def __init__(
        self,
        message: str = "Google Fit API调用失败",
        **kwargs
    ):
        super().__init__(
            message=message,
            api_name="Google Fit",
            **kwargs
        )
        self.error_code = "GOOGLE_FIT_ERROR"


class AnalysisException(HealthDashboardException):
    """分析异常"""
    
    def __init__(
        self,
        message: str = "数据分析失败",
        analysis_type: str = "unknown",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code="ANALYSIS_ERROR",
            details={
                "analysis_type": analysis_type,
                **(details or {})
            },
            original_exception=original_exception
        )
        self.analysis_type = analysis_type


class InsufficientDataException(AnalysisException):
    """数据不足异常"""
    
    def __init__(
        self,
        required: int,
        available: int,
        message: str = "数据量不足，无法进行分析",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            analysis_type="insufficient_data",
            details={
                "required": required,
                "available": available,
                **(details or {})
            },
            original_exception=original_exception
        )
        self.error_code = "INSUFFICIENT_DATA"
        self.required = required
        self.available = available


class ModelTrainingException(AnalysisException):
    """模型训练异常"""
    
    def __init__(
        self,
        message: str = "机器学习模型训练失败",
        model_type: str = "unknown",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            analysis_type="model_training",
            details={
                "model_type": model_type,
                **(details or {})
            },
            original_exception=original_exception
        )
        self.error_code = "MODEL_TRAINING_ERROR"
        self.model_type = model_type


class PredictionException(AnalysisException):
    """预测异常"""
    
    def __init__(
        self,
        message: str = "预测失败",
        prediction_type: str = "unknown",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            analysis_type="prediction",
            details={
                "prediction_type": prediction_type,
                **(details or {})
            },
            original_exception=original_exception
        )
        self.error_code = "PREDICTION_ERROR"
        self.prediction_type = prediction_type


class ReportGenerationException(HealthDashboardException):
    """报告生成异常"""
    
    def __init__(
        self,
        message: str = "报告生成失败",
        report_type: str = "unknown",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code="REPORT_ERROR",
            details={
                "report_type": report_type,
                **(details or {})
            },
            original_exception=original_exception
        )
        self.report_type = report_type


class TemplateNotFoundException(ReportGenerationException):
    """模板未找到异常"""
    
    def __init__(
        self,
        template_name: str,
        message: str = "报告模板不存在",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            report_type="template",
            details={"template_name": template_name, **(details or {})},
            original_exception=original_exception
        )
        self.error_code = "TEMPLATE_NOT_FOUND"
        self.template_name = template_name


class AuthenticationException(HealthDashboardException):
    """认证异常"""
    
    def __init__(
        self,
        message: str = "认证失败",
        auth_type: str = "unknown",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code="AUTHENTICATION_ERROR",
            details={
                "auth_type": auth_type,
                **(details or {})
            },
            original_exception=original_exception
        )
        self.auth_type = auth_type


class AuthorizationException(HealthDashboardException):
    """授权异常"""
    
    def __init__(
        self,
        message: str = "权限不足",
        required_permission: str = "unknown",
        user_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code="AUTHORIZATION_ERROR",
            details={
                "required_permission": required_permission,
                "user_id": user_id,
                **(details or {})
            },
            original_exception=original_exception
        )
        self.required_permission = required_permission
        self.user_id = user_id


class ConfigurationException(HealthDashboardException):
    """配置异常"""
    
    def __init__(
        self,
        message: str = "配置错误",
        config_key: str = "unknown",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code="CONFIG_ERROR",
            details={
                "config_key": config_key,
                **(details or {})
            },
            original_exception=original_exception
        )
        self.config_key = config_key


class DependencyException(HealthDashboardException):
    """依赖缺失异常"""
    
    def __init__(
        self,
        message: str = "依赖缺失",
        dependency: str = "unknown",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code="DEPENDENCY_ERROR",
            details={
                "dependency": dependency,
                **(details or {})
            },
            original_exception=original_exception
        )
        self.dependency = dependency
