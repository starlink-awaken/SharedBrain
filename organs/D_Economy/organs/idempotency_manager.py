from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: organs/D-Economy/AGENTS.md
Purpose: Idempotency manager to prevent duplicate energy billing
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Idempotency Manager ≡ Manager
# 内涵 ≝ {Idempotency, Manager}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, IdempotencyManager)}
# 功能 ⊢ {Idempotency_Manager, Init_Idempotency, Validate_Manager}
# =============================================================================



import hashlib
import json
import logging
import time
from collections import OrderedDict
from dataclasses import dataclass
from pathlib import Path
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
    - 持久化到 JSON 文件，进程重启后可恢复（LRU 策略）
    """

    DEFAULT_WINDOW_SECONDS: float = 10.0
    DEFAULT_MAX_RECORDS: int = 1000
    _PERSIST_FILE = "idempotency_cache.json"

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

        # 持久化路径
        self._persist_path = self._get_persist_path()
        self._persist_path.parent.mkdir(parents=True, exist_ok=True)

        # 启动时恢复缓存
        self._restore_from_disk()

        _log.info(
            "[IdempotencyManager] Initialized (window=%ss, max=%d, persist=%s)",
            window_seconds,
            max_records,
            self._persist_path,
        )

    def _get_persist_path(self) -> Path:
        """获取持久化文件路径"""
        try:
            from nucleus.Z_Microkernel.facades import get_path_resolver

            resolver = get_path_resolver()
            base = resolver.get_project_root() / ".runtime"
        except (ImportError, AttributeError, OSError, RuntimeError):
            base = Path("/tmp")
        return base / "economy" / self._PERSIST_FILE

    def _persist_to_disk(self) -> None:
        """持久化缓存到磁盘"""
        try:
            data = {
                key: {
                    "trace_id": rec.trace_id,
                    "source": rec.source,
                    "amount": rec.amount,
                    "processed_at": rec.processed_at,
                }
                for key, rec in self._cache.items()
            }
            with open(self._persist_path, "w", encoding="utf-8") as f:
                json.dump(data, f)
        except (OSError, TypeError, ValueError) as e:
            _log.debug("[IdempotencyManager] Failed to persist cache: %s", e)

    def _restore_from_disk(self) -> None:
        """从磁盘恢复缓存（仅恢复未过期的记录）"""
        if not self._persist_path.exists():
            return
        try:
            with open(self._persist_path, encoding="utf-8") as f:
                data = json.load(f)
            now = time.time()
            cutoff = now - self._window_seconds
            restored = 0
            for key, rec_data in data.items():
                if rec_data["processed_at"] >= cutoff:
                    self._cache[key] = IdempotentRecord(**rec_data)
                    restored += 1
            if restored > 0:
                _log.info(
                    "[IdempotencyManager] Restored %d records from disk",
                    restored,
                )
        except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as e:
            _log.debug("[IdempotencyManager] Failed to restore cache: %s", e)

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
        # Use repr() for precise float representation — avoids collisions from
        # the .10f format where different floats can produce the same string.
        content = f"{trace_id}:{repr(amount)}"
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
