"""
限流器模块
"""
import time
from typing import Dict, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import threading


class RateLimiter:
    """基于内存的限流器"""

    def __init__(self):
        self._locks: Dict[str, threading.Lock] = defaultdict(threading.Lock)
        self._request_counts: Dict[str, list] = defaultdict(list)
        self._token_counts: Dict[str, list] = defaultdict(list)
        self._credit_usage: Dict[str, float] = {}

    def check_rate_limit(
        self,
        provider: str,
        daily_limit: int,
        token_limit: Optional[int] = None,
        credit_limit: Optional[float] = None,
    ) -> tuple[bool, str]:
        """
        检查是否超过限流

        Args:
            provider: 提供商名称
            daily_limit: 每日请求限制
            token_limit: 每日 token 限制（可选）
            credit_limit: 信用额度限制（可选）

        Returns:
            (allowed, reason): 是否允许访问及原因
        """
        with self._locks[provider]:
            now = datetime.now()
            today = now.date()

            # 清理过期数据
            self._cleanup_expired(provider, today)

            # 检查请求次数
            request_count = len(self._request_counts[provider])
            if request_count >= daily_limit:
                return False, f"已超过每日请求限制 ({daily_limit} req/day)"

            # 检查 token 数量
            if token_limit is not None:
                token_count = sum(self._token_counts[provider])
                if token_count >= token_limit:
                    return False, f"已超过每日 token 限制 ({token_limit} tokens/day)"

            # 检查信用额度
            if credit_limit is not None:
                used_credit = self._credit_usage.get(provider, 0.0)
                if used_credit >= credit_limit:
                    return False, f"已超过信用额度 (${credit_limit})"

            return True, "OK"

    def record_request(
        self,
        provider: str,
        tokens_used: int = 0,
        credit_used: float = 0.0,
    ):
        """
        记录请求

        Args:
            provider: 提供商名称
            tokens_used: 使用的 token 数量
            credit_used: 使用的信用额度
        """
        with self._locks[provider]:
            now = datetime.now()

            # 记录请求时间
            self._request_counts[provider].append(now)

            # 记录 token 使用
            if tokens_used > 0:
                self._token_counts[provider].append(tokens_used)

            # 记录信用使用
            if credit_used > 0:
                self._credit_usage[provider] = (
                    self._credit_usage.get(provider, 0.0) + credit_used
                )

    def _cleanup_expired(self, provider: str, today: datetime.date):
        """清理过期数据（前一天的数据）"""
        # 清理请求数据
        self._request_counts[provider] = [
            t for t in self._request_counts[provider] if t.date() == today
        ]

        # 清理 token 数据
        self._token_counts[provider] = [
            t for t in self._token_counts[provider] if t.date() == today
        ]

    def get_usage_stats(self, provider: str) -> Dict:
        """
        获取使用统计

        Returns:
            {
                "requests_used": int,
                "tokens_used": int,
                "credit_used": float,
                "requests_remaining": int,
                "tokens_remaining": Optional[int],
                "credit_remaining": Optional[float],
            }
        """
        with self._locks[provider]:
            today = datetime.now().date()
            self._cleanup_expired(provider, today)

            config = get_config().get_provider_config(provider)
            daily_limit = config.get("daily_limit", 0)
            token_limit = config.get("token_limit")
            credit_limit = config.get("credits")

            request_count = len(self._request_counts[provider])
            token_count = sum(self._token_counts[provider])
            credit_used = self._credit_usage.get(provider, 0.0)

            stats = {
                "requests_used": request_count,
                "tokens_used": token_count,
                "credit_used": credit_used,
                "requests_remaining": max(0, daily_limit - request_count),
                "tokens_remaining": (
                    max(0, token_limit - token_count) if token_limit else None
                ),
                "credit_remaining": (
                    max(0, credit_limit - credit_used) if credit_limit else None
                ),
            }

            return stats

    def reset_usage(self, provider: str):
        """重置使用统计（用于测试或手动重置）"""
        with self._locks[provider]:
            self._request_counts[provider] = []
            self._token_counts[provider] = []
            self._credit_usage[provider] = 0.0


# 全局限流器实例
_global_rate_limiter = None


def get_rate_limiter() -> RateLimiter:
    """获取全局限流器实例"""
    global _global_rate_limiter
    if _global_rate_limiter is None:
        _global_rate_limiter = RateLimiter()
    return _global_rate_limiter


def reset_rate_limiter():
    """重置全局限流器（用于测试）"""
    global _global_rate_limiter
    _global_rate_limiter = None


# 延迟导入以避免循环依赖
from .config import get_config
