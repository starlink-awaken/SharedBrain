"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/interfaces/swarm.py
Layer: L2
Constraint: "[!!] RUNS AS BACKGROUND THREAD. MUST NOT BLOCK EVENT LOOP.
  EU_STARVATION_THRESHOLD=0.10. HEARTBEAT_TIMEOUT_S=30. SIGTERM_GRACE_S=5."
Summary: 'MetabolicWatchdog — Async EU consumption monitor and dead-worker reaper
  for Holo-Swarm Workers. Runs as a background daemon thread.'
Tags:
- watchdog
- metabolic
- swarm
- monitor
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ Metabolic_Watchdog
# 内涵 ≝ {Monitor, Threshold, Enforce, Terminate}
# 外延 ≝ {w | w ∈ Z-Microkernel ∧ monitors(w, WorkerEU)}
# 功能 ⊢ {PollEU, EnforceThresholds, SIGTERMSequence, PostMortem}
# =============================================================================
import logging
import os
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from typing import Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

_log = logging.getLogger(__name__)

# ─── sys.path injection (mirrors base_membrane.py pattern) ───────────────────
if "BOS_ROOT" in os.environ:
    _bos_root = os.environ.get("BOS_ROOT", "")
    if _bos_root:
        sys.path.insert(0, _bos_root)
else:
    sys.path.insert(
        0,
        os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")),
    )

from nucleus.interfaces.swarm import (
    IMetabolicMonitor,
    MetabolicReport,
    WorkerHandle,
    WorkerState,
)
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

logger = logging.getLogger(__name__)

# ─── Tunable constants (can be overridden by subclass or test) ────────────────
EU_STARVATION_THRESHOLD: float = 0.10  # < 10% EU remaining → STARVING
HEARTBEAT_TIMEOUT_S: float = 30.0  # seconds without heartbeat → kill
POLL_INTERVAL_S: float = 5.0  # background thread poll cadence
SIGTERM_GRACE_S: float = 5.0  # wait after SIGTERM before SIGKILL


class _WorkerTrack:
    """Internal tracking record for a single monitored worker."""

    __slots__ = (
        "handle",
        "synapse_id",
        "watch_started_at",
        "eu_consumed_at_start",
        "last_sample_time",
        "last_eu_consumed",
    )

    def __init__(self, handle: WorkerHandle, synapse_id: str | None = None) -> None:
        now = time.time()
        self.handle = handle
        self.synapse_id = synapse_id
        self.watch_started_at = now
        self.eu_consumed_at_start = handle.eu_consumed
        self.last_sample_time = now
        self.last_eu_consumed = handle.eu_consumed

    def eu_rate_per_s(self) -> float:
        """Approximate EU consumption rate (EU/second) since last sample."""
        dt = time.time() - self.last_sample_time
        if dt <= 0:
            return 0.0
        delta_eu = self.handle.eu_consumed - self.last_eu_consumed
        return max(0.0, delta_eu / dt)

    def estimated_ttl_s(self) -> float:
        """Seconds of EU budget remaining at current burn rate. -1 = unknown."""
        rate = self.eu_rate_per_s()
        if rate <= 0:
            return -1.0
        remaining = self.handle.eu_remaining
        return remaining / rate


class MetabolicWatchdog(BaseMembrane, IMetabolicMonitor):
    """
    Background-thread EU monitor and dead-worker reaper for Holo-Swarm.

    Lifecycle:
    1. Call :meth:`start` to launch the daemon thread.
    2. Call :meth:`watch` to add a WorkerHandle to the monitoring set.
    3. The daemon polls every ``POLL_INTERVAL_S`` seconds:
       - EU < 10%  → transitions worker to STARVING, notifies LifecycleManager.
       - EU == 0 OR heartbeat stale > 30s → SIGTERM → 5s grace → SIGKILL.
       - On death: SynapseRegistry.unregister(), PostMortem bus notification.
    4. Call :meth:`unwatch` to remove a worker from monitoring.
    5. Call :meth:`stop` to shut down the daemon thread gracefully.

    Inject a LifecycleManager callback via :meth:`set_state_callback` so the
    watchdog can call ``update_state(worker_id, WorkerState.STARVING)`` etc.
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="Z-Microkernel/organs/metabolic_watchdog.py")

        self._lock = RLock()
        self._tracked: dict[str, _WorkerTrack] = {}

        self._running = False
        self._thread: threading.Thread | None = None

        # Optional callbacks injected at runtime
        self._state_callback: Callable[[str, WorkerState], None] | None = None

        # Optional SynapseRegistry (injected or auto-loaded)
        self._synapse_registry = None
        self._try_load_synapse_registry()

        # SQLite postmortem log
        self._postmortem_db: str | None = None
        self._init_postmortem_db()

        self.initialize()

    # ─── IOrgan ───────────────────────────────────────────────────────────────

    def initialize(self) -> None:
        super().initialize()
        logger.info("[MetabolicWatchdog] Initialized.")

    def shutdown(self) -> None:
        self.stop()
        super().shutdown()

    # ─── Dependency injection ─────────────────────────────────────────────────

    def set_state_callback(self, callback: Callable[[str, WorkerState], None]) -> None:
        """Register a callable invoked when the watchdog wants to change a worker's state.

        Signature: ``callback(worker_id: str, new_state: WorkerState)``

        The LifecycleManager should pass ``SwarmLifecycleManager.update_state`` here.
        """
        with self._lock:
            self._state_callback = callback

    def set_synapse_registry(self, registry: Any) -> None:
        """Inject a SynapseRegistry instance (overrides auto-loaded one)."""
        with self._lock:
            self._synapse_registry = registry

    # ─── IMetabolicMonitor implementation ────────────────────────────────────

    def watch(self, handle: WorkerHandle) -> None:
        """Begin monitoring a WorkerHandle.

        Idempotent — calling with an already-watched worker_id refreshes the track record.

        Args:
            handle: Live WorkerHandle (should be in ACTIVE state).

        Raises:
            ValueError: If handle.eu_budget == 0 (cannot monitor zero-budget worker).
        """
        if handle.eu_budget <= 0:
            raise ValueError(
                f"[MetabolicWatchdog] Cannot watch worker='{handle.worker_id}' "
                f"with eu_budget={handle.eu_budget} (must be > 0)."
            )
        with self._lock:
            self._tracked[handle.worker_id] = _WorkerTrack(handle)
        logger.info(
            f"[MetabolicWatchdog] Now watching worker='{handle.worker_id}' "
            f"eu_budget={handle.eu_budget}"
        )

    def unwatch(self, worker_id: str) -> None:
        """Stop monitoring a worker and discard its tracking state.

        Args:
            worker_id: ID of the worker to stop watching.  No-op if unknown.
        """
        with self._lock:
            removed = self._tracked.pop(worker_id, None)
        if removed:
            logger.info(f"[MetabolicWatchdog] Stopped watching worker='{worker_id}'")

    def report(self, worker_id: str) -> MetabolicReport:
        """Return the latest metabolic snapshot for a worker.

        Args:
            worker_id: ID of the worker to report on.

        Returns:
            :class:`MetabolicReport` with current EU state and TTL estimate.

        Raises:
            KeyError: If worker_id is not being watched.
        """
        with self._lock:
            track = self._tracked.get(worker_id)
        if track is None:
            raise KeyError(f"[MetabolicWatchdog] Worker '{worker_id}' is not being watched.")
        handle = track.handle
        return MetabolicReport(
            worker_id=worker_id,
            eu_budget=handle.eu_budget,
            eu_consumed=handle.eu_consumed,
            eu_remaining=handle.eu_remaining,
            eu_rate_per_s=track.eu_rate_per_s(),
            state=handle.state,
            estimated_ttl_s=track.estimated_ttl_s(),
        )

    # ─── Thread control ───────────────────────────────────────────────────────

    def start(self) -> None:
        """Launch the background monitoring daemon thread."""
        if self._running:
            logger.debug("[MetabolicWatchdog] Already running — start() is a no-op.")
            return
        self._running = True
        self._thread = threading.Thread(
            target=self._poll_loop,
            name="MetabolicWatchdog",
            daemon=True,
        )
        self._thread.start()
        logger.info(f"[MetabolicWatchdog] Daemon thread started (poll={POLL_INTERVAL_S}s).")

    def stop(self) -> None:
        """Signal the daemon thread to stop and join it."""
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=POLL_INTERVAL_S + 2.0)
            logger.info("[MetabolicWatchdog] Daemon thread stopped.")

    def is_running(self) -> bool:
        return self._running and (self._thread is not None) and self._thread.is_alive()

    # ─── Main polling loop ────────────────────────────────────────────────────

    def _poll_loop(self) -> None:
        logger.info("[MetabolicWatchdog] Poll loop started.")
        while self._running:
            try:
                self._tick()
            except Exception as exc:
                logger.error(
                    f"[MetabolicWatchdog] Unexpected error in poll loop: {exc}", exc_info=True
                )
            time.sleep(POLL_INTERVAL_S)
        logger.info("[MetabolicWatchdog] Poll loop exited.")

    def _tick(self) -> None:
        """Single monitoring tick — evaluate every tracked worker."""
        with self._lock:
            snapshot = dict(self._tracked)

        for worker_id, track in snapshot.items():
            try:
                self._evaluate(track)
            except Exception as exc:  # noqa: BLE001
                logger.warning(f"[MetabolicWatchdog] Error evaluating worker='{worker_id}': {exc}")

    def _evaluate(self, track: _WorkerTrack) -> None:
        """Evaluate a single worker's EU and heartbeat state."""
        handle = track.handle
        worker_id = handle.worker_id
        now = time.time()

        # Skip already-reaped workers (cleanup race guard)
        if handle.state == WorkerState.REAPED:
            self.unwatch(worker_id)
            return

        # ── Heartbeat staleness check ─────────────────────────────────────────
        heartbeat_age = now - handle.last_heartbeat
        if heartbeat_age > HEARTBEAT_TIMEOUT_S:
            logger.warning(
                f"[MetabolicWatchdog] Worker='{worker_id}' heartbeat stale "
                f"({heartbeat_age:.0f}s > {HEARTBEAT_TIMEOUT_S}s) — killing."
            )
            self._kill_worker(track, reason="HEARTBEAT_TIMEOUT")
            return

        # ── EU exhaustion check ───────────────────────────────────────────────
        if handle.eu_remaining <= 0 and handle.eu_budget > 0:
            logger.warning(f"[MetabolicWatchdog] Worker='{worker_id}' EU exhausted — killing.")
            self._kill_worker(track, reason="EU_EXHAUSTED")
            return

        # ── Starvation threshold check ────────────────────────────────────────
        if handle.eu_pct_remaining < EU_STARVATION_THRESHOLD and handle.state == WorkerState.ACTIVE:
            logger.warning(
                f"[MetabolicWatchdog] Worker='{worker_id}' EU at "
                f"{handle.eu_pct_remaining*100:.1f}% — transitioning to STARVING."
            )
            self._transition(worker_id, WorkerState.STARVING)

        # Update rate sample
        with self._lock:
            if worker_id in self._tracked:
                self._tracked[worker_id].last_sample_time = now
                self._tracked[worker_id].last_eu_consumed = handle.eu_consumed

    def _transition(self, worker_id: str, new_state: WorkerState) -> None:
        """Invoke the injected state callback if available."""
        cb = self._state_callback
        if cb is not None:
            try:
                cb(worker_id, new_state)
            except Exception as exc:  # noqa: BLE001
                logger.warning(f"[MetabolicWatchdog] State callback error for '{worker_id}': {exc}")
        else:
            logger.debug(
                f"[MetabolicWatchdog] No state callback — logging transition only: "
                f"'{worker_id}' → {new_state.value}"
            )

    def _kill_worker(self, track: _WorkerTrack, reason: str) -> None:
        """SIGTERM → 5s grace → SIGKILL, then cleanup."""
        handle = track.handle
        worker_id = handle.worker_id
        process: subprocess.Popen | None = handle.process

        # Mark as REAPED before killing (prevent re-entry)
        self._transition(worker_id, WorkerState.REAPED)
        self.unwatch(worker_id)

        if process is not None and process.poll() is None:
            logger.info(
                f"[MetabolicWatchdog] SIGTERM → worker='{worker_id}' pid={handle.pid} "
                f"reason='{reason}'"
            )
            try:
                process.send_signal(signal.SIGTERM)
            except ProcessLookupError:
                logger.debug(f"[MetabolicWatchdog] Process '{handle.pid}' already gone.")
            else:
                # Grace period
                try:
                    process.wait(timeout=SIGTERM_GRACE_S)
                    logger.info(f"[MetabolicWatchdog] Worker='{worker_id}' exited after SIGTERM.")
                except subprocess.TimeoutExpired:
                    logger.warning(
                        f"[MetabolicWatchdog] Worker='{worker_id}' survived SIGTERM — "
                        f"sending SIGKILL."
                    )
                    try:
                        process.send_signal(signal.SIGKILL)
                        process.wait(timeout=3.0)
                    except (ProcessLookupError, subprocess.TimeoutExpired):
                        pass

        # Unregister from SynapseRegistry
        self._synapse_unregister(track)

        # Emit PostMortem event to message bus
        self._emit_post_mortem(handle, reason=reason)

    def _synapse_unregister(self, track: _WorkerTrack) -> None:
        """Remove dead worker from SynapseRegistry."""
        if self._synapse_registry is None:
            return
        synapse_id = track.synapse_id or track.handle.worker_id
        try:
            self._synapse_registry.unregister(synapse_id)
            logger.info(f"[MetabolicWatchdog] Unregistered '{synapse_id}' from SynapseRegistry.")
        except Exception as exc:  # noqa: BLE001
            logger.debug(
                f"[MetabolicWatchdog] SynapseRegistry unregister skipped for "
                f"'{synapse_id}': {exc}"
            )

    def _emit_post_mortem(self, handle: WorkerHandle, reason: str) -> None:
        """Send PostMortem dict to the message bus (best-effort)."""
        post_mortem: dict[str, Any] = {
            "event": "WORKER_POST_MORTEM",
            "worker_id": handle.worker_id,
            "spore_id": handle.spore_id,
            "pid": handle.pid,
            "state_at_death": handle.state.value,
            "eu_budget": handle.eu_budget,
            "eu_consumed": handle.eu_consumed,
            "eu_remaining": handle.eu_remaining,
            "started_at": handle.started_at,
            "died_at": time.time(),
            "uptime_s": time.time() - handle.started_at,
            "reason": reason,
        }

        logger.info(f"[MetabolicWatchdog] 📋 PostMortem: {post_mortem}")

        # Persist to SQLite postmortem_log (M2-T5)
        self._write_postmortem(handle.worker_id, reason, post_mortem)

        # Quarantine in SynapseRegistry (self-healing)
        self._freeze_agent(handle.worker_id)

        # Try to publish via bos_agent_router_bridge
        try:
            from nucleus.Z_Microkernel.organs.bos_agent_router_bridge import agent_send

            agent_send(
                source="MetabolicWatchdog",
                target="@lifecycle_manager",
                phase=0,
                summary=f"WORKER_POST_MORTEM:{handle.worker_id}:{reason}",
                content=str(post_mortem),
            )
        except Exception as exc:  # noqa: BLE001
            logger.debug(f"[MetabolicWatchdog] Message bus publish failed (non-fatal): {exc}")

    # ─── Helpers ─────────────────────────────────────────────────────────────

    def _try_load_synapse_registry(self) -> None:
        """Best-effort SynapseRegistry auto-load."""
        try:
            from nucleus.Z_Microkernel.organs.synapse_registry import get_synapse_registry

            self._synapse_registry = get_synapse_registry()
        except Exception:  # noqa: BLE001
            self._synapse_registry = None

    def _init_postmortem_db(self) -> None:
        """Initialize SQLite postmortem_log table (best-effort)."""
        import sqlite3

        try:
            root = os.environ.get("BOS_ROOT", ".")
            db_path = os.path.join(root, str(ProjectPaths.get_core_db_path("postmortem.db")))
            os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
            with sqlite3.connect(db_path) as conn:
                conn.execute(
                    """CREATE TABLE IF NOT EXISTS postmortem_log (
                        id TEXT PRIMARY KEY,
                        agent_id TEXT NOT NULL,
                        reason TEXT NOT NULL,
                        details TEXT,
                        timestamp REAL NOT NULL
                    )"""
                )
            self._postmortem_db = db_path
        except Exception as exc:  # noqa: BLE001
            logger.debug("[MetabolicWatchdog] postmortem_db init skipped: %s", exc)
            self._postmortem_db = None

    def _write_postmortem(self, agent_id: str, reason: str, details: dict | None = None) -> None:
        """Persist postmortem to SQLite postmortem_log."""
        import json
        import sqlite3
        import uuid

        if self._postmortem_db is None:
            return
        try:
            row_id = str(uuid.uuid4())
            with sqlite3.connect(self._postmortem_db) as conn:
                conn.execute(
                    "INSERT INTO postmortem_log(id, agent_id, reason, details, timestamp) VALUES(?,?,?,?,?)",
                    (row_id, agent_id, reason, json.dumps(details or {}, default=str), time.time()),
                )
            logger.info("[MetabolicWatchdog] Postmortem written for %s: %s", agent_id, reason)
        except Exception as exc:  # noqa: BLE001
            logger.warning("[MetabolicWatchdog] Failed to write postmortem: %s", exc)

    def _freeze_agent(self, agent_id: str) -> None:
        """Quarantine agent in SynapseRegistry (self-healing circuit breaker)."""
        if self._synapse_registry is not None:
            try:
                self._synapse_registry.quarantine(agent_id)
                logger.info("[MetabolicWatchdog] Agent %s quarantined via SynapseRegistry", agent_id)
            except Exception as exc:  # noqa: BLE001
                logger.warning("[MetabolicWatchdog] quarantine(%s) failed: %s", agent_id, exc)
        else:
            logger.warning("[MetabolicWatchdog] No SynapseRegistry — cannot quarantine %s", agent_id)

    # ─── BaseMembrane.call dispatch ───────────────────────────────────────────

    def _handle_watch(self, params: dict[str, Any]) -> dict[str, Any]:
        # Reconstruct a minimal handle from params dict (for bus-driven invocation)
        worker_id = params.get("worker_id", "")
        if not worker_id:
            return {"status": "error", "message": "worker_id required"}
        with self._lock:
            if worker_id not in self._tracked:
                return {"status": "error", "message": f"Worker '{worker_id}' not tracked yet."}
        return {"status": "ok", "worker_id": worker_id}

    def _handle_unwatch(self, params: dict[str, Any]) -> dict[str, Any]:
        worker_id = params.get("worker_id", "")
        self.unwatch(worker_id)
        return {"status": "ok", "worker_id": worker_id}

    def _handle_report(self, params: dict[str, Any]) -> dict[str, Any]:
        worker_id = params.get("worker_id", "")
        try:
            r = self.report(worker_id)
            return {
                "status": "ok",
                "worker_id": r.worker_id,
                "eu_budget": r.eu_budget,
                "eu_consumed": r.eu_consumed,
                "eu_remaining": r.eu_remaining,
                "eu_rate_per_s": r.eu_rate_per_s,
                "state": r.state.value,
                "estimated_ttl_s": r.estimated_ttl_s,
            }
        except KeyError as exc:
            return {"status": "error", "message": str(exc)}

    def _handle_status(self, params: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            tracked_ids = list(self._tracked.keys())
        return {
            "status": "ok",
            "running": self.is_running(),
            "tracked_count": len(tracked_ids),
            "tracked_workers": tracked_ids,
        }


# ─── Module-level RLock alias for clarity in type checkers ───────────────────
from threading import RLock  # noqa: E402 (re-import at module scope for clarity)
