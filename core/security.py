#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安全模块 - 密码哈希、令牌生成等安全功能
"""

import secrets
import string
from typing import Optional, Tuple
from datetime import datetime, timedelta

from core.exceptions import (
    SecurityException, AuthenticationException,
    DataValidationException
)

# 尝试导入 bcrypt
try:
    import bcrypt
    HAS_BCRYPT = True
except ImportError:
    HAS_BCRYPT = False
    print("警告: 未安装 bcrypt，将使用内置的 hashlib 替代")
    print("建议运行: pip install bcrypt")
    import hashlib
    import base64

# 尝试导入 argon2
try:
    import argon2
    from argon2 import PasswordHasher
    from argon2.exceptions import VerifyMismatchError
    HAS_ARGON2 = True
except ImportError:
    HAS_ARGON2 = False


class PasswordHasher:
    """
    密码哈希器
    支持 bcrypt、argon2 和 fallback 三种哈希方式
    """
    
    # 哈希算法优先级
    PREFERRED_ALGORITHM = "argon2" if HAS_ARGON2 else ("bcrypt" if HAS_BCRYPT else "fallback")
    
    # bcrypt 工作因子
    BCRYPT_ROUNDS = 12
    
    # argon2 参数
    ARGON2_TIME_COST = 3
    ARGON2_MEMORY_COST = 65536  # 64MB
    ARGON2_PARALLELISM = 4
    
    # Fallback 参数
    FALLBACK_ITERATIONS = 100000
    FALLBACK_SALT_LENGTH = 32
    
    def __init__(self, algorithm: Optional[str] = None):
        """
        初始化密码哈希器
        
        Args:
            algorithm: 哈希算法名称 (argon2, bcrypt, fallback)
        """
        if algorithm:
            self.algorithm = algorithm.lower()
        else:
            self.algorithm = self.PREFERRED_ALGORITHM
        
        # 验证算法可用性
        self._validate_algorithm()
        
        # 初始化 argon2 哈希器
        if self.algorithm == "argon2" and HAS_ARGON2:
            self._argon2_hasher = PasswordHasher(
                time_cost=self.ARGON2_TIME_COST,
                memory_cost=self.ARGON2_MEMORY_COST,
                parallelism=self.ARGON2_PARALLELISM
            )
    
    def _validate_algorithm(self):
        """验证算法是否可用"""
        if self.algorithm == "argon2" and not HAS_ARGON2:
            raise SecurityException(
                message="argon2 算法未安装，请运行: pip install argon2-cffi",
                error_code="MISSING_DEPENDENCY"
            )
        
        if self.algorithm == "bcrypt" and not HAS_BCRYPT:
            raise SecurityException(
                message="bcrypt 算法未安装，请运行: pip install bcrypt",
                error_code="MISSING_DEPENDENCY"
            )
    
    def hash(self, password: str) -> str:
        """
        哈希密码
        
        Args:
            password: 明文密码
            
        Returns:
            哈希后的密码字符串
        """
        if not password or not isinstance(password, str):
            raise DataValidationException(
                message="密码不能为空且必须是字符串",
                field="password",
                validation_rule="required"
            )
        
        # 转换为字节
        password_bytes = password.encode('utf-8')
        
        if self.algorithm == "argon2":
            return self._hash_argon2(password_bytes)
        elif self.algorithm == "bcrypt":
            return self._hash_bcrypt(password_bytes)
        else:
            return self._hash_fallback(password_bytes)
    
    def verify(self, password: str, hashed_password: str) -> bool:
        """
        验证密码
        
        Args:
            password: 明文密码
            hashed_password: 哈希后的密码
            
        Returns:
            密码是否匹配
        """
        if not password or not hashed_password:
            return False
        
        password_bytes = password.encode('utf-8')
        
        # 检测哈希算法类型
        if hashed_password.startswith('$argon2'):
            return self._verify_argon2(password_bytes, hashed_password)
        elif hashed_password.startswith('$2b$') or hashed_password.startswith('$2a$'):
            return self._verify_bcrypt(password_bytes, hashed_password)
        elif hashed_password.startswith('$fb$'):
            return self._verify_fallback(password_bytes, hashed_password)
        else:
            # 尝试所有算法
            return self._verify_any(password_bytes, hashed_password)
    
    def _hash_argon2(self, password_bytes: bytes) -> str:
        """使用 argon2 哈希"""
        try:
            return self._argon2_hasher.hash(password_bytes)
        except Exception as e:
            raise SecurityException(
                message="密码哈希失败",
                error_code="HASH_ERROR",
                original_exception=e
            )
    
    def _verify_argon2(self, password_bytes: bytes, hashed_password: str) -> bool:
        """使用 argon2 验证"""
        if not HAS_ARGON2:
            # 如果没有 argon2 但哈希是 argon2 格式，返回 False
            return False
        
        try:
            self._argon2_hasher.verify(hashed_password, password_bytes)
            return True
        except VerifyMismatchError:
            return False
        except Exception as e:
            raise SecurityException(
                message="密码验证失败",
                error_code="VERIFY_ERROR",
                original_exception=e
            )
    
    def _hash_bcrypt(self, password_bytes: bytes) -> str:
        """使用 bcrypt 哈希"""
        try:
            salt = bcrypt.gensalt(rounds=self.BCRYPT_ROUNDS)
            hashed = bcrypt.hashpw(password_bytes, salt)
            return hashed.decode('utf-8')
        except Exception as e:
            raise SecurityException(
                message="密码哈希失败",
                error_code="HASH_ERROR",
                original_exception=e
            )
    
    def _verify_bcrypt(self, password_bytes: bytes, hashed_password: str) -> bool:
        """使用 bcrypt 验证"""
        if not HAS_BCRYPT:
            return False
        
        try:
            hashed_bytes = hashed_password.encode('utf-8')
            return bcrypt.checkpw(password_bytes, hashed_bytes)
        except Exception:
            return False
    
    def _hash_fallback(self, password_bytes: bytes) -> str:
        """使用 fallback 方法哈希（SHA-512 + salt）"""
        try:
            # 生成随机 salt
            salt = secrets.token_bytes(self.FALLBACK_SALT_LENGTH)
            salt_b64 = base64.b64encode(salt).decode('ascii')
            
            # 使用 PBKDF2 哈希
            hashed = hashlib.pbkdf2_hmac(
                'sha512',
                password_bytes,
                salt,
                self.FALLBACK_ITERATIONS
            )
            hashed_b64 = base64.b64encode(hashed).decode('ascii')
            
            # 格式: $fb$iterations$salt$hash
            return f"$fb${self.FALLBACK_ITERATIONS}${salt_b64}${hashed_b64}"
        except Exception as e:
            raise SecurityException(
                message="密码哈希失败",
                error_code="HASH_ERROR",
                original_exception=e
            )
    
    def _verify_fallback(self, password_bytes: bytes, hashed_password: str) -> bool:
        """使用 fallback 方法验证"""
        try:
            # 解析哈希格式: $fb$iterations$salt$hash
            parts = hashed_password.split('$')
            if len(parts) != 5:
                return False
            
            iterations = int(parts[2])
            salt_b64 = parts[3]
            expected_hash_b64 = parts[4]
            
            salt = base64.b64decode(salt_b64)
            expected_hash = base64.b64decode(expected_hash_b64)
            
            # 重新计算哈希
            actual_hash = hashlib.pbkdf2_hmac(
                'sha512',
                password_bytes,
                salt,
                iterations
            )
            
            # 使用恒定时间比较防止时序攻击
            return secrets.compare_digest(actual_hash, expected_hash)
        except Exception:
            return False
    
    def _verify_any(self, password_bytes: bytes, hashed_password: str) -> bool:
        """尝试所有算法验证"""
        # 尝试 argon2
        if HAS_ARGON2 and hashed_password.startswith('$argon2'):
            return self._verify_argon2(password_bytes, hashed_password)
        
        # 尝试 bcrypt
        if HAS_BCRYPT:
            try:
                hashed_bytes = hashed_password.encode('utf-8')
                if bcrypt.checkpw(password_bytes, hashed_bytes):
                    return True
            except Exception:
                pass
        
        # 尝试 fallback
        if hashed_password.startswith('$fb$'):
            return self._verify_fallback(password_bytes, hashed_password)
        
        # 最后尝试纯文本比较（仅用于迁移旧数据）
        # 注意：这是不安全的，应该尽快迁移
        import warnings
        warnings.warn("检测到明文密码，建议立即迁移到安全的哈希算法", DeprecationWarning)
        
        # 使用恒定时间比较
        try:
            return secrets.compare_digest(password_bytes, hashed_password.encode('utf-8'))
        except Exception:
            return False
    
    def needs_rehash(self, hashed_password: str) -> bool:
        """
        检查密码是否需要重新哈希（算法或参数过时）
        
        Args:
            hashed_password: 哈希后的密码
            
        Returns:
            是否需要重新哈希
        """
        if self.algorithm == "argon2" and HAS_ARGON2:
            if not hashed_password.startswith('$argon2'):
                return True
            return self._argon2_hasher.check_needs_rehash(hashed_password)
        
        elif self.algorithm == "bcrypt" and HAS_BCRYPT:
            if not (hashed_password.startswith('$2b$') or hashed_password.startswith('$2a$')):
                return True
            # 检查工作因子
            try:
                # bcrypt 格式: $2b$12$...
                parts = hashed_password.split('$')
                if len(parts) >= 3:
                    rounds = int(parts[2])
                    return rounds < self.BCRYPT_ROUNDS
            except Exception:
                pass
            return False
        
        else:
            # Fallback 模式
            if not hashed_password.startswith('$fb$'):
                return True
            # 检查迭代次数
            try:
                parts = hashed_password.split('$')
                if len(parts) >= 3:
                    iterations = int(parts[2])
                    return iterations < self.FALLBACK_ITERATIONS
            except Exception:
                pass
            return False


class TokenGenerator:
    """
    令牌生成器
    用于生成安全的随机令牌
    """
    
    # 默认令牌长度
    DEFAULT_TOKEN_LENGTH = 32
    DEFAULT_CODE_LENGTH = 6
    
    @staticmethod
    def generate_token(length: int = DEFAULT_TOKEN_LENGTH) -> str:
        """
        生成安全的随机令牌
        
        Args:
            length: 令牌长度（字节数）
            
        Returns:
            十六进制编码的令牌字符串
        """
        return secrets.token_hex(length)
    
    @staticmethod
    def generate_urlsafe_token(length: int = DEFAULT_TOKEN_LENGTH) -> str:
        """
        生成URL安全的随机令牌
        
        Args:
            length: 令牌长度（字节数）
            
        Returns:
            URL安全编码的令牌字符串
        """
        return secrets.token_urlsafe(length)
    
    @staticmethod
    def generate_numeric_code(length: int = DEFAULT_CODE_LENGTH) -> str:
        """
        生成数字验证码
        
        Args:
            length: 验证码长度
            
        Returns:
            数字验证码字符串
        """
        if length < 1:
            raise DataValidationException(
                message="验证码长度至少为1",
                field="code_length",
                validation_rule="min_length"
            )
        
        # 生成第一位不能为0
        first_digit = secrets.choice(string.digits[1:])
        remaining_digits = ''.join(secrets.choice(string.digits) for _ in range(length - 1))
        
        return first_digit + remaining_digits
    
    @staticmethod
    def generate_alphanumeric_code(length: int = 8) -> str:
        """
        生成字母数字验证码
        
        Args:
            length: 验证码长度
            
        Returns:
            字母数字验证码字符串
        """
        alphabet = string.ascii_letters + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))


class CSRFProtector:
    """
    CSRF 保护器
    """
    
    @staticmethod
    def generate_csrf_token() -> str:
        """生成 CSRF 令牌"""
        return secrets.token_hex(16)
    
    @staticmethod
    def validate_csrf_token(token: str, expected_token: str) -> bool:
        """验证 CSRF 令牌"""
        if not token or not expected_token:
            return False
        return secrets.compare_digest(token, expected_token)


# 全局默认密码哈希器
_default_hasher: Optional[PasswordHasher] = None


def get_default_hasher() -> PasswordHasher:
    """
    获取默认密码哈希器
    
    Returns:
        密码哈希器实例
    """
    global _default_hasher
    if _default_hasher is None:
        _default_hasher = PasswordHasher()
    return _default_hasher


def hash_password(password: str) -> str:
    """
    便捷函数：哈希密码
    
    Args:
        password: 明文密码
        
    Returns:
        哈希后的密码
    """
    return get_default_hasher().hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """
    便捷函数：验证密码
    
    Args:
        password: 明文密码
        hashed_password: 哈希后的密码
        
    Returns:
        密码是否匹配
    """
    return get_default_hasher().verify(password, hashed_password)


def needs_password_rehash(hashed_password: str) -> bool:
    """
    便捷函数：检查密码是否需要重新哈希
    
    Args:
        hashed_password: 哈希后的密码
        
    Returns:
        是否需要重新哈希
    """
    return get_default_hasher().needs_rehash(hashed_password)
