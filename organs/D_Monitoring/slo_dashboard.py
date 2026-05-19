from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L3
Summary: SLO dashboard — track P50/P95/P99 latencies and display with ASCII table. (M8/WS-P)
Tags:
  - monitoring
  - slo
  - latency
  - observability
---

SLO (Service Level Objective) dashboard for B-OS.

Provides:
- ``LatencyWindow``   — rolling window of latency samples with percentile maths
- ``SLODashboard``    — multi-operation tracker with ASCII render
- ``get_slo_dashboard`` — process-global singleton
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# SLODashboard ≡ Module
# 内涵 ≝ {LatencyWindow, SLODashboard, get_slo_dashboard}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, SLODashboard)}
# 功能 ⊢ {Record_Latency, Compute_Percentile, Render_Table}
# =============================================================================

import math
from collections import deque
from dataclasses import dataclass, field

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


@dataclass
class LatencyWindow:
    """Rolling window of latency samples (default: last 1 000 observations).

    Uses a ``collections.deque`` with ``maxlen`` so oldest samples are
    automatically evicted once the window is full — O(1) appends.
    """

    name: str
    max_samples: int = 1000
    _samples: deque = field(default_factory=lambda: deque(maxlen=1000))

    def record(self, latency_ms: float) -> None:
        """Append a new latency sample (milliseconds)."""
        self._samples.append(latency_ms)

    def percentile(self, p: float) -> float:
        """Return the *p*-th percentile of recorded samples.

        Args:
            p: Percentile in ``[0, 100]``.

        Returns:
            Percentile value in milliseconds, or ``0.0`` if no samples exist.
        """
        if not self._samples:
            return 0.0
        sorted_s = sorted(self._samples)
        # Ceiling index so percentile(100) always returns the max element.
        idx = int(math.ceil(p / 100.0 * len(sorted_s))) - 1
        return sorted_s[max(0, idx)]

    # ------------------------------------------------------------------
    # Named percentile properties
    # ------------------------------------------------------------------

    @property
    def p50(self) -> float:
        """50th percentile (median)."""
        return self.percentile(50)

    @property
    def p95(self) -> float:
        """95th percentile."""
        return self.percentile(95)

    @property
    def p99(self) -> float:
        """99th percentile."""
        return self.percentile(99)

    @property
    def count(self) -> int:
        """Number of samples currently in the window."""
        return len(self._samples)


class SLODashboard(BaseMembrane):
    """Tracks SLO metrics (latency percentiles) for multiple operations.

    Each unique operation name gets its own :class:`LatencyWindow`.
    Thread-safety is *not* guaranteed; wrap with a lock if multiple threads
    record concurrently to the same instance.
    """

    def __init__(self) -> None:
        super().__init__()
        self._windows: dict[str, LatencyWindow] = {}

    # ------------------------------------------------------------------
    # Recording
    # ------------------------------------------------------------------

    def record(self, operation: str, latency_ms: float) -> None:
        """Record a latency observation for *operation*.

        Creates the window on first use.
        """
        if operation not in self._windows:
            self._windows[operation] = LatencyWindow(name=operation)
        self._windows[operation].record(latency_ms)

    # ------------------------------------------------------------------
    # Querying
    # ------------------------------------------------------------------

    def get_window(self, operation: str) -> LatencyWindow | None:
        """Return the :class:`LatencyWindow` for *operation*, or ``None``."""
        return self._windows.get(operation)

    def summary(self) -> dict[str, dict]:
        """Return a summary dict for all tracked operations.

        Returns:
            ``{operation: {"p50": float, "p95": float, "p99": float, "count": int}}``
        """
        return {
            name: {
                "p50": w.p50,
                "p95": w.p95,
                "p99": w.p99,
                "count": w.count,
            }
            for name, w in self._windows.items()
        }

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def render_panel(self) -> str:
        """Render the SLO table as a plain ASCII string.

        Returns:
            Multi-line string with header, separator, and one row per operation.
        """
        lines = [
            "SLO DASHBOARD",
            f"{'Operation':<20} {'P50':>8} {'P95':>8} {'P99':>8} {'N':>6}",
            "-" * 52,
        ]
        for name, w in sorted(self._windows.items()):
            lines.append(f"{name:<20} {w.p50:>7.1f}ms {w.p95:>7.1f}ms {w.p99:>7.1f}ms {w.count:>6}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Global singleton
# ---------------------------------------------------------------------------

_dashboard: SLODashboard | None = None


def get_slo_dashboard() -> SLODashboard:
    """Return the process-global :class:`SLODashboard` singleton."""
    global _dashboard
    if _dashboard is None:
        _dashboard = SLODashboard()
    return _dashboard
