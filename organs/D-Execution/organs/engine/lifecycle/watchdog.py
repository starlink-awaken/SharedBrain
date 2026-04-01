"""
---
Type: Engine Submodule
Status: ACTIVE
Layer: L3
Summary: SwarmWatchdog — MetabolicWatchdog + NectarEngine + CrystallizationGate lifecycle.
  Extracted from SwarmLifecycleManager._ensure_watchdog(), _ensure_reward_engines(),
  _watchdog, _nectar_engine, _crystal_gate, watchdog.start()/shutdown().
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md

Responsibility: Single — manage the lifecycle (lazy init, start, shutdown) of
the MetabolicWatchdog daemon and reward engines. Does NOT perform monitoring
logic; that lives in MetabolicWatchdog itself.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from nucleus.Z_Spore.interfaces.swarm import WorkerBundle, WorkerHandle, WorkerState


_log = logging.getLogger(__name__)


class SwarmWatchdog:
    """
    Lifecycle manager for MetabolicWatchdog and reward engines.

    Responsibility: Single — lazily create, start, and shut down the
    MetabolicWatchdog daemon thread and the optional NectarEngine +
    CrystallizationGate reward components.

    The actual monitoring logic lives in MetabolicWatchdog (from D-Economy).
    This class only manages their instantiation and lifecycle boundaries.
    """

    def __init__(
        self,
        state_callback: Any | None = None,
    ) -> None:
        self._watchdog: Any | None = None
        self._state_callback = state_callback
        self._nectar_engine: Any | None = None
        self._crystal_gate: Any | None = None
        self._started = False

    # ─── Public API ───────────────────────────────────────────────────────────

    def start(self) -> None:
        """Lazily start MetabolicWatchdog if not already running."""
        if self._watchdog is not None or not self._has_watchdog:
            return
        try:
            from nucleus.Z_Microkernel.organs.metabolic_watchdog import (
                MetabolicWatchdog,
            )

            self._watchdog = MetabolicWatchdog()
            if self._state_callback is not None:
                self._watchdog.set_state_callback(self._state_callback)
            self._watchdog.start()
            _log.info("[SwarmWatchdog] MetabolicWatchdog started.")
            self._started = True
        except (TypeError, ValueError, AttributeError, ImportError) as exc:
            _log.warning("[SwarmWatchdog] MetabolicWatchdog unavailable: %s", exc)
            self._watchdog = None

    def shutdown(self) -> None:
        """Stop the MetabolicWatchdog daemon thread."""
        if self._watchdog is None:
            return
        try:
            self._watchdog.shutdown()
        except (TypeError, ValueError, AttributeError) as exc:
            _log.debug("[SwarmWatchdog] Watchdog shutdown error: %s", exc)
        finally:
            self._watchdog = None

    @property
    def is_running(self) -> bool:
        """Return True if the watchdog daemon is active."""
        return self._watchdog is not None

    # ─── Reward engines ───────────────────────────────────────────────────────

    def ensure_reward_engines(self) -> None:
        """Lazily resolve NectarEngine and CrystallizationGate."""
        if (
            self._nectar_engine is not None and self._crystal_gate is not None
        ) or not self._has_reward_engines:
            return
        try:
            NectarEngine = self._load_nectar_engine()
            CrystallizationGate = self._load_crystal_gate()
            if NectarEngine is not None:
                self._nectar_engine = NectarEngine()
            if CrystallizationGate is not None:
                self._crystal_gate = CrystallizationGate()
            _log.info(
                "[SwarmWatchdog] NectarEngine + CrystallizationGate ready."
            )
        except (TypeError, ValueError, AttributeError) as exc:
            _log.warning("[SwarmWatchdog] Reward engines unavailable: %s", exc)
            self._nectar_engine = None
            self._crystal_gate = None

    @property
    def nectar_engine(self) -> Any | None:
        """Return the NectarEngine instance (may be None)."""
        return self._nectar_engine

    @property
    def crystal_gate(self) -> Any | None:
        """Return the CrystallizationGate instance (may be None)."""
        return self._crystal_gate

    # ─── Watchdog delegation ──────────────────────────────────────────────────

    def watch(self, handle: WorkerHandle) -> None:
        """Delegate to MetabolicWatchdog.watch if available."""
        if self._watchdog is not None:
            try:
                self._watchdog.watch(handle)
            except (TypeError, ValueError, AttributeError) as exc:
                _log.warning(
                    "[SwarmWatchdog] watch failed for '%s': %s",
                    handle.worker_id,
                    exc,
                )

    def unwatch(self, worker_id: str) -> None:
        """Delegate to MetabolicWatchdog.unwatch if available."""
        if self._watchdog is not None:
            try:
                self._watchdog.unwatch(worker_id)
            except (TypeError, ValueError, AttributeError) as exc:
                _log.debug(
                    "[SwarmWatchdog] unwatch skipped for '%s': %s",
                    worker_id,
                    exc,
                )

    # ─── Private helpers ──────────────────────────────────────────────────────

    @property
    def _has_watchdog(self) -> bool:
        try:
            from nucleus.Z_Microkernel.organs.metabolic_watchdog import (  # noqa: F401
                MetabolicWatchdog,
            )
            return True
        except ImportError:
            return False

    @property
    def _has_reward_engines(self) -> bool:
        return (
            self._load_nectar_engine() is not None
            or self._load_crystal_gate() is not None
        )

    @staticmethod
    def _load_nectar_engine() -> Any | None:
        try:
            return __import__(
                "organs.D_Economy.organs.nectar_engine",
                fromlist=["NectarEngine"],
            ).NectarEngine
        except (ImportError, AttributeError, TypeError, ValueError):
            return None

    @staticmethod
    def _load_crystal_gate() -> Any | None:
        try:
            return __import__(
                "organs.D_Genesis.organs.crystallization_gate",
                fromlist=["CrystallizationGate"],
            ).CrystallizationGate
        except (ImportError, AttributeError, TypeError, ValueError):
            return None
