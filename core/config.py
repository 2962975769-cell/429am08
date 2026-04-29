#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块 - 统一管理应用程序配置
"""

import os
import json
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from pathlib import Path
from datetime import timedelta

from core.exceptions import ConfigurationException


@dataclass
class DatabaseConfig:
    """数据库配置"""
    
    path: str = "health_data.db"
    echo: bool = False
    pool_size: int = 5
    max_overflow: int = 10
    connection_timeout: int = 30
    
    def get_connection_string(self) -> str:
        """获取数据库连接字符串"""
        return f"sqlite:///{self.path}"


@dataclass
class APIConfig:
    """API配置"""
    
    # Apple Health配置
    apple_health: Dict[str, Any] = field(default_factory=lambda: {
        "enabled": False,
        "bundle_id": "",
        "auth_url": "",
        "token_url": "",
        "scopes": ["sleep", "activity", "heart_rate"]
    })
    
    # Google Fit配置
    google_fit: Dict[str, Any] = field(default_factory=lambda: {
        "enabled": False,
        "client_id": "",
        "client_secret": "",
        "auth_url": "https://accounts.google.com/o/oauth2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
        "scopes": [
            "https://www.googleapis.com/auth/fitness.activity.read",
            "https://www.googleapis.com/auth/fitness.heart_rate.read",
            "https://www.googleapis.com/auth/fitness.sleep.read"
        ]
    })
    
    # 通用API设置
    timeout: int = 30
    max_retries: int = 3
    retry_delay: int = 5


@dataclass
class SecurityConfig:
    """安全配置"""
    
    # 密码哈希配置
    password_hash_rounds: int = 12
    password_salt_length: int = 32
    
    # JWT配置
    jwt_secret: str = ""
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 7
    
    # 会话配置
    session_cookie_name: str = "hd_session"
    session_cookie_secure: bool = True
    session_cookie_httponly: bool = True
    
    # CORS配置
    cors_allowed_origins: List[str] = field(default_factory=lambda: ["*"])
    cors_allowed_methods: List[str] = field(default_factory=lambda: ["GET", "POST", "PUT", "DELETE", "OPTIONS"])
    cors_allowed_headers: List[str] = field(default_factory=lambda: ["*"])


@dataclass
class AnalysisConfig:
    """分析配置"""
    
    # 最小数据要求
    min_data_points_for_correlation: int = 5
    min_data_points_for_prediction: int = 30
    
    # 相关性阈值
    strong_correlation_threshold: float = 0.7
    moderate_correlation_threshold: float = 0.5
    weak_correlation_threshold: float = 0.3
    
    # 统计显著性水平
    significance_level: float = 0.05
    
    # 机器学习配置
    ml_model_save_path: str = "models"
    ml_default_model_type: str = "random_forest"
    ml_training_test_split: float = 0.2
    ml_random_state: int = 42
    
    # 预测配置
    prediction_days_ahead: int = 7
    prediction_confidence_level: float = 0.95


@dataclass
class ReportConfig:
    """报告配置"""
    
    # 报告模板路径
    template_path: str = "templates"
    
    # 默认报告类型
    default_report_type: str = "weekly"
    
    # 报告格式
    supported_formats: List[str] = field(default_factory=lambda: ["txt", "html", "pdf"])
    default_format: str = "txt"
    
    # 周报告设置
    weekly_report_start_day: int = 0  # 0 = 周一, 6 = 周日
    weekly_report_days: int = 7
    
    # 图表设置
    chart_dpi: int = 150
    chart_format: str = "png"
    chart_figsize: tuple = (12, 8)
    
    # 语言设置
    default_language: str = "zh_CN"


@dataclass
class LoggingConfig:
    """日志配置"""
    
    # 日志级别
    level: str = "INFO"
    
    # 日志格式
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format: str = "%Y-%m-%d %H:%M:%S"
    
    # 文件日志
    file_enabled: bool = True
    file_path: str = "logs"
    file_name: str = "health_dashboard.log"
    file_max_size: int = 10 * 1024 * 1024  # 10MB
    file_backup_count: int = 5
    
    # 控制台日志
    console_enabled: bool = True
    
    # 日志轮转
    rotation_enabled: bool = True


@dataclass
class WebConfig:
    """Web应用配置"""
    
    # 服务器设置
    host: str = "0.0.0.0"
    port: int = 5000
    debug: bool = False
    secret_key: str = ""
    
    # 静态文件
    static_folder: str = "static"
    template_folder: str = "templates"
    
    # 会话设置
    session_type: str = "filesystem"
    session_dir: str = "flask_session"
    session_permanent: bool = True
    session_lifetime: timedelta = field(default_factory=lambda: timedelta(days=1))
    
    # 上传设置
    max_content_length: int = 16 * 1024 * 1024  # 16MB
    allowed_upload_extensions: List[str] = field(
        default_factory=lambda: [".csv", ".json", ".txt"]
    )


@dataclass
class Settings:
    """主配置类"""
    
    # 应用信息
    app_name: str = "个人健康数据仪表盘"
    app_version: str = "2.0.0"
    app_description: str = "跨维度健康数据分析与可视化平台"
    
    # 环境
    environment: str = "development"  # development, testing, production
    
    # 时区
    timezone: str = "Asia/Shanghai"
    
    # 各模块配置
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    api: APIConfig = field(default_factory=APIConfig)
    security: SecurityConfig = field(default_factory=SecurityConfig)
    analysis: AnalysisConfig = field(default_factory=AnalysisConfig)
    report: ReportConfig = field(default_factory=ReportConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    web: WebConfig = field(default_factory=WebConfig)
    
    # 功能开关
    features: Dict[str, bool] = field(default_factory=lambda: {
        "user_registration": True,
        "api_integration": False,
        "machine_learning": True,
        "web_interface": True,
        "cli_interface": True,
        "data_export": True,
        "report_generation": True,
        "chart_generation": True
    })
    
    # 默认用户设置
    default_user_settings: Dict[str, Any] = field(default_factory=lambda: {
        "language": "zh_CN",
        "theme": "light",
        "notifications_enabled": True,
        "weekly_report_enabled": True,
        "weekly_report_day": 0,  # 周一
        "sleep_target_hours": 7.5,
        "steps_target": 10000,
        "calories_target": 300
    })
    
    @classmethod
    def from_env(cls) -> 'Settings':
        """
        从环境变量加载配置
        
        Returns:
            配置对象
        """
        settings = cls()
        
        # 应用设置
        if os.getenv("HD_APP_NAME"):
            settings.app_name = os.getenv("HD_APP_NAME")
        
        if os.getenv("HD_ENVIRONMENT"):
            settings.environment = os.getenv("HD_ENVIRONMENT")
        
        # 数据库设置
        if os.getenv("HD_DB_PATH"):
            settings.database.path = os.getenv("HD_DB_PATH")
        
        # Web设置
        if os.getenv("HD_WEB_HOST"):
            settings.web.host = os.getenv("HD_WEB_HOST")
        
        if os.getenv("HD_WEB_PORT"):
            try:
                settings.web.port = int(os.getenv("HD_WEB_PORT"))
            except ValueError:
                pass
        
        if os.getenv("HD_WEB_DEBUG"):
            settings.web.debug = os.getenv("HD_WEB_DEBUG").lower() in ["true", "1", "yes"]
        
        if os.getenv("HD_SECRET_KEY"):
            settings.web.secret_key = os.getenv("HD_SECRET_KEY")
            settings.security.jwt_secret = os.getenv("HD_SECRET_KEY")
        
        # 功能开关
        for key in settings.features.keys():
            env_key = f"HD_FEATURE_{key.upper()}"
            if os.getenv(env_key):
                settings.features[key] = os.getenv(env_key).lower() in ["true", "1", "yes"]
        
        return settings
    
    @classmethod
    def from_file(cls, config_path: str) -> 'Settings':
        """
        从配置文件加载配置
        
        Args:
            config_path: 配置文件路径
        
        Returns:
            配置对象
        
        Raises:
            ConfigurationException: 当配置文件不存在或格式错误时
        """
        if not os.path.exists(config_path):
            raise ConfigurationException(
                message=f"配置文件不存在: {config_path}",
                config_key="config_path"
            )
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            # 创建默认配置
            settings = cls()
            
            # 更新配置
            def update_from_dict(obj, data):
                for key, value in data.items():
                    if hasattr(obj, key):
                        if isinstance(value, dict) and hasattr(getattr(obj, key), '__dict__'):
                            update_from_dict(getattr(obj, key), value)
                        else:
                            setattr(obj, key, value)
            
            update_from_dict(settings, config_data)
            
            return settings
            
        except json.JSONDecodeError as e:
            raise ConfigurationException(
                message=f"配置文件格式错误: {str(e)}",
                config_key="json_parse",
                original_exception=e
            )
        except Exception as e:
            raise ConfigurationException(
                message=f"加载配置文件失败: {str(e)}",
                config_key="load_file",
                original_exception=e
            )
    
    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典
        
        Returns:
            字典表示
        """
        def obj_to_dict(obj):
            if hasattr(obj, '__dict__'):
                result = {}
                for key, value in obj.__dict__.items():
                    if not key.startswith('_'):
                        if hasattr(value, '__dict__'):
                            result[key] = obj_to_dict(value)
                        else:
                            result[key] = value
                return result
            return obj
        
        return obj_to_dict(self)
    
    def save_to_file(self, config_path: str) -> bool:
        """
        保存配置到文件
        
        Args:
            config_path: 配置文件路径
        
        Returns:
            是否保存成功
        
        Raises:
            ConfigurationException: 当保存失败时
        """
        try:
            # 确保目录存在
            config_dir = os.path.dirname(config_path)
            if config_dir and not os.path.exists(config_dir):
                os.makedirs(config_dir, exist_ok=True)
            
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(self.to_dict(), f, indent=2, ensure_ascii=False, default=str)
            
            return True
            
        except Exception as e:
            raise ConfigurationException(
                message=f"保存配置文件失败: {str(e)}",
                config_key="save_file",
                original_exception=e
            )
    
    def is_production(self) -> bool:
        """检查是否为生产环境"""
        return self.environment.lower() == "production"
    
    def is_development(self) -> bool:
        """检查是否为开发环境"""
        return self.environment.lower() == "development"
    
    def is_testing(self) -> bool:
        """检查是否为测试环境"""
        return self.environment.lower() == "testing"


# 全局配置实例
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """
    获取全局配置实例
    
    Returns:
        配置对象
    """
    global _settings
    
    if _settings is None:
        # 尝试从配置文件加载
        config_paths = [
            "config.json",
            "config/config.json",
            os.path.expanduser("~/.health_dashboard/config.json"),
            "/etc/health_dashboard/config.json"
        ]
        
        for config_path in config_paths:
            if os.path.exists(config_path):
                try:
                    _settings = Settings.from_file(config_path)
                    break
                except Exception:
                    continue
        
        # 如果没有配置文件，使用环境变量和默认值
        if _settings is None:
            _settings = Settings.from_env()
        
        # 确保必需的密钥已设置
        if not _settings.web.secret_key:
            if _settings.is_development():
                # 开发环境生成临时密钥
                import secrets
                _settings.web.secret_key = secrets.token_urlsafe(32)
                _settings.security.jwt_secret = _settings.web.secret_key
            else:
                raise ConfigurationException(
                    message="生产环境必须设置HD_SECRET_KEY环境变量",
                    config_key="secret_key"
                )
    
    return _settings


def reload_settings() -> Settings:
    """
    重新加载配置
    
    Returns:
        新的配置对象
    """
    global _settings
    _settings = None
    return get_settings()
