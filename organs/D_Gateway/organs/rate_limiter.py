from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: L3
Summary: Token-bucket rate limiter for API gateway request throttling.
Owner: bos-core
Version: 1.0.0
Authority: organs/D-Gateway/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Rate Limiter ≡ Module
# 内涵 ≝ {Rate, Limiter}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, RateLimiter)}
# 功能 ⊢ {Rate_Limiter, Init_Rate, Validate_Limiter}
# =============================================================================
import logging
import threading
import time
from dataclasses import dataclass, field

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


_log = logging.getLogger(__name__)

# =============================================================================
# Constants
# =============================================================================
# Default limits and configuration values
# =============================================================================

#: Default per-minute request limit when no explicit config is provided.
DEFAULT_REQUESTS_PER_MINUTE: int = 100

#: Bucket idle TTL before cleanup (seconds).
BUCKET_IDLE_TTL_SECONDS: float = 3600.0


@dataclass
class RateLimitConfig:
    """
    限流配置

    Attributes:
        requests_per_second: 每秒请求数
        requests_per_minute: 每分钟请求数
        requests_per_hour: 每小时请求数
        burst: 突发请求数
    """

    requests_per_second: int | None = None
    requests_per_minute: int | None = None
    requests_per_hour: int | None = None
    burst: int = 10

    def get_primary_limit(self) -> tuple:
        """
        获取主要的限流配置

        Returns:
            (limit_value, limit_type) 元组
        """
        if self.requests_per_second:
            return (self.requests_per_second, "second")
        elif self.requests_per_minute:
            return (self.requests_per_minute, "minute")
        elif self.requests_per_hour:
            return (self.requests_per_hour, "hour")
        else:
            return (DEFAULT_REQUESTS_PER_MINUTE, "minute")  # default


@dataclass
class TokenBucket:
    """
    令牌桶实现

    令牌桶算法：
    - 桶以固定速率填充令牌
    - 每个请求消耗一个令牌
    - 桶满时令牌溢出
    - 无令牌时请求被拒绝
    """

    capacity: int  # 桶容量 (最大令牌数)
    tokens: float  # 当前令牌数
    refill_rate: float  # 每秒补充令牌数
    last_refill: float = field(default_factory=time.time)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def consume(self, tokens: int = 1) -> bool:
        """
        消费令牌

        Args:
            tokens: 需要消费的令牌数

        Returns:
            是否成功消费

        Thread Safety:
            线程安全，使用锁保护并发访问
        """
        with self._lock:
            now = time.time()

            # 补充令牌
            elapsed = now - self.last_refill
            self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
            self.last_refill = now

            # 消费令牌
            if self.tokens >= tokens:
                self.tokens -= tokens
                return True
            return False

    def get_available_tokens(self) -> int:
        """获取当前可用令牌数"""
        with self._lock:
            now = time.time()
            elapsed = now - self.last_refill
            current_tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
            return int(current_tokens)

    def get_wait_time(self, tokens: int = 1) -> float:
        """
        获取等待指定令牌数需要的时间

        Args:
            tokens: 需要的令牌数

        Returns:
            等待时间 (秒)
        """
        with self._lock:
            now = time.time()
            elapsed = now - self.last_refill
            current_tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)

            if current_tokens >= tokens:
                return 0.0

            tokens_needed = tokens - current_tokens
            return tokens_needed / self.refill_rate


class RateLimiter(BaseMembrane):
    """
    限流器

    特性:
    - 多维度限流：每秒/每分钟/每小时
    - 每 IP+ 路由独立限流
    - 令牌桶算法
    - 自动清理过期桶
    """

    def __init__(self, cleanup_interval: int = 300) -> None:
        """
        初始化限流器

        Args:
            cleanup_interval: 清理过期桶的间隔 (秒)
        """
        super().__init__(metadata_path="organs/D-Gateway/organs/rate_limiter.py")
        self._buckets: dict[str, TokenBucket] = {}
        self._lock = threading.Lock()
        self._cleanup_interval = cleanup_interval
        self._last_cleanup = time.time()

        # 启动后台清理线程
        self._start_cleanup_thread()

    def _start_cleanup_thread(self) -> None:
        """启动后台清理线程"""

        def cleanup_loop() -> None:
            while True:
                import time

                time.sleep(self._cleanup_interval)
                self._cleanup_old_buckets()

        thread = threading.Thread(target=cleanup_loop, daemon=True)
        thread.start()

    def _cleanup_old_buckets(self) -> None:
        """清理长时间未使用的桶"""
        now = time.time()
        with self._lock:
            keys_to_delete = []
            for key, bucket in self._buckets.items():
                # 如果超过 1 小时未使用，删除桶
                if now - bucket.last_refill > BUCKET_IDLE_TTL_SECONDS:
                    keys_to_delete.append(key)

            for key in keys_to_delete:
                del self._buckets[key]

    def is_allowed(self, client_ip: str, route_path: str, config: RateLimitConfig) -> bool:
        """
        检查请求是否允许

        Args:
            client_ip: 客户端 IP
            route_path: 路由路径
            config: 限流配置

        Returns:
            是否允许请求

        Thread Safety:
            线程安全
        """
        # 生成限流键
        bucket_key = f"{client_ip}:{route_path}"

        # 获取或创建令牌桶
        bucket = self._get_or_create_bucket(bucket_key, config)

        # 尝试消费令牌
        return bucket.consume()

    def _get_or_create_bucket(self, key: str, config: RateLimitConfig) -> TokenBucket:
        """
        获取或创建令牌桶

        Args:
            key: 桶的键
            config: 限流配置

        Returns:
            TokenBucket 实例
        """
        with self._lock:
            if key not in self._buckets:
                # 选择最严格的限制
                limit_value, limit_type = config.get_primary_limit()

                if limit_type == "second":
                    capacity = limit_value + config.burst
                    refill_rate = float(limit_value)
                elif limit_type == "minute":
                    capacity = limit_value + config.burst
                    refill_rate = limit_value / 60.0
                else:  # hour
                    capacity = limit_value + config.burst
                    refill_rate = limit_value / 3600.0

                self._buckets[key] = TokenBucket(
                    capacity=capacity,
                    tokens=capacity,  # 初始满桶
                    refill_rate=refill_rate,
                )

            return self._buckets[key]

    def get_bucket_info(self, client_ip: str, route_path: str) -> dict | None:
        """
        获取限流桶信息

        Args:
            client_ip: 客户端 IP
            route_path: 路由路径

        Returns:
            桶信息字典，不存在返回 None
        """
        key = f"{client_ip}:{route_path}"
        with self._lock:
            bucket = self._buckets.get(key)
            if bucket:
                return {
                    "available_tokens": bucket.get_available_tokens(),
                    "capacity": bucket.capacity,
                    "refill_rate": bucket.refill_rate,
                }
        return None

    def reset_bucket(self, client_ip: str, route_path: str) -> None:
        """
        重置限流桶

        Args:
            client_ip: 客户端 IP
            route_path: 路由路径
        """
        key = f"{client_ip}:{route_path}"
        with self._lock:
            if key in self._buckets:
                bucket = self._buckets[key]
                with bucket._lock:
                    bucket.tokens = bucket.capacity
                    bucket.last_refill = time.time()

    def clear_all_buckets(self) -> None:
        """清空所有限流桶"""
        with self._lock:
            self._buckets.clear()


# 全局单例 (可选)
_global_rate_limiter: RateLimiter | None = None


def get_rate_limiter() -> RateLimiter:
    """获取全局限流器实例"""
    global _global_rate_limiter
    if _global_rate_limiter is None:
        _global_rate_limiter = RateLimiter()
    return _global_rate_limiter
