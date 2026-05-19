from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import json
import logging
import time
from collections.abc import Iterator
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope
    from organs.D_Immunity.organs.persistent_rate_limiter import PersistentRateLimiter

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
    except ImportError:
        BaseMembrane = object  # type: ignore[misc,assignment]

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ Redis_Backends
# 内涵 ≝ {Cache, Coordinate, Stream}
# 外延 ≝ {r | r ∈ Z-Microkernel ∧ provides(r, DistributedCoordination)}
# 功能 ⊢ {DistributedRateLimiting, LeaderElection, EventStreaming, StateSharing}
# =============================================================================

"""
---
Type: Infrastructure
Status: EXPERIMENTAL
Version: 1.0.0
Owner: '@Prime'
Layer: L2
Summary: 'Redis Backend Adapters - Distributed coordination and caching layer'
Tags:
- redis
- distributed
- cache
- coordination
- event-stream
Authority: organs/D-Immunity/AGENTS.md
---
"""

_log = logging.getLogger(__name__)


logger = logging.getLogger(__name__)


class _MessageEnvelopeLike(Protocol):
    """Minimal envelope surface needed for Redis stream publishing."""

    id: str
    source: str
    target: str
    type: str
    payload: object
    eu_budget: float
    ttl: int
    context_hash: str

# 尝试导入redis，如果不存在则提供降级方案
try:
    import redis

    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    logger.warning("Redis not installed. Using SQLite fallback.")


class RedisRateLimiter(BaseMembrane):
    """
    基于Redis的分布式速率限制器

    优势:
    - 真正的分布式，多节点共享
    - 原子性操作 (Lua脚本)
    - 自动过期，无需清理

    与SQLite版本API兼容，可无缝切换
    """

    def __init__(
        self,
        redis_url: str = "redis://localhost:6379/0",
        requests_per_window: int = 100,
        window_seconds: int = 60,
    ) -> None:
        """
        初始化Redis限流器

        Args:
            redis_url: Redis连接URL
            requests_per_window: 窗口期内最大请求数
            window_seconds: 窗口大小（秒）
        """
        super().__init__(metadata_path="organs/D-Immunity/organs/redis_backends.py")
        if not REDIS_AVAILABLE:
            raise ImportError("Redis not installed. Install with: pip install redis")

        self.redis_client = redis.from_url(redis_url, decode_responses=True)
        self.requests_per_window = requests_per_window
        self.window_seconds = window_seconds

        # Lua脚本实现原子性滑动窗口
        self._sliding_window_script = """
        local key = KEYS[1]
        local window = tonumber(ARGV[1])
        local limit = tonumber(ARGV[2])
        local now = tonumber(ARGV[3])

        -- 移除窗口外的旧记录
        redis.call('ZREMRANGEBYSCORE', key, 0, now - window)

        -- 获取当前窗口内的请求数
        local current = redis.call('ZCARD', key)

        -- 检查是否超限
        if current >= limit then
            return {0, current}  -- 拒绝
        end

        -- 添加新请求记录
        redis.call('ZADD', key, now, now .. ':' .. redis.call('INCR', key .. ':counter'))
        redis.call('EXPIRE', key, window)

        return {1, current + 1}  -- 允许
        """

        self._script = self.redis_client.register_script(self._sliding_window_script)
        logger.info(f"RedisRateLimiter initialized: {redis_url}")

    def check_limit(
        self,
        source: str,
        target: str | None = None,
        eu_budget: float = 0.0,
        config: object | None = None,
    ) -> tuple[bool, dict]:
        """
        检查速率限制（Redis滑动窗口算法）

        Args:
            source: 消息源ID
            target: 消息目标ID
            eu_budget: EU预算
            config: 配置（兼容性参数，实际使用初始化配置）

        Returns:
            (allowed, info)
        """
        now = int(time.time() * 1000)  # 毫秒精度

        # Source限流
        source_key = f"rate_limit:source:{source}"
        result = self._script(
            keys=[source_key], args=[self.window_seconds * 1000, self.requests_per_window, now]
        )

        allowed = result[0] == 1
        source_count = result[1]

        if not allowed:
            # 获取最早记录的过期时间
            ttl = self.redis_client.ttl(source_key)
            return False, {
                "allowed": False,
                "reason": "source_rate_limited",
                "source_count": source_count,
                "limit": self.requests_per_window,
                "retry_after": max(1, ttl),
            }

        # Target限流（如果指定）
        target_count = 0
        if target:
            target_key = f"rate_limit:target:{target}"
            result = self._script(
                keys=[target_key],
                args=[self.window_seconds * 1000, self.requests_per_window * 2, now],
            )

            if result[0] == 0:
                ttl = self.redis_client.ttl(target_key)
                return False, {
                    "allowed": False,
                    "reason": "target_rate_limited",
                    "target_count": result[1],
                    "limit": self.requests_per_window * 2,
                    "retry_after": max(1, ttl),
                }
            target_count = result[1]

        return True, {
            "allowed": True,
            "source_count": source_count,
            "source_limit": self.requests_per_window,
            "target_count": target_count,
            "target_limit": self.requests_per_window * 2 if target else None,
        }

    def get_stats(self, source: str | None = None) -> dict:
        """获取统计信息"""
        stats = {
            "backend": "redis",
            "window_seconds": self.window_seconds,
            "requests_per_window": self.requests_per_window,
        }

        # 获取所有source键
        if source:
            count = self.redis_client.zcard(f"rate_limit:source:{source}")
            stats["source_recent"] = count
        else:
            # Top sources
            keys = self.redis_client.keys("rate_limit:source:*")
            top_sources = []
            for key in keys[:10]:  # 限制数量
                source_id = key.split(":")[-1]
                count = self.redis_client.zcard(key)
                top_sources.append({"source": source_id, "count": count})
            stats["top_sources"] = sorted(top_sources, key=lambda x: -x["count"])

        return stats


class RedisJanitorCoordination(BaseMembrane):
    """
    基于Redis的看门人协调 - Leader选举

    使用Redis RedLock算法实现分布式锁
    """

    def __init__(self, redis_url: str = "redis://localhost:6379/0") -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/redis_backends.py")
        if not REDIS_AVAILABLE:
            raise ImportError("Redis not installed")

        self.redis_client = redis.from_url(redis_url, decode_responses=True)
        self.lock_key = "bos:janitor:leader_lock"
        self.lock_ttl = 60  # 锁过期时间（秒）
        self._lock_value = None

        logger.info("RedisJanitorCoordination initialized")

    def acquire_leadership(self, instance_id: str) -> bool:
        """
        尝试获取Leader锁

        Args:
            instance_id: 实例ID

        Returns:
            True if acquired
        """
        import uuid

        self._lock_value = f"{instance_id}:{uuid.uuid4()}"

        # 使用SET NX EX实现原子性获取锁
        acquired = self.redis_client.set(
            self.lock_key,
            self._lock_value,
            nx=True,  # 仅当不存在时设置
            ex=self.lock_ttl,  # 过期时间
        )

        if acquired:
            logger.info(f"🎖️ [{instance_id}] Acquired Leader lock via Redis")

        return acquired is not None

    def renew_leadership(self, instance_id: str) -> bool:
        """续租Leader锁"""
        current_value = self.redis_client.get(self.lock_key)

        if current_value == self._lock_value:
            # 续租
            self.redis_client.expire(self.lock_key, self.lock_ttl)
            return True

        return False

    def release_leadership(self, instance_id: str) -> None:
        """释放Leader锁"""
        current_value = self.redis_client.get(self.lock_key)

        if current_value == self._lock_value:
            self.redis_client.delete(self.lock_key)
            logger.info(f"🚪 [{instance_id}] Released Leader lock")


class RedisEventBus(BaseMembrane):
    """
    基于Redis Streams的事件总线

    替代SQLite轮询，实现真正的发布-订阅
    """

    def __init__(self, redis_url: str = "redis://localhost:6379/0") -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/redis_backends.py")
        if not REDIS_AVAILABLE:
            raise ImportError("Redis not installed")

        self.redis_client = redis.from_url(redis_url, decode_responses=True)
        self.stream_key = "bos:message_stream"

        logger.info("RedisEventBus initialized")

    def publish(self, envelope: _MessageEnvelopeLike) -> str:
        """
        发布消息到Stream

        Args:
            envelope: MessageEnvelope

        Returns:
            消息ID
        """
        message = {
            "id": envelope.id,
            "source": envelope.source,
            "target": envelope.target,
            "type": envelope.type,
            "payload": json.dumps(envelope.payload),
            "eu_budget": envelope.eu_budget,
            "ttl": envelope.ttl,
            "context_hash": envelope.context_hash,
        }

        msg_id = self.redis_client.xadd(self.stream_key, message)
        return msg_id

    def subscribe(
        self, target: str, block_ms: int = 5000
    ) -> Iterator[tuple[MessageEnvelope, str]]:
        """
        订阅消息（阻塞读取）

        Args:
            target: 目标消费者ID
            block_ms: 阻塞等待时间（毫秒）

        Yields:
            MessageEnvelope
        """
        from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope

        # 创建消费者组
        group_name = f"consumers:{target}"
        try:
            self.redis_client.xgroup_create(self.stream_key, group_name, id="0", mkstream=True)
        except redis.ResponseError:
            pass  # 已存在

        while True:
            # 读取消息
            messages = self.redis_client.xreadgroup(
                group_name,
                target,  # 消费者名称
                {self.stream_key: ">"},  # 读取新消息
                count=1,
                block=block_ms,
            )

            if messages:
                for _, msgs in messages:
                    for msg_id, fields in msgs:
                        # 转换为MessageEnvelope
                        envelope = MessageEnvelope(
                            id=fields.get("id"),
                            source=fields.get("source"),
                            target=fields.get("target"),
                            type=fields.get("type", "COMMAND"),
                            payload=json.loads(fields.get("payload", "{}")),
                            eu_budget=float(fields.get("eu_budget", 0)),
                            ttl=int(fields.get("ttl", 0)),
                            context_hash=fields.get("context_hash", ""),
                        )
                        yield envelope, msg_id

    def ack(self, msg_id: str) -> None:
        """确认消息已处理"""
        # 在消费者组中，XACK由消费者处理
        pass


def create_redis_backends(
    redis_url: str = "redis://localhost:6379/0",
) -> tuple[RedisRateLimiter, RedisJanitorCoordination, RedisEventBus]:
    """
    创建所有Redis后端实例

    Args:
        redis_url: Redis连接URL

    Returns:
        (rate_limiter, janitor_coord, event_bus)
    """
    if not REDIS_AVAILABLE:
        raise ImportError(
            "Redis not installed. Install with: pip install redis\n"
            "Or start Redis with: docker run -d -p 6379:6379 redis:alpine"
        )

    return (
        RedisRateLimiter(redis_url),
        RedisJanitorCoordination(redis_url),
        RedisEventBus(redis_url),
    )


# 配置选择器
def get_rate_limiter(
    backend: str = "sqlite", redis_url: str = "redis://localhost:6379/0"
) -> RedisRateLimiter | PersistentRateLimiter:
    """
    获取速率限制器（自动选择后端）

    Args:
        backend: "sqlite" 或 "redis"
        redis_url: Redis URL（当backend="redis"时使用）
    """
    if backend == "redis" and REDIS_AVAILABLE:
        return RedisRateLimiter(redis_url)
    else:
        # 降级到SQLite
        from persistent_rate_limiter import PersistentRateLimiter

        return PersistentRateLimiter()
