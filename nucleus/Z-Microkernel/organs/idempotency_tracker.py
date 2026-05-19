from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Idempotency Tracker ≡ Tracker
# 内涵 ≝ {Idempotency, Tracker}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, IdempotencyTracker)}
# 功能 ⊢ {Idempotency_Tracker, Init_Idempotency, Validate_Tracker}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import logging
import time
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class IdempotencyRecord:
    key: str
    result: dict | None = None
    created_at: float = field(default_factory=time.time)
    ttl_seconds: int = 86400


class IdempotencyTracker:
    """Tracks message idempotency keys to prevent duplicate processing."""

    def __init__(self, metadata_path: str = "idempotency_tracker"):
        self._records: dict[str, IdempotencyRecord] = {}
        self._duplicates_prevented: int = 0

    # ------------------------------------------------------------------
    # Core API
    # ------------------------------------------------------------------

    def check_and_set(
        self, key: str, ttl_seconds: int = 86400
    ) -> tuple[bool, dict | None]:
        existing = self._records.get(key)
        if existing is not None and not self._is_expired(existing):
            self._duplicates_prevented += 1
            return True, existing.result
        record = IdempotencyRecord(
            key=key,
            created_at=time.time(),
            ttl_seconds=ttl_seconds,
        )
        self._records[key] = record
        return False, None

    def set_result(self, key: str, result: dict) -> None:
        record = self._records.get(key)
        if record is not None:
            record.result = result

    def is_duplicate(self, key: str) -> bool:
        record = self._records.get(key)
        if record is None:
            return False
        return not self._is_expired(record)

    def get_cached_result(self, key: str) -> dict | None:
        record = self._records.get(key)
        if record is None or self._is_expired(record):
            return None
        return record.result

    # ------------------------------------------------------------------
    # Maintenance
    # ------------------------------------------------------------------

    def gc_expired(self) -> int:
        to_remove = [
            k for k, v in self._records.items() if self._is_expired(v)
        ]
        for k in to_remove:
            del self._records[k]
        return len(to_remove)

    def get_stats(self) -> dict:
        return {
            "total_keys": len(self._records),
            "duplicates_prevented": self._duplicates_prevented,
        }

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    @staticmethod
    def _is_expired(record: IdempotencyRecord) -> bool:
        return (time.time() - record.created_at) > record.ttl_seconds
