from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: L3
Summary: Lightweight metrics collector for HarnessController observability.
Owner: bos-core
Version: 1.0.0
Authority: organs/D-Harness/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Harness Metrics ≡ Module
# 内涵 ≝ {Harness, Metrics}
# 外延 ≝ {e | e ∈ D-Harness ∧ implements(e, HarnessMetrics)}
# 功能 ⊢ {Harness_Metrics, Init_Harness, Validate_Metrics}
# =============================================================================
import logging
import time
from collections import defaultdict
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


_log = logging.getLogger(__name__)


class HarnessMetrics(BaseMembrane):
    """
    Lightweight in-process metrics collector for HarnessController.

    Tracks per-tool call counts, total / average latency, and event counters.
    Designed to be dependency-free so tests run without Prometheus installed.
    """

    def __init__(self) -> None:
        # call_id → {"count": int, "total_ms": float, "success": int, "error": int}
        super().__init__()
        self._calls: dict[str, dict[str, Any]] = defaultdict(
            lambda: {"count": 0, "total_ms": 0.0, "success": 0, "error": 0}
        )
        self._events: dict[str, int] = defaultdict(int)
        self._start_time: float = time.time()

    # ------------------------------------------------------------------
    # Primary API used by HarnessController
    # ------------------------------------------------------------------

    def record_tool_call(
        self,
        tool_id: str,
        action: str,
        status: str,
        latency_ms: float,
    ) -> None:
        """Record a single tool invocation with its outcome and latency."""
        key = f"{tool_id}.{action}"
        bucket = self._calls[key]
        bucket["count"] += 1
        bucket["total_ms"] += latency_ms
        if status in ("success", "ok"):
            bucket["success"] += 1
        else:
            bucket["error"] += 1

    def record_call(
        self,
        tool_id: str,
        latency_ms: float,
        success: bool,
    ) -> None:
        """Record a call result (simplified variant used by callers without action)."""
        bucket = self._calls[tool_id]
        bucket["count"] += 1
        bucket["total_ms"] += latency_ms
        if success:
            bucket["success"] += 1
        else:
            bucket["error"] += 1

    def increment(self, event_name: str, delta: int = 1) -> None:
        """Increment a named counter."""
        self._events[event_name] += delta

    # ------------------------------------------------------------------
    # Stats / reporting
    # ------------------------------------------------------------------

    def get_stats(self) -> dict[str, Any]:
        """Return a snapshot of all collected metrics."""
        stats: dict[str, Any] = {
            "uptime_seconds": round(time.time() - self._start_time, 2),
            "events": dict(self._events),
            "calls": {},
        }
        for key, bucket in self._calls.items():
            count = bucket["count"]
            avg_ms = bucket["total_ms"] / count if count else 0.0
            stats["calls"][key] = {
                "count": count,
                "success": bucket["success"],
                "error": bucket["error"],
                "avg_latency_ms": round(avg_ms, 3),
                "total_latency_ms": round(bucket["total_ms"], 3),
            }
        return stats

    def reset(self) -> None:
        """Clear all collected metrics (useful for testing)."""
        self._calls.clear()
        self._events.clear()
        self._start_time = time.time()
