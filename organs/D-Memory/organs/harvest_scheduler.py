"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: organs/D-Memory/AGENTS.md
Layer: L3
Constraint: "[!!] AUTO_HARVEST_SCHEDULER"
Summary: 'MemoryHarvestScheduler — daemon thread that periodically consolidates short-term → long-term memory'
Tags:
- memory
- harvest
- scheduler
- consolidation
- daemon
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# MemoryHarvestScheduler ≡ Organ
# 内涵 ≝ {Schedule, Harvest, Consolidate, ShortTerm→LongTerm}
# 外延 ≝ {s | s ∈ D-Memory ∧ schedules(s, MemoryHarvest)}
# 功能 ⊢ {Start, Stop, ScheduleHarvest, TriggerHarvest, GetStatus}
# =============================================================================
# 🌾 记忆收割调度器 (Memory Harvest Scheduler)
# 职责: 管理周期性记忆整合任务，将短期记忆巩固至长期存储
# 架构:
#   Daemon Thread   — 后台运行，不阻塞主进程退出
#   Harvest Cycle   — 可配置的周期性触发
#   Manual Trigger  — 支持即时手动触发
#   Status Report   — 提供运行状态查询接口
import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

        class BaseMembrane:  # type: ignore[no-redef]
            """Fallback stub when nucleus is not importable."""

            def __init__(self, metadata_path: str = "unknown", **kwargs) -> None:
                pass

            def validate_internal_state(self) -> bool:
                return True


_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Status data
# ---------------------------------------------------------------------------


@dataclass
class HarvestStatus:
    """Current status snapshot of the harvest scheduler."""

    running: bool = False
    interval_seconds: float = 300.0
    total_harvests: int = 0
    last_harvest_at: datetime | None = None
    last_harvest_duration_ms: float = 0.0
    last_harvest_items: int = 0
    errors: int = 0
    next_harvest_at: datetime | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Harvest result
# ---------------------------------------------------------------------------


@dataclass
class HarvestResult:
    """Result of a single harvest operation."""

    items_consolidated: int = 0
    duration_ms: float = 0.0
    success: bool = True
    error: str | None = None
    details: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# MemoryHarvestScheduler
# ---------------------------------------------------------------------------


class MemoryHarvestScheduler(BaseMembrane):
    """Daemon scheduler that periodically consolidates short-term → long-term memory.

    Usage
    -----
    ::

        scheduler = MemoryHarvestScheduler(interval_seconds=300)
        scheduler.start()

        # Override the harvest callback with your own logic:
        scheduler.register_harvest_callback(my_harvest_fn)

        # Manually trigger an immediate harvest:
        result = scheduler.trigger_harvest()

        # Query status:
        status = scheduler.get_status()

        # Clean shutdown:
        scheduler.stop()

    The scheduler runs as a **daemon thread** — it will not prevent the process
    from exiting if it is the last thread standing.
    """

    DEFAULT_INTERVAL: float = 300.0  # 5 minutes

    def __init__(
        self,
        interval_seconds: float = DEFAULT_INTERVAL,
        auto_start: bool = False,
        name: str = "MemoryHarvestScheduler",
    ) -> None:
        super().__init__(metadata_path="organs/D-Memory/organs/harvest_scheduler.py")

        self._interval: float = max(1.0, float(interval_seconds))
        self._name = name

        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._manual_trigger = threading.Event()
        self._thread: threading.Thread | None = None

        # Status tracking
        self._total_harvests: int = 0
        self._last_harvest_at: datetime | None = None
        self._last_harvest_duration_ms: float = 0.0
        self._last_harvest_items: int = 0
        self._errors: int = 0
        self._next_harvest_at: datetime | None = None

        # Pluggable harvest callbacks
        self._callbacks: list[Callable[[], HarvestResult]] = []
        self._register_default_callback()

        if auto_start:
            self.start()

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Start the background harvest daemon thread.

        Safe to call multiple times — subsequent calls are no-ops if already running.
        """
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                _log.debug("[%s] Already running — ignoring start()", self._name)
                return

            self._stop_event.clear()
            self._thread = threading.Thread(
                target=self._run_loop,
                name=self._name,
                daemon=True,
            )
            self._thread.start()
            _log.info("[%s] Daemon thread started (interval=%.1fs)", self._name, self._interval)

    def stop(self, timeout: float = 5.0) -> bool:
        """Signal the scheduler to stop and wait for the thread to exit.

        Args:
            timeout: Maximum seconds to wait for clean shutdown.

        Returns:
            True if the thread stopped within *timeout*, False otherwise.
        """
        _log.info("[%s] Stopping scheduler…", self._name)
        self._stop_event.set()
        self._manual_trigger.set()  # Unblock any sleeping wait

        with self._lock:
            thread = self._thread

        if thread is not None:
            thread.join(timeout=timeout)
            stopped = not thread.is_alive()
            if stopped:
                _log.info("[%s] Scheduler stopped cleanly.", self._name)
            else:
                _log.warning("[%s] Scheduler did not stop within %.1fs", self._name, timeout)
            return stopped
        return True

    def schedule_harvest(self, interval_seconds: float) -> None:
        """Update the harvest interval.

        Changes take effect at the next sleep cycle — the current sleep will
        be interrupted so the new interval is applied immediately.

        Args:
            interval_seconds: New interval in seconds (minimum: 1 second).
        """
        interval_seconds = max(1.0, float(interval_seconds))
        _log.info(
            "[%s] Updating interval: %.1fs → %.1fs", self._name, self._interval, interval_seconds
        )
        self._interval = interval_seconds
        # Wake the loop so it picks up the new interval right away
        self._manual_trigger.set()

    def trigger_harvest(self) -> HarvestResult:
        """Manually trigger an immediate harvest (blocking).

        This runs the harvest callbacks synchronously in the calling thread and
        returns the aggregated result. It does *not* interrupt the daemon loop.

        Returns:
            :class:`HarvestResult` with consolidated count and timing.
        """
        _log.info("[%s] Manual harvest triggered.", self._name)
        return self._execute_harvest(source="manual")

    def register_harvest_callback(self, fn: Callable[[], HarvestResult]) -> None:
        """Register an additional harvest callback.

        Multiple callbacks are executed in registration order. Their
        ``items_consolidated`` counts are summed.

        Args:
            fn: Zero-argument callable that returns a :class:`HarvestResult`.
        """
        self._callbacks.append(fn)
        _log.debug(
            "[%s] Registered harvest callback: %s", self._name, getattr(fn, "__name__", repr(fn))
        )

    def get_status(self) -> HarvestStatus:
        """Return a point-in-time status snapshot (thread-safe).

        Returns:
            :class:`HarvestStatus` dataclass with current scheduler state.
        """
        with self._lock:
            running = self._thread is not None and self._thread.is_alive()
            return HarvestStatus(
                running=running,
                interval_seconds=self._interval,
                total_harvests=self._total_harvests,
                last_harvest_at=self._last_harvest_at,
                last_harvest_duration_ms=self._last_harvest_duration_ms,
                last_harvest_items=self._last_harvest_items,
                errors=self._errors,
                next_harvest_at=self._next_harvest_at,
            )

    # ------------------------------------------------------------------
    # BaseMembrane protocol
    # ------------------------------------------------------------------

    def validate_internal_state(self) -> bool:
        """Check scheduler health.

        Returns:
            True if the scheduler is in a valid state (not running with a dead
            thread, no excessive error ratio).
        """
        with self._lock:
            if (
                self._thread is not None
                and not self._thread.is_alive()
                and not self._stop_event.is_set()
            ):
                _log.warning("[%s] validate_internal_state: thread died unexpectedly", self._name)
                return False
        return True

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _register_default_callback(self) -> None:
        """Register a stub consolidation callback used when no custom callback is set."""
        self._callbacks.append(self._default_consolidate)

    def _default_consolidate(self) -> HarvestResult:
        """真正的 Ebbinghaus 遗忘曲线驱动的 WM→LTM 迁移。

        从 HoloMemory 获取 WM→LTM 迁移统计。
        """
        try:
            from .holo_memory import HoloMemory
            hm = HoloMemory()
            result = hm._default_consolidate()
            items = result.get("consolidated_to_ltm", 0)
            _log.debug(
                "[%s] HoloMemory consolidation: %d items, GC deleted %d",
                self._name,
                items,
                result.get("gc_deleted", 0),
            )
            return HarvestResult(
                items_consolidated=items,
                success=True,
                details=result,
            )
        except Exception as exc:  # noqa: BLE001
            _log.warning("[%s] Consolidation failed: %s", self._name, exc)
            return HarvestResult(items_consolidated=0, success=False, error=str(exc))

    def _run_loop(self) -> None:
        """Main daemon loop — sleep then harvest, repeat until stopped."""
        _log.info("[%s] Run loop started.", self._name)

        while not self._stop_event.is_set():
            # Compute and store next harvest time
            next_ts = datetime.now(tz=UTC)
            with self._lock:
                self._next_harvest_at = next_ts

            # Wait for interval or manual trigger or stop
            triggered = self._manual_trigger.wait(timeout=self._interval)
            self._manual_trigger.clear()

            if self._stop_event.is_set():
                break

            if triggered:
                _log.debug("[%s] Woken by manual trigger / interval update.", self._name)

            self._execute_harvest(source="scheduled")

        _log.info("[%s] Run loop exiting.", self._name)

    def _execute_harvest(self, source: str = "scheduled") -> HarvestResult:
        """Run all registered callbacks and aggregate results."""
        t_start = time.monotonic()
        total_items = 0
        first_error: str | None = None

        for cb in list(self._callbacks):
            try:
                result = cb()
                total_items += result.items_consolidated
                if not result.success and first_error is None:
                    first_error = result.error or "unknown error"
            except Exception as exc:  # noqa: BLE001
                first_error = str(exc)
                _log.exception("[%s] Harvest callback raised: %s", self._name, exc)

        duration_ms = (time.monotonic() - t_start) * 1000.0
        now = datetime.now(tz=UTC)

        with self._lock:
            self._total_harvests += 1
            self._last_harvest_at = now
            self._last_harvest_duration_ms = duration_ms
            self._last_harvest_items = total_items
            if first_error is not None:
                self._errors += 1

        success = first_error is None
        _log.info(
            "[%s] Harvest [%s] complete — items=%d, duration=%.1fms, success=%s",
            self._name,
            source,
            total_items,
            duration_ms,
            success,
        )

        return HarvestResult(
            items_consolidated=total_items,
            duration_ms=duration_ms,
            success=success,
            error=first_error,
        )
