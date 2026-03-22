"""
---
Type: Organ
Status: Active
Layer: L4
Domain: D-Excretion
Owner: '@Prime'
Constraint: '[!!] RESOURCE_CLEANUP'
Summary: LessonCache — L2经验教训缓存层，存储CognitiveLoop提取的经验教训
Tags:
- cache
- lessons
- ttl
- cognitive-loop
Authority: organs/D-Excretion/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Lesson Cache ≡ Cache Layer
# 内涵 ≝ {Lesson, Cache, TTL}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, LessonCache)}
# 功能 ⊢ {Store_Lesson, Retrieve_Lessons, Apply_TTL}
# =============================================================================
import json
import logging
import threading
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

try:
    from organs.D_Excretion.organs.archive_manager import ArchiveManager
except ImportError:
    ArchiveManager = None  # type: ignore[assignment,misc]

_log = logging.getLogger(__name__)

__all__ = [
    "LessonCache",
]

# Default TTL: 30 days in seconds
_DEFAULT_TTL_SECONDS = 30 * 24 * 3600  # 2592000


class LessonCache(BaseMembrane):
    """L2经验教训缓存层，存储从CognitiveLoop提取的经验教训。

    提供基于TTL的经验教训存储和检索，内部使用ArchiveManager作为持久化后端。
    默认TTL为30天，支持自定义过期时间。
    """

    def __init__(
        self,
        db_path: Path | None = None,
        default_ttl: float = _DEFAULT_TTL_SECONDS,
    ) -> None:
        """初始化LessonCache。

        Args:
            db_path: SQLite数据库路径，默认使用ArchiveManager的默认路径
            default_ttl: 默认TTL（秒），默认30天
        """
        super().__init__(metadata_path="organs/D-Excretion/organs/lesson_cache.py")
        self._default_ttl = default_ttl
        self._lock: threading.Lock = threading.Lock()

        if ArchiveManager is None:
            _log.error("[LessonCache] ArchiveManager not available - running in degraded mode")
            self._archive_manager = None
        else:
            self._archive_manager = ArchiveManager(db_path=db_path)
            _log.debug("[LessonCache] initialized with db=%s", db_path)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def store_lesson(
        self,
        lesson: dict[str, Any],
        ttl: float | None = None,
    ) -> str:
        """存储一条经验教训到缓存。

        Args:
            lesson: 经验教训数据（dict格式）
            ttl: 过期时间（秒），None表示使用默认TTL

        Returns:
            存储的key（可用于后续检索）

        Raises:
            RuntimeError: 如果ArchiveManager不可用
        """
        if self._archive_manager is None:
            raise RuntimeError("ArchiveManager not available - cannot store lesson")

        if not isinstance(lesson, dict):
            raise TypeError(f"lesson must be dict, got {type(lesson)}")

        # 生成唯一key: lesson:{timestamp}:{uuid}
        timestamp = datetime.now(UTC).strftime("%Y%m%d%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        key = f"lesson:{timestamp}:{unique_id}"

        # 使用指定的TTL或默认TTL
        effective_ttl = ttl if ttl is not None else self._default_ttl

        with self._lock:
            self._archive_manager.archive(key=key, data=lesson, ttl=effective_ttl)
            _log.debug(
                "[LessonCache] stored lesson key=%s ttl=%s bytes=%d",
                key,
                effective_ttl,
                len(json.dumps(lesson)),
            )

        return key

    def retrieve_lessons(
        self,
        limit: int = 100,
        query: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """检索经验教训。

        Args:
            limit: 最大返回数量
            query: 可选的过滤条件（暂未实现，为未来扩展预留）

        Returns:
            经验教训列表，每个元素包含{key, lesson, created, expires}
        """
        if self._archive_manager is None:
            _log.warning("[LessonCache] ArchiveManager not available - returning empty list")
            return []

        results = []
        with self._lock:
            archives = self._archive_manager.list_archives()

            for meta in archives[:limit]:
                if meta.get("expired", False):
                    continue  # 跳过已过期条目

                key = meta["key"]
                if not key.startswith("lesson:"):
                    continue  # 只返回lesson相关的条目

                lesson_data = self._archive_manager.retrieve(key)
                if lesson_data is not None:
                    results.append(
                        {
                            "key": key,
                            "lesson": lesson_data,
                            "created": meta.get("created"),
                            "expires": meta.get("expires"),
                        }
                    )

        _log.debug("[LessonCache] retrieved %d lessons", len(results))
        return results

    def apply_ttl(self) -> int:
        """清理过期的经验教训。

        Returns:
            清理的条目数量
        """
        if self._archive_manager is None:
            _log.warning("[LessonCache] ArchiveManager not available - no cleanup performed")
            return 0

        with self._lock:
            purged = self._archive_manager.purge_expired()

        _log.info("[LessonCache] applied TTL, purged %d expired lessons", purged)
        return purged

    def get_stats(self) -> dict[str, Any]:
        """获取缓存统计信息。

        Returns:
            包含total, active, expired等统计信息的字典
        """
        if self._archive_manager is None:
            return {"total": 0, "active": 0, "expired": 0, "degraded": True}

        with self._lock:
            archives = self._archive_manager.list_archives()
            lesson_archives = [a for a in archives if a.get("key", "").startswith("lesson:")]

        return {
            "total": len(lesson_archives),
            "active": sum(1 for a in lesson_archives if not a.get("expired", False)),
            "expired": sum(1 for a in lesson_archives if a.get("expired", False)),
            "degraded": False,
        }
