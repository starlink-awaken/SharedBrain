from __future__ import annotations

"""
---
Type: Organ
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Metrics collection for StateMgmt component.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# State Mgmt Metrics ≡ Module
# 内涵 ≝ {State, Mgmt, Metrics}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, StateMgmtMetrics)}
# 功能 ⊢ {State_Mgmt, Mgmt_Metrics, Metrics_Init}
# =============================================================================



import logging
import time
from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.organs.state_mgmt import StateMgmt, StateTransition

_log = logging.getLogger(__name__)


@dataclass
class StateMgmtMetrics:
    """Metrics collector for StateMgmt.

    Attributes:
        transition_count: Total number of transitions
        transition_latency_sum: Sum of all transition latencies
        history_query_count: Number of history queries
        history_query_latency_sum: Sum of history query latencies
        hook_execution_count: Number of hook executions
        hook_execution_latency_sum: Sum of hook execution latencies
    """

    transition_count: int = 0
    transition_latency_sum: float = 0.0
    transition_latency_count: int = 0
    history_query_count: int = 0
    history_query_latency_sum: float = 0.0
    hook_execution_count: int = 0
    hook_execution_latency_sum: float = 0.0
    failed_transitions: int = 0

    def record_transition(self, latency_ms: float, success: bool = True) -> None:
        """Record a state transition metric.

        Args:
            latency_ms: Transition latency in milliseconds
            success: Whether the transition succeeded
        """
        self.transition_count += 1
        self.transition_latency_sum += latency_ms
        self.transition_latency_count += 1
        if not success:
            self.failed_transitions += 1

    def record_history_query(self, latency_ms: float) -> None:
        """Record a history query metric.

        Args:
            latency_ms: Query latency in milliseconds
        """
        self.history_query_count += 1
        self.history_query_latency_sum += latency_ms

    def record_hook_execution(self, latency_ms: float) -> None:
        """Record a hook execution metric.

        Args:
            latency_ms: Hook execution latency in milliseconds
        """
        self.hook_execution_count += 1
        self.hook_execution_latency_sum += latency_ms

    @property
    def avg_transition_latency(self) -> float:
        """Average transition latency in milliseconds."""
        if self.transition_latency_count == 0:
            return 0.0
        return self.transition_latency_sum / self.transition_latency_count

    @property
    def avg_history_query_latency(self) -> float:
        """Average history query latency in milliseconds."""
        if self.history_query_count == 0:
            return 0.0
        return self.history_query_latency_sum / self.history_query_count

    @property
    def avg_hook_execution_latency(self) -> float:
        """Average hook execution latency in milliseconds."""
        if self.hook_execution_count == 0:
            return 0.0
        return self.hook_execution_latency_sum / self.hook_execution_count

    @property
    def failure_rate(self) -> float:
        """Transition failure rate (0.0 - 1.0)."""
        if self.transition_count == 0:
            return 0.0
        return self.failed_transitions / self.transition_count

    def to_dict(self) -> dict[str, Any]:
        """Convert metrics to dictionary."""
        return {
            "transition_count": self.transition_count,
            "avg_transition_latency_ms": round(self.avg_transition_latency, 3),
            "history_query_count": self.history_query_count,
            "avg_history_query_latency_ms": round(self.avg_history_query_latency, 3),
            "hook_execution_count": self.hook_execution_count,
            "avg_hook_execution_latency_ms": round(self.avg_hook_execution_latency, 3),
            "failed_transitions": self.failed_transitions,
            "failure_rate": round(self.failure_rate, 4),
        }


class InstrumentedStateMgmt(StateMgmt):
    """StateMgmt with built-in metrics collection."""

    def __init__(self, *args, **kwargs) -> None:
        """Initialize with metrics collection."""
        super().__init__(*args, **kwargs)
        self.metrics = StateMgmtMetrics()

    async def transition(self, *args, **kwargs) -> StateTransition:
        """Execute transition with metrics."""
        start = time.perf_counter()
        success = True

        try:
            result = await super().transition(*args, **kwargs)
            return result
        except Exception:
            success = False
            raise
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            self.metrics.record_transition(elapsed_ms, success)

    def get_history(self, *args, **kwargs) -> list[StateTransition]:
        """Get history with metrics."""
        start = time.perf_counter()
        result = super().get_history(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        self.metrics.record_history_query(elapsed_ms)
        return result

    def _trigger_hooks(self, transition: StateTransition) -> None:
        """Trigger hooks with metrics."""
        start = time.perf_counter()
        super()._trigger_hooks(transition)
        elapsed_ms = (time.perf_counter() - start) * 1000
        self.metrics.record_hook_execution(elapsed_ms)

    def get_metrics(self) -> dict[str, Any]:
        """Get current metrics."""
        return self.metrics.to_dict()


def get_state_mgmt_metrics(mgmt: StateMgmt) -> dict[str, Any] | None:
    """Get metrics from a StateMgmt instance if instrumented.

    Args:
        mgmt: StateMgmt instance

    Returns:
        Metrics dictionary or None if not instrumented
    """
    if isinstance(mgmt, InstrumentedStateMgmt):
        return mgmt.get_metrics()
    return None
