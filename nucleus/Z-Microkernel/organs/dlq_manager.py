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
# Dlq Manager ≡ Manager
# 内涵 ≝ {Dlq, Manager}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DlqManager)}
# 功能 ⊢ {Dlq_Manager, Init_Dlq, Validate_Manager}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import logging
import time
import uuid
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class DeadLetter:
    letter_id: str
    original_topic: str
    payload: dict
    failure_reason: str
    failed_at: float = field(default_factory=time.time)
    retry_count: int = 0
    max_retries: int = 3


class DLQManager:
    """Dead-letter queue for messages that failed processing."""

    def __init__(self, metadata_path: str = "dlq_manager"):
        self._metadata_path = metadata_path
        self._letters: dict[str, DeadLetter] = {}

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def add_to_dlq(
        self,
        topic: str,
        payload: dict,
        failure_reason: str,
        max_retries: int = 3,
    ) -> str:
        letter = DeadLetter(
            letter_id=str(uuid.uuid4()),
            original_topic=topic,
            payload=payload,
            failure_reason=failure_reason,
            failed_at=time.time(),
            max_retries=max_retries,
        )
        self._letters[letter.letter_id] = letter
        return letter.letter_id

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    def get_dlq_messages(
        self, limit: int = 100, topic: str | None = None
    ) -> list[DeadLetter]:
        result: list[DeadLetter] = []
        for dl in self._letters.values():
            if topic is not None and dl.original_topic != topic:
                continue
            result.append(dl)
            if len(result) >= limit:
                break
        return result

    def get_dlq_size(self) -> int:
        return len(self._letters)

    def get_dlq_stats(self) -> dict:
        by_topic: dict[str, int] = {}
        by_reason: dict[str, int] = {}
        for dl in self._letters.values():
            by_topic[dl.original_topic] = (
                by_topic.get(dl.original_topic, 0) + 1
            )
            by_reason[dl.failure_reason] = (
                by_reason.get(dl.failure_reason, 0) + 1
            )
        return {
            "total": len(self._letters),
            "by_topic": by_topic,
            "by_reason": by_reason,
        }

    # ------------------------------------------------------------------
    # Retry / discard
    # ------------------------------------------------------------------

    def resubmit(self, letter_id: str) -> bool:
        dl = self._letters.get(letter_id)
        if dl is None:
            return False
        if dl.retry_count >= dl.max_retries:
            return False
        dl.retry_count += 1
        del self._letters[letter_id]
        return True

    def discard(self, letter_id: str) -> bool:
        return self._letters.pop(letter_id, None) is not None

    # ------------------------------------------------------------------
    # Maintenance
    # ------------------------------------------------------------------

    def purge_old(self, max_age_seconds: float = 604800) -> int:
        now = time.time()
        to_remove = [
            lid
            for lid, dl in self._letters.items()
            if (now - dl.failed_at) > max_age_seconds
        ]
        for lid in to_remove:
            del self._letters[lid]
        return len(to_remove)
