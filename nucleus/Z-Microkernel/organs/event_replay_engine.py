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
# Event Replay Engine ≡ Engine
# 内涵 ≝ {Event, Replay, Engine}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, EventReplayEngine)}
# 功能 ⊢ {Event_Replay, Replay_Engine, Engine_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import bisect
import logging
import time
from dataclasses import dataclass, field

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

logger = logging.getLogger(__name__)


@dataclass
class StoredEvent:
    event_id: str
    topic: str
    payload: dict
    timestamp: float = field(default_factory=time.time)


@dataclass
class ReplayFilter:
    topic: str | None = None
    since: float | None = None
    until: float | None = None
    limit: int = 100


class EventReplayEngine(BaseMembrane):
    """Append-only event log with timestamp-indexed replay."""

    def __init__(self, metadata_path: str = "event_replay_engine"):
        super().__init__(metadata_path=metadata_path)
        self._events: list[StoredEvent] = []
        self._timestamps: list[float] = []  # parallel list for bisect

    # ------------------------------------------------------------------
    # Write path
    # ------------------------------------------------------------------

    def store_event(self, event: StoredEvent) -> None:
        idx = bisect.bisect_right(self._timestamps, event.timestamp)
        self._events.insert(idx, event)
        self._timestamps.insert(idx, event.timestamp)

    # ------------------------------------------------------------------
    # Replay / query
    # ------------------------------------------------------------------

    def replay(self, filt: ReplayFilter) -> list[StoredEvent]:
        lo = 0
        hi = len(self._events)
        if filt.since is not None:
            lo = bisect.bisect_left(self._timestamps, filt.since)
        if filt.until is not None:
            hi = bisect.bisect_right(self._timestamps, filt.until)

        results: list[StoredEvent] = []
        for ev in self._events[lo:hi]:
            if filt.topic is not None and ev.topic != filt.topic:
                continue
            results.append(ev)
            if len(results) >= filt.limit:
                break
        return results

    def replay_by_topic(
        self, topic: str, since: float = 0
    ) -> list[StoredEvent]:
        return self.replay(ReplayFilter(topic=topic, since=since))

    def get_event_count(self) -> int:
        return len(self._events)

    def get_topic_stats(self) -> dict[str, int]:
        stats: dict[str, int] = {}
        for ev in self._events:
            stats[ev.topic] = stats.get(ev.topic, 0) + 1
        return stats

    def prune_before(self, timestamp: float) -> int:
        idx = bisect.bisect_left(self._timestamps, timestamp)
        removed = idx
        self._events = self._events[idx:]
        self._timestamps = self._timestamps[idx:]
        return removed

    def get_latest(self, topic: str, n: int = 1) -> list[StoredEvent]:
        matched: list[StoredEvent] = []
        for ev in reversed(self._events):
            if ev.topic == topic:
                matched.append(ev)
                if len(matched) >= n:
                    break
        matched.reverse()
        return matched
