"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: organs/D-Economy/AGENTS.md
Purpose: Idempotency manager to prevent duplicate energy billing
---
"""

from __future__ import annotations

import hashlib
import logging
import time
from collections import OrderedDict
from dataclasses import dataclass
from threading import Lock
from typing import Any

_log = logging.getLogger(__name__)


@dataclass
class IdempotentRecord:
    """幂等记录"""

    trace_id: str
    source: str  # "eventbus" or "coordinator"
    amount: float
    processed_at: float


class IdempotencyManager:
    """
    幂等性管理器 - 防止能量流重复计费

    设计:
    - 使用 trace_id 作为幂等键
    - 维护滑动窗口缓存（默认 10 秒）
    - 支持两种来源：EventBus 和 Coordinator
    - 任一来源处理后，另一来源会被去重
    """

    DEFAULT_WINDOW_SECONDS: float = 10.0
    DEFAULT_MAX_RECORDS: int = 1000

    def __init__(
        self,
        window_seconds: float = DEFAULT_WINDOW_SECONDS,
        max_records: int = DEFAULT_MAX_RECORDS,
    ) -> None:
        self._window_seconds = window_seconds
        self._max_records = max_records

        # 使用 OrderedDict 实现 LRU 缓存
        self._cache: OrderedDict[str, IdempotentRecord] = OrderedDict()
        self._lock = Lock()

        _log.info(
            "[IdempotencyManager] Initialized (window=%ss, max=%d)",
            window_seconds,
            max_records,
        )

    def check_and_mark(
        self,
        trace_id: str,
        source: str,
        amount: float,
    ) -> tuple[bool, IdempotentRecord | None]:
        """
        检查并标记幂等操作

        返回:
            (should_process, existing_record)
            - should_process: True 表示应该处理，False 表示已处理过
            - existing_record: 如果已处理过，返回原记录
        """
        if not trace_id:
            # 没有 trace_id，无法去重，直接处理
            return True, None

        now = time.time()
        key = self._make_key(trace_id, amount)

        with self._lock:
            # 清理过期记录
            self._cleanup_expired(now)

            # 检查是否已存在
            if key in self._cache:
                existing = self._cache[key]
                _log.info(
                    "[IdempotencyManager] Duplicate detected: "
                    "trace_id=%s, source=%s, existing_source=%s",
                    trace_id,
                    source,
                    existing.source,
                )
                return False, existing

            # 记录新操作
            record = IdempotentRecord(
                trace_id=trace_id,
                source=source,
                amount=amount,
                processed_at=now,
            )
            self._cache[key] = record

            # 维护 LRU 顺序
            self._cache.move_to_end(key)

            # 限制缓存大小
            while len(self._cache) > self._max_records:
                self._cache.popitem(last=False)

            return True, None

    def _make_key(self, trace_id: str, amount: float) -> str:
        """生成幂等键"""
        # 包含 trace_id 和 amount，防止同一 trace_id 下不同金额的操作被误判
        content = f"{trace_id}:{amount:.10f}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    def _cleanup_expired(self, now: float) -> None:
        """清理过期记录（必须在持有锁时调用）"""
        cutoff = now - self._window_seconds
        expired_keys = [
            key for key, record in self._cache.items()
            if record.processed_at < cutoff
        ]
        for key in expired_keys:
            del self._cache[key]

    def get_stats(self) -> dict[str, Any]:
        """获取统计信息"""
        with self._lock:
            return {
                "cache_size": len(self._cache),
                "window_seconds": self._window_seconds,
                "max_records": self._max_records,
            }
