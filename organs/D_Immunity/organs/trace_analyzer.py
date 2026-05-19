from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Owner: "@Prime"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Trace Analyzer ≡ Module
# 内涵 ≝ {Trace, Analyzer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TraceAnalyzer)}
# 功能 ⊢ {Trace_Analyzer, Init_Trace, Validate_Analyzer}
# =============================================================================



import logging
import time
from collections import defaultdict, deque
from typing import Any

_log = logging.getLogger(__name__)


class TraceAnalyzer:
    """
    [RFC-004] 全链路追踪分析器。
    职责: 检测代谢风暴 (Metabolic Storm) 和异常递归模式。
    """

    def __init__(
        self,
        window_seconds: float = 1.0,
        max_calls_per_second: int = 50,
        max_burst: int = 20,
        burst_window: float = 0.1,
        max_depth: int = 10,
    ) -> None:
        self.window_seconds = window_seconds
        self.max_calls_per_second = max_calls_per_second
        self.max_burst = max_burst
        self.burst_window = burst_window
        self.max_depth = max_depth

        # 滑动窗口: trace_id -> deque of timestamps
        self._history: dict[str, deque[float]] = defaultdict(lambda: deque())
        self._quarantined: set[str] = set()

    def record_call(self, trace_id: str, metadata: dict[str, Any] | None = None) -> bool:
        """
        记录一次跨膜调用。
        返回: True 如果 Trace 依然健康, False 如果触发熔断。
        """
        if not trace_id:
            return True

        if trace_id in self._quarantined:
            return False

        now = time.time()
        window = self._history[trace_id]

        # 1. 清理过期数据 (秒级窗口)
        while window and window[0] < now - self.window_seconds:
            window.popleft()

        # 2. 启发式检测: 深度检查 (RFC-004 Depth Guard)
        depth = (metadata or {}).get("depth", 0)
        if depth > self.max_depth:
            _log.error(
                "🚨 [Immunity] RECURSION BOMB detected for trace %s! Depth: %d", trace_id, depth
            )
            self._quarantined.add(trace_id)
            return False

        # 3. 增加新记录
        window.append(now)

        # 4. 启发式检测: 代谢风暴 (Metabolic Storm)

        # 4.1 RPS 检查
        if len(window) > self.max_calls_per_second:
            _log.error(
                "🚨 [Immunity] METABOLIC STORM (RPS) detected for trace %s! Calls: %d/s",
                trace_id,
                len(window),
            )
            self._quarantined.add(trace_id)
            return False

        # 4.2 突发流量 (Burst) 检查
        burst_count = sum(1 for t in window if t >= now - self.burst_window)
        if burst_count > self.max_burst:
            _log.error(
                "🚨 [Immunity] METABOLIC STORM (BURST) detected for trace %s! Calls: %d in %.1fs",
                trace_id,
                burst_count,
                self.burst_window,
            )
            self._quarantined.add(trace_id)
            return False

        return True

    def is_quarantined(self, trace_id: str) -> bool:
        return trace_id in self._quarantined

    def quarantine(self, trace_id: str, reason: str = "Manual quarantine") -> None:
        """正式将 Trace 隔离。"""
        if trace_id:
            self._quarantined.add(trace_id)
            _log.warning(
                "🚨 [Immunity] Trace %s formally QUARANTINED. Reason: %s", trace_id, reason
            )

    def release(self, trace_id: str) -> None:
        if trace_id in self._quarantined:
            self._quarantined.remove(trace_id)
            self._history.pop(trace_id, None)
            _log.info("🛡️ [Immunity] Trace %s released from quarantine.", trace_id)


# 全局单例 (由 ImmunityGuard 持有)
analyzer = TraceAnalyzer()
