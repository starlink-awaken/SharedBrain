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
# Priority Event Queue ≡ Module
# 内涵 ≝ {Priority, Event, Queue}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PriorityEventQueue)}
# 功能 ⊢ {Priority_Event, Event_Queue, Queue_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import heapq
import logging
import time
from dataclasses import dataclass, field
from enum import IntEnum

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

logger = logging.getLogger(__name__)


class PriorityLevel(IntEnum):
    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3


@dataclass(order=False)
class PriorityEvent:
    event_id: str
    priority: PriorityLevel
    topic: str
    payload: dict
    timestamp: float = field(default_factory=time.time)

    def __lt__(self, other: PriorityEvent) -> bool:
        if self.priority != other.priority:
            return self.priority < other.priority
        return self.timestamp < other.timestamp


class PriorityEventQueue(BaseMembrane):
    """Priority-based event queue backed by a binary heap."""

    def __init__(self, metadata_path: str = "priority_event_queue"):
        super().__init__(metadata_path=metadata_path)
        self._heap: list[PriorityEvent] = []
        self._stats = {
            "enqueued": 0,
            "dequeued": 0,
            "dropped": 0,
        }
        self._dropped_by_priority: dict[PriorityLevel, int] = dict.fromkeys(PriorityLevel, 0)

    # ------------------------------------------------------------------
    # Core API
    # ------------------------------------------------------------------

    def enqueue(self, event: PriorityEvent) -> None:
        heapq.heappush(self._heap, event)
        self._stats["enqueued"] += 1

    def dequeue(self) -> PriorityEvent | None:
        if not self._heap:
            return None
        event = heapq.heappop(self._heap)
        self._stats["dequeued"] += 1
        return event

    def peek(self) -> PriorityEvent | None:
        return self._heap[0] if self._heap else None

    def size(self) -> int:
        return len(self._heap)

    def size_by_priority(self) -> dict[PriorityLevel, int]:
        counts: dict[PriorityLevel, int] = dict.fromkeys(PriorityLevel, 0)
        for ev in self._heap:
            counts[ev.priority] += 1
        return counts

    # ------------------------------------------------------------------
    # Back-pressure
    # ------------------------------------------------------------------

    def apply_backpressure(self, max_low: int = 1000) -> int:
        low_count = sum(
            1 for ev in self._heap if ev.priority == PriorityLevel.LOW
        )
        if low_count <= max_low:
            return 0
        to_drop = low_count - max_low
        kept: list[PriorityEvent] = []
        dropped = 0
        for ev in self._heap:
            if ev.priority == PriorityLevel.LOW and dropped < to_drop:
                dropped += 1
                continue
            kept.append(ev)
        heapq.heapify(kept)
        self._heap = kept
        self._stats["dropped"] += dropped
        self._dropped_by_priority[PriorityLevel.LOW] += dropped
        return dropped

    # ------------------------------------------------------------------
    # Stats
    # ------------------------------------------------------------------

    def get_stats(self) -> dict:
        return {
            "enqueued": self._stats["enqueued"],
            "dequeued": self._stats["dequeued"],
            "dropped": self._stats["dropped"],
            "current_size": len(self._heap),
            "dropped_by_priority": {
                p.name: c for p, c in self._dropped_by_priority.items()
            },
        }
