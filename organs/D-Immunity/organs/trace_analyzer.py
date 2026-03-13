"""
---
Type: Organ
Status: ACTIVE
Owner: "@Prime"
--- 
"""
from __future__ import annotations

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

    def __init__(self, window_seconds: float = 1.0, max_calls_per_second: int = 50):
        self.window_seconds = window_seconds
        self.max_calls_per_second = max_calls_per_second
        
        # 滑动窗口: trace_id -> deque of timestamps
        self._history: dict[str, deque[float]] = defaultdict(lambda: deque())
        self._quarantined: set[str] = set()

    def record_call(self, trace_id: str) -> bool:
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
        
        # 1. 清理过期数据
        while window and window[0] < now - self.window_seconds:
            window.popleft()
            
        # 2. 增加新记录
        window.append(now)
        
        # 3. 阈值检查
        if len(window) > self.max_calls_per_second:
            _log.error("🚨 [Immunity] METABOLIC STORM detected for trace %s! Calls: %d/s", trace_id, len(window))
            self._quarantined.add(trace_id)
            return False
            
        return True

    def is_quarantined(self, trace_id: str) -> bool:
        return trace_id in self._quarantined

    def release(self, trace_id: str):
        if trace_id in self._quarantined:
            self._quarantined.remove(trace_id)
            self._history.pop(trace_id, None)
            _log.info("🛡️ [Immunity] Trace %s released from quarantine.", trace_id)

# 全局单例 (由 ImmunityGuard 持有)
analyzer = TraceAnalyzer()
