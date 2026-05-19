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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Runtime Call Tracker ≡ Tracker
# 内涵 ≝ {Runtime, Call, Tracker}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RuntimeCallTracker)}
# 功能 ⊢ {Runtime_Call, Call_Tracker, Tracker_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

# RuntimeCallTracker: per-agent sliding-window call frequency tracker.
# Provides the "Membrane Hook" layer of D-Immunity runtime defense.
import collections
import logging
import threading
import time
from dataclasses import dataclass, field

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# BaseMembrane import with fallback for direct execution / test environments
# ---------------------------------------------------------------------------
try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
    except ImportError:
        # Minimal stand-in so the module is importable in isolation
        class BaseMembrane:
            organ_name: str = "RuntimeCallTracker"

            def validate_internal_state(self) -> bool:
                return True


# ---------------------------------------------------------------------------
# CallRecord
# ---------------------------------------------------------------------------


@dataclass
class CallRecord:
    """Lightweight record of a single organ call."""

    organ_name: str
    agent_id: str
    operation: str
    timestamp: float = field(default_factory=time.monotonic)


# ---------------------------------------------------------------------------
# RuntimeCallTracker
# ---------------------------------------------------------------------------


class RuntimeCallTracker(BaseMembrane):
    """Per-agent sliding-window call frequency tracker.

    Thread-safe singleton that monitors call rates and triggers anomaly
    responses when thresholds are breached.
    """

    # ------------------------------------------------------------------ #
    # Class-level configuration
    # ------------------------------------------------------------------ #
    organ_name: str = "RuntimeCallTracker"

    WINDOW_SECONDS: float = 60.0  # sliding window duration
    CALL_RATE_WARN: float = 100.0  # calls/minute → WARN
    CALL_RATE_BLOCK: float = 500.0  # calls/minute → BLOCK (+ freeze)

    _DEQUE_MAXLEN: int = 1000

    # ------------------------------------------------------------------ #
    # Singleton machinery
    # ------------------------------------------------------------------ #
    _singleton_lock: threading.Lock = threading.Lock()

    @classmethod
    def get_instance(cls) -> RuntimeCallTracker:
        """Return the module-level singleton instance."""
        return get_tracker()

    # ------------------------------------------------------------------ #
    # Instance initialisation
    # ------------------------------------------------------------------ #
    def __init__(self) -> None:
        # Intentionally *not* calling super().__init__() because BaseMembrane
        # requires organ_name / organ_id constructor args that vary by subclass
        # and are not needed for the tracker's lightweight role.
        self._lock: threading.Lock = threading.Lock()
        # {agent_id: deque[CallRecord]}
        self._windows: dict[str, collections.deque[CallRecord]] = {}

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #

    def record(self, organ_name: str, agent_id: str, operation: str) -> None:
        """Record a call, then check for anomalies."""
        record = CallRecord(
            organ_name=organ_name,
            agent_id=agent_id,
            operation=operation,
        )
        with self._lock:
            if agent_id not in self._windows:
                self._windows[agent_id] = collections.deque(maxlen=self._DEQUE_MAXLEN)
            self._windows[agent_id].append(record)

        self.check_anomaly(agent_id)

    def get_call_rate(
        self,
        agent_id: str,
        window_seconds: float | None = None,
    ) -> float:
        """Return calls-per-minute for *agent_id* within the sliding window.

        Parameters
        ----------
        agent_id:
            The agent whose rate to compute.
        window_seconds:
            Override the default ``WINDOW_SECONDS``.  Pass ``None`` to use
            the class default.
        """
        if window_seconds is None:
            window_seconds = self.WINDOW_SECONDS

        now = time.monotonic()
        cutoff = now - window_seconds

        with self._lock:
            if agent_id not in self._windows:
                return 0.0
            # Count calls within the window
            count = sum(1 for r in self._windows[agent_id] if r.timestamp >= cutoff)

        if window_seconds <= 0:
            return 0.0

        # Normalise to calls-per-minute
        return count * (60.0 / window_seconds)

    def check_anomaly(self, agent_id: str) -> tuple[str, float]:
        """Return ``(level, rate)`` where *level* is ``'OK'``, ``'WARN'``, or ``'BLOCK'``.

        * ``'OK'``   – rate < CALL_RATE_WARN
        * ``'WARN'`` – CALL_RATE_WARN ≤ rate < CALL_RATE_BLOCK
        * ``'BLOCK'``– rate ≥ CALL_RATE_BLOCK  (also triggers freeze)
        """
        rate = self.get_call_rate(agent_id)
        level = self._classify_rate(rate)

        if level == "BLOCK":
            _log.warning(
                "[RuntimeCallTracker] BLOCK-level call rate for agent=%s rate=%.1f/min",
                agent_id,
                rate,
            )
            self._trigger_freeze(agent_id)
            return ("BLOCK", rate)

        if level == "WARN":
            _log.warning(
                "[RuntimeCallTracker] WARN-level call rate for agent=%s rate=%.1f/min",
                agent_id,
                rate,
            )
            return ("WARN", rate)

        return ("OK", rate)

    def _classify_rate(self, rate: float) -> str:
        if rate >= self.CALL_RATE_BLOCK:
            return "BLOCK"
        if rate >= self.CALL_RATE_WARN:
            return "WARN"
        return "OK"

    def _trigger_freeze(self, agent_id: str) -> None:
        """Attempt to freeze *agent_id* via ImmunityGuard.

        Silently degrades on ``ImportError`` so monitoring never crashes the
        membrane.
        """
        try:
            from organs.D_Immunity.organs.immunity_guard import ImmunityGuard

            guard = ImmunityGuard()
            guard._freeze_agent(
                agent_id,
                reason=f"RuntimeCallTracker: call rate ≥ {self.CALL_RATE_BLOCK}/min",
            )
        except ImportError:
            _log.debug(
                "[RuntimeCallTracker] ImmunityGuard unavailable; cannot freeze agent=%s",
                agent_id,
            )
        except (RuntimeError, OSError, ValueError, AttributeError) as exc:
            _log.debug(
                "[RuntimeCallTracker] _trigger_freeze failed for agent=%s: %s",
                agent_id,
                exc,
            )

    def get_stats(self) -> dict[str, dict[str, float | int | str]]:
        """Return per-agent stats: ``{agent_id: {rate, call_count, anomaly_level}}``."""
        with self._lock:
            agent_ids = list(self._windows.keys())

        stats: dict[str, dict[str, float | int | str]] = {}
        now = time.monotonic()
        cutoff = now - self.WINDOW_SECONDS

        for agent_id in agent_ids:
            rate = self.get_call_rate(agent_id)
            level = self._classify_rate(rate)

            with self._lock:
                if agent_id in self._windows:
                    call_count = sum(1 for r in self._windows[agent_id] if r.timestamp >= cutoff)
                else:
                    call_count = 0

            stats[agent_id] = {
                "rate": rate,
                "call_count": call_count,
                "anomaly_level": level,
            }

        return stats

    def reset_agent(self, agent_id: str) -> None:
        """Clear call history for *agent_id* (e.g. after a freeze is lifted)."""
        with self._lock:
            if agent_id in self._windows:
                self._windows[agent_id].clear()

    def validate_internal_state(self) -> bool:  # noqa: D102
        return True


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------

_INSTANCE: RuntimeCallTracker | None = None
_INSTANCE_LOCK: threading.Lock = threading.Lock()


def get_tracker() -> RuntimeCallTracker:
    """Return the process-level singleton ``RuntimeCallTracker``."""
    global _INSTANCE  # noqa: PLW0603
    if _INSTANCE is None:
        with _INSTANCE_LOCK:
            if _INSTANCE is None:
                _INSTANCE = RuntimeCallTracker()
    return _INSTANCE


def membrane_hook(organ_name: str, agent_id: str, operation: str) -> None:
    """Lightweight callback registered in BaseMembrane.

    Guaranteed to never raise — monitoring must never break the membrane.
    """
    try:
        get_tracker().record(organ_name, agent_id, operation)
    except Exception:  # noqa: BLE001
        pass
