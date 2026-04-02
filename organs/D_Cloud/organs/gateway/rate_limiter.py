"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Layer: L3
Domain: D-Cloud
Summary: Cloud rate limiter with multi-tenant support.
Authority: organs/D-Cloud/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Rate Limiter ≡ Limiter
# 内涵 ≝ {Rate, Limit, TokenBucket}
# 外延 ≝ {e | e ∈ D-Cloud ∧ implements(e, CloudRateLimiter)}
# 功能 ⊢ {Request_Throttling, Quota_Management, Burst_Handling}
# =============================================================================

import logging
import threading
import time
from dataclasses import dataclass, field
from typing import Dict

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs) -> None:
            pass


_log = logging.getLogger(__name__)


@dataclass
class RateLimitConfig:
    """限流配置

    Attributes:
        requests_per_minute: 每分钟请求数
        requests_per_hour: 每小时请求数
        burst: 突发请求数
        tenant_id: 租户ID
    """

    requests_per_minute: int = 100
    requests_per_hour: int | None = None
    burst: int = 10
    tenant_id: str | None = None


@dataclass
class TokenBucket:
    """令牌桶

    令牌桶算法:
    - 桶以固定速率填充令牌
    - 每个请求消耗一个令牌
    - 桶满时令牌溢出
    - 无令牌时请求被拒绝

    Attributes:
        capacity: 桶容量
        tokens: 当前令牌数
        refill_rate: 每秒补充令牌数
        last_refill: 上次补充时间
    """

    capacity: int
    tokens: float
    refill_rate: float
    last_refill: float = field(default_factory=time.time)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def consume(self, tokens: int = 1) -> bool:
        """消费令牌

        Args:
            tokens: 需要消费的令牌数

        Returns:
            是否成功消费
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
        """获取等待指定令牌数需要的时间

        Args:
            tokens: 需要的令牌数

        Returns:
            等待时间(秒)
        """
        with self._lock:
            now = time.time()
            elapsed = now - self.last_refill
            current_tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)

            if current_tokens >= tokens:
                return 0.0

            tokens_needed = tokens - current_tokens
            return tokens_needed / self.refill_rate


class CloudRateLimiter(BaseMembrane):
    """云限流器

    特性:
    - 多租户支持 - 每个租户独立限流
    - 按端点限流 - 不同端点不同限制
    - 令牌桶算法 - 平滑处理突发流量
    - 自动清理 - 清理过期桶
    """

    def __init__(
        self,
        default_limit: int = 100,
        cleanup_interval: int = 300,
        bucket_ttl: int = 3600,
    ):
        """初始化限流器

        Args:
            default_limit: 默认每分钟请求限制
            cleanup_interval: 清理间隔(秒)
            bucket_ttl: 桶过期时间(秒)
        """
        super().__init__(metadata_path="organs/D_Cloud/organs/gateway/rate_limiter.py")
        self._default_limit = default_limit
        self._cleanup_interval = cleanup_interval
        self._bucket_ttl = bucket_ttl
        self._buckets: Dict[str, TokenBucket] = {}
        self._lock = threading.Lock()
        self._last_cleanup = time.time()
        self._start_cleanup_thread()

    def _start_cleanup_thread(self) -> None:
        """启动后台清理线程"""

        def cleanup_loop():
            while True:
                time.sleep(self._cleanup_interval)
                self._cleanup_old_buckets()

        thread = threading.Thread(target=cleanup_loop, daemon=True)
        thread.start()

    def _cleanup_old_buckets(self) -> None:
        """清理过期桶"""
        now = time.time()
        with self._lock:
            keys_to_delete = [
                key
                for key, bucket in self._buckets.items()
                if now - bucket.last_refill > self._bucket_ttl
            ]
            for key in keys_to_delete:
                del self._buckets[key]
                _log.debug(f"Cleaned up bucket: {key}")

    async def is_allowed(self, tenant_id: str, endpoint: str) -> bool:
        """检查是否允许请求

        Args:
            tenant_id: 租户ID或客户端标识
            endpoint: API端点

        Returns:
            是否允许请求
        """
        # 解析限流限制
        limit, limit_type = self._parse_limit(endpoint)

        # 无限流
        if limit == float("inf"):
            return True

        # 生成桶键
        bucket_key = f"{tenant_id}:{endpoint}"

        # 获取或创建桶
        bucket = self._get_or_create_bucket(bucket_key, limit, limit_type)

        # 尝试消费令牌
        return bucket.consume()

    async def get_remaining_quota(self, tenant_id: str, endpoint: str) -> int:
        """获取剩余配额

        Args:
            tenant_id: 租户ID
            endpoint: API端点

        Returns:
            剩余请求配额
        """
        bucket_key = f"{tenant_id}:{endpoint}"

        with self._lock:
            bucket = self._buckets.get(bucket_key)
            if not bucket:
                # 创建新桶获取容量作为剩余配额
                limit, _ = self._parse_limit(endpoint)
                return limit

        return bucket.get_available_tokens()

    def _get_or_create_bucket(
        self,
        key: str,
        limit: int,
        limit_type: str,
    ) -> TokenBucket:
        """获取或创建令牌桶

        Args:
            key: 桶键
            limit: 限制值
            limit_type: 限制类型 (minute/hour/second)

        Returns:
            令牌桶
        """
        with self._lock:
            if key not in self._buckets:
                # 计算补充速率
                if limit_type == "second":
                    refill_rate = float(limit)
                    capacity = limit + 10  # 突发容量
                elif limit_type == "hour":
                    refill_rate = limit / 3600.0
                    capacity = limit + 100
                else:  # minute (default)
                    refill_rate = limit / 60.0
                    capacity = limit + 10

                self._buckets[key] = TokenBucket(
                    capacity=capacity,
                    tokens=capacity,  # 初始满桶
                    refill_rate=refill_rate,
                )
                _log.debug(f"Created bucket: {key} (limit: {limit}/{limit_type})")

            return self._buckets[key]

    def _parse_limit(self, endpoint: str) -> tuple[int, str]:
        """解析端点的限流限制

        Args:
            endpoint: API端点

        Returns:
            (限制值, 限制类型)
        """
        # 端点特定配置
        endpoint_limits = {
            "/health": (float("inf"), "minute"),  # 健康检查无限流
            "/api/v1/execution": (100, "minute"),
            "/api/v1/memory": (1000, "minute"),
            "/api/v1/gateway": (500, "minute"),
        }

        # 匹配端点
        for prefix, limit in endpoint_limits.items():
            if endpoint.startswith(prefix):
                return limit

        # 默认限制
        return (self._default_limit, "minute")

    def get_bucket_info(self, tenant_id: str, endpoint: str) -> dict | None:
        """获取桶信息

        Args:
            tenant_id: 租户ID
            endpoint: API端点

        Returns:
            桶信息字典
        """
        bucket_key = f"{tenant_id}:{endpoint}"
        with self._lock:
            bucket = self._buckets.get(bucket_key)
            if bucket:
                return {
                    "available_tokens": bucket.get_available_tokens(),
                    "capacity": bucket.capacity,
                    "refill_rate": bucket.refill_rate,
                    "last_refill": bucket.last_refill,
                }
        return None

    def reset_bucket(self, tenant_id: str, endpoint: str) -> None:
        """重置限流桶

        Args:
            tenant_id: 租户ID
            endpoint: API端点
        """
        bucket_key = f"{tenant_id}:{endpoint}"
        with self._lock:
            if bucket_key in self._buckets:
                bucket = self._buckets[bucket_key]
                with bucket._lock:
                    bucket.tokens = bucket.capacity
                    bucket.last_refill = time.time()
                _log.info(f"Reset bucket: {bucket_key}")

    def clear_all_buckets(self) -> None:
        """清空所有桶"""
        with self._lock:
            count = len(self._buckets)
            self._buckets.clear()
            _log.info(f"Cleared {count} buckets")
