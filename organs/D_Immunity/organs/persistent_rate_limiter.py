from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
import sqlite3
import time
from contextlib import AbstractContextManager
from dataclasses import dataclass
from pathlib import Path
from threading import Lock

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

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
# Microkernel_Component ≡ Rate_Limiter
# 内涵 ≝ {Limit, Throttle, Protect}
# 外延 ≝ {r | r ∈ Z-Microkernel ∧ protects(r, MessageBus)}
# 功能 ⊢ {DistributedRateLimiting, BurstProtection, FairScheduling}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@SecurityLead'
Layer: L2
Summary: 'Persistent Rate Limiter - Distributed rate limiting with SQLite backend'
Tags:
- rate-limit
- security
- distributed
- protection
Authority: organs/D-Immunity/AGENTS.md
---
"""

_log = logging.getLogger(__name__)


logger = logging.getLogger(__name__)


@dataclass
class RateLimitConfig:
    """速率限制配置"""

    requests_per_window: int = 500  # 窗口期内最大请求数
    window_seconds: int = 60  # 窗口大小（秒）
    burst_size: int = 50  # 突发请求容量


class PersistentRateLimiter(BaseMembrane):
    """
    持久化速率限制器 - 基于SQLite的多进程共享限流

    特性:
    1. 滑动窗口算法
    2. SQLite持久化，多进程共享
    3. 自动清理过期记录
    4. 支持source和target双维度限流

    Note: 使用file: URI模式支持命名共享内存数据库
    """

    def __init__(self, db_path: str | None = None) -> None:
        """
        初始化速率限制器

        Args:
            db_path: SQLite数据库路径，默认使用BOS数据目录
                      使用':memory:'时会转换为共享内存模式
        """
        super().__init__(metadata_path="organs/D-Immunity/organs/persistent_rate_limiter.py")
        import os

        BOS_ROOT = os.environ.get("BOS_ROOT", os.getcwd())
        default_path = os.path.join(BOS_ROOT, "organs", "D-Execution", "data", "rate_limiter.db")

        # Handle :memory: specially for thread-safe shared access
        if db_path == ":memory:":
            # Use a unique in-memory database name for this instance
            import uuid

            self.db_path = f"file:memdb_{uuid.uuid4().hex}?mode=memory&cache=shared"
            self._is_memory = True
        else:
            self.db_path = db_path or default_path
            self._is_memory = False
            # Ensure directory exists
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        self._lock = Lock()
        self._local_cache = {}  # 内存缓存减少DB查询
        self._memory_keeper: sqlite3.Connection | None = None

        if self._is_memory:
            # Keep one shared-memory connection alive so schema/data persist
            # across short-lived managed connections.
            self._memory_keeper = sqlite3.connect(
                self.db_path,
                timeout=5,
                uri=True,
                check_same_thread=False,
            )

        self._ensure_schema()
        logger.info(f"PersistentRateLimiter initialized: {db_path if db_path else default_path}")

    def _get_connection(
        self, timeout: int = 5
    ) -> AbstractContextManager[sqlite3.Connection]:
        """获取数据库连接（支持URI模式）"""
        if self._is_memory:
            # 使用URI模式支持共享内存
            return managed_connection(sqlite3.connect(self.db_path, timeout=timeout, uri=True))
        else:
            return managed_connection(sqlite3.connect(self.db_path, timeout=timeout))

    def _ensure_schema(self) -> None:
        """确保数据库表结构存在"""
        try:
            self._create_schema()
        except sqlite3.DatabaseError as exc:
            if self._is_memory:
                raise
            self._recover_corrupt_database(exc)
            self._create_schema()

    def _create_schema(self) -> None:
        with self._get_connection() as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")

            # 限流记录表
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS rate_limits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    target TEXT,
                    timestamp REAL NOT NULL,
                    eu_budget REAL DEFAULT 0.0
                )
            """
            )

            # 索引优化查询
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_rate_limits_source
                ON rate_limits(source, timestamp)
            """
            )
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_rate_limits_target
                ON rate_limits(target, timestamp)
            """
            )

    def _recover_corrupt_database(self, exc: sqlite3.DatabaseError) -> None:
        db_file = Path(self.db_path)
        if not db_file.exists():
            raise
        backup = db_file.with_suffix(f"{db_file.suffix}.corrupt.{int(time.time())}")
        logger.warning(
            "PersistentRateLimiter DB corrupted at %s (%s). Backing up to %s and recreating.",
            db_file,
            exc,
            backup,
        )
        db_file.replace(backup)

    def check_limit(
        self,
        source: str,
        target: str | None = None,
        eu_budget: float = 0.0,
        config: RateLimitConfig | None = None,
    ) -> tuple[bool, dict]:
        """
        检查是否超出速率限制

        Args:
            source: 消息源ID
            target: 消息目标ID（可选，用于目标保护）
            eu_budget: EU预算（用于EU-based限流）
            config: 限流配置，默认使用全局配置

        Returns:
            (allowed, info) - 是否允许，以及限流信息
        """
        config = config or RateLimitConfig()
        now = time.time()
        window_start = now - config.window_seconds

        with self._lock:
            try:
                with self._get_connection(timeout=5) as conn:
                    # 1. 检查source限流
                    source_count = conn.execute(
                        """
                        SELECT COUNT(*) FROM rate_limits
                        WHERE source = ? AND timestamp > ?
                        """,
                        (source, window_start),
                    ).fetchone()[0]

                    if source_count >= config.requests_per_window:
                        logger.warning(
                            f"Rate limit exceeded for source '{source}': "
                            f"{source_count}/{config.requests_per_window} in {config.window_seconds}s"
                        )
                        return False, {
                            "allowed": False,
                            "reason": "source_rate_limited",
                            "source_count": source_count,
                            "limit": config.requests_per_window,
                            "retry_after": self._calculate_retry_after(conn, source, window_start),
                        }

                    # 2. 检查target限流（如果指定）
                    if target:
                        target_count = conn.execute(
                            """
                            SELECT COUNT(*) FROM rate_limits
                            WHERE target = ? AND timestamp > ?
                            """,
                            (target, window_start),
                        ).fetchone()[0]

                        # Target限制更宽松（2倍）
                        if target_count >= config.requests_per_window * 2:
                            logger.warning(
                                f"Rate limit exceeded for target '{target}': "
                                f"{target_count}/{config.requests_per_window * 2} in {config.window_seconds}s"
                            )
                            return False, {
                                "allowed": False,
                                "reason": "target_rate_limited",
                                "target_count": target_count,
                                "limit": config.requests_per_window * 2,
                                "retry_after": self._calculate_retry_after(
                                    conn, target, window_start, is_target=True
                                ),
                            }

                    # 3. 记录本次请求
                    conn.execute(
                        """
                        INSERT INTO rate_limits (source, target, timestamp, eu_budget)
                        VALUES (?, ?, ?, ?)
                        """,
                        (source, target, now, eu_budget),
                    )

                    # 4. 清理过期记录（每100次请求清理一次）
                    if source_count % 100 == 0:
                        self._cleanup_old_records(conn, now - 3600)  # 保留1小时

                    conn.commit()

                    return True, {
                        "allowed": True,
                        "source_count": source_count + 1,
                        "source_limit": config.requests_per_window,
                        "target_count": target_count + 1 if target else 0,
                        "target_limit": config.requests_per_window * 2 if target else None,
                    }

            except sqlite3.OperationalError as e:
                logger.error(f"Database error in rate limiter: {e}")
                # 数据库故障时，保守策略：允许请求但记录警告
                return True, {"allowed": True, "warning": "rate_limiter_db_unavailable"}

    def _calculate_retry_after(
        self, conn: sqlite3.Connection, key: str, window_start: float, is_target: bool = False
    ) -> int:
        """计算建议的重试时间"""
        column = "target" if is_target else "source"
        oldest = conn.execute(
            f"SELECT MIN(timestamp) FROM rate_limits WHERE {column} = ? AND timestamp > ?",  # noqa: S608 — column from internal controlled mapping, not user input
            (key, window_start),
        ).fetchone()[0]

        if oldest:
            retry_after = int(60 - (time.time() - oldest))  # 假设60秒窗口
            return max(1, retry_after)
        return 60

    def _cleanup_old_records(self, conn: sqlite3.Connection, cutoff: float) -> None:
        """清理过期记录"""
        cursor = conn.execute("DELETE FROM rate_limits WHERE timestamp < ?", (cutoff,))
        if cursor.rowcount > 0:
            logger.debug(f"Cleaned up {cursor.rowcount} old rate limit records")
        conn.commit()

    def get_stats(self, source: str | None = None) -> dict:
        """
        获取限流统计信息

        Args:
            source: 可选，指定source获取详细统计

        Returns:
            统计信息字典
        """
        try:
            with self._get_connection(timeout=5) as conn:
                stats = {}

                # 总记录数
                total = conn.execute("SELECT COUNT(*) FROM rate_limits").fetchone()[0]
                stats["total_records"] = total

                # 最近1分钟的活动
                now = time.time()
                recent = conn.execute(
                    "SELECT COUNT(*) FROM rate_limits WHERE timestamp > ?", (now - 60,)
                ).fetchone()[0]
                stats["last_minute_requests"] = recent

                # Top 10活跃source
                top_sources = conn.execute(
                    """
                    SELECT source, COUNT(*) as count
                    FROM rate_limits
                    WHERE timestamp > ?
                    GROUP BY source
                    ORDER BY count DESC
                    LIMIT 10
                    """,
                    (now - 3600,),  # 最近1小时
                ).fetchall()
                stats["top_sources"] = [{"source": s[0], "count": s[1]} for s in top_sources]

                # 指定source的详细统计
                if source:
                    source_recent = conn.execute(
                        "SELECT COUNT(*) FROM rate_limits WHERE source = ? AND timestamp > ?",
                        (source, now - 60),
                    ).fetchone()[0]
                    stats["source_recent"] = source_recent

                return stats
        except sqlite3.Error as e:
            logger.error(f"Error getting rate limiter stats: {e}")
            return {"error": str(e)}

    def __del__(self) -> None:
        keeper = getattr(self, "_memory_keeper", None)
        if keeper is not None:
            try:
                keeper.close()
            except sqlite3.Error as exc:
                logger.debug("Failed to close memory keeper during destruction: %s", exc)


# 全局限流器实例
_global_limiter: PersistentRateLimiter | None = None


def get_rate_limiter(db_path: str | None = None) -> PersistentRateLimiter:
    """获取全局限流器实例"""
    global _global_limiter
    if _global_limiter is None:
        _global_limiter = PersistentRateLimiter(db_path)
    return _global_limiter
