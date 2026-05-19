from __future__ import annotations

"""
---
Type: Archetype
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Summary: 'Canonical implementation of full-chain trace-based anomaly detection.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Trace Analyzer ≡ Module
# 内涵 ≝ {Trace, Analyzer}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, TraceAnalyzer)}
# 功能 ⊢ {Trace_Analyzer, Init_Trace, Validate_Analyzer}
# =============================================================================



import logging
import time
from collections import defaultdict, deque
from typing import Any

_log = logging.getLogger(__name__)


class TraceAnalyzerArchetype:
    """
    [RFC-004] 溯源分析原型。
    职责: 检测跨膜调用的频率、突发性和递归深度。
    """

    def __init__(
        self,
        window_seconds: float = 1.0,
        max_calls_per_second: int = 50,
        max_burst: int = 20,
        burst_window: float = 0.1,
        max_depth: int = 10,
    ):
        self.window_seconds = window_seconds
        self.max_calls_per_second = max_calls_per_second
        self.max_burst = max_burst
        self.burst_window = burst_window
        self.max_depth = max_depth

        self._history: dict[str, deque[float]] = defaultdict(lambda: deque())
        self._quarantined: set[str] = set()

    def record_call(self, trace_id: str, metadata: dict[str, Any] | None = None) -> bool:
        """记录并评估 Trace 健康度。"""
        if not trace_id or trace_id in self._quarantined:
            return False

        now = time.time()
        window = self._history[trace_id]

        while window and window[0] < now - self.window_seconds:
            window.popleft()

        depth = (metadata or {}).get("depth", 0)
        if depth > self.max_depth:
            self.quarantine(trace_id, f"Recursion depth {depth} exceeds limit {self.max_depth}")
            return False

        window.append(now)

        if len(window) > self.max_calls_per_second:
            self.quarantine(
                trace_id, f"RPS {len(window)} exceeds limit {self.max_calls_per_second}"
            )
            return False

        burst_count = sum(1 for t in window if t >= now - self.burst_window)
        if burst_count > self.max_burst:
            self.quarantine(
                trace_id,
                f"Burst {burst_count} in {self.burst_window}s exceeds limit {self.max_burst}",
            )
            return False

        return True

    def is_quarantined(self, trace_id: str) -> bool:
        return trace_id in self._quarantined

    def quarantine(self, trace_id: str, reason: str = "Manual"):
        self._quarantined.add(trace_id)
        _log.warning(f"🚨 [Archetype] Trace {trace_id} QUARANTINED: {reason}")

    def release(self, trace_id: str):
        if trace_id in self._quarantined:
            self._quarantined.remove(trace_id)
            self._history.pop(trace_id, None)
