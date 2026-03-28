"""
---
Type: Organ
Status: Active
Layer: L3
Summary: Swarm lifecycle manager for agent worker spawn, monitor, and teardown
Owner: bos-core
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Swarm Lifecycle Manager ≡ Manager
# 内涵 ≝ {Swarm, Lifecycle, Manager}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, SwarmLifecycleManager)}
# 功能 ⊢ {Swarm_Lifecycle, Lifecycle_Manager, Manager_Init}
# =============================================================================
import importlib
import logging
import sqlite3
import time
import uuid
from collections.abc import Callable
from pathlib import Path
from threading import RLock
from typing import Any

from nucleus.Z_Spore.interfaces.swarm import (
    ISwarmLifecycle,
    TaskResult,
    WorkerBundle,
    WorkerHandle,
    WorkerState,
)
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)


# ─── Lazy imports (avoid hard dependency on optional organs) ──────────────────
try:
    from organs.D_Execution.organs.engine.spore_registry import (  # noqa: F401
        SporeNotFoundError,
        SporeRegistry,
    )
except ImportError:
    from engine.spore_registry import SporeRegistry  # type: ignore[no-redef]

    SporeNotFoundError = Exception  # type: ignore[assignment,misc]  # noqa: N818

try:
    from organs.D_Execution.organs.engine.hatcher import (  # noqa: F401
        Hatcher,
        HatchError,
        HatchTimeoutError,
    )
except ImportError:
    from engine.hatcher import Hatcher  # type: ignore[no-redef]

    HatchError = Exception  # type: ignore[assignment,misc]
    HatchTimeoutError = Exception  # type: ignore[assignment,misc]

try:
    from nucleus.Z_Microkernel.organs.synapse_registry import get_synapse_registry

    _HAS_SYNAPSE_REGISTRY = True
except ImportError:
    _HAS_SYNAPSE_REGISTRY = False

try:
    from nucleus.Z_Microkernel.organs.metabolic_watchdog import MetabolicWatchdog

    _HAS_WATCHDOG = True
except ImportError:
    _HAS_WATCHDOG = False

try:
    NectarEngine = __import__(
        "organs.D_Economy.organs.nectar_engine", fromlist=["NectarEngine"]
    ).NectarEngine
    CrystallizationGate = __import__(
        "organs.D_Genesis.organs.crystallization_gate", fromlist=["CrystallizationGate"]
    ).CrystallizationGate

    _HAS_REWARD_ENGINES = True
except ImportError:
    try:
        NectarEngine = __import__(
            "organs.D_Economy.organs.nectar_engine", fromlist=["NectarEngine"]
        ).NectarEngine  # type: ignore[no-redef]
        CrystallizationGate = __import__(
            "organs.D_Genesis.organs.crystallization_gate", fromlist=["CrystallizationGate"]
        ).CrystallizationGate  # type: ignore[no-redef]

        _HAS_REWARD_ENGINES = True
    except (ImportError, TypeError, ValueError, AttributeError) as e:
        _log.error("%s: %s", type(e).__name__, e)
        _HAS_REWARD_ENGINES = False

try:
    from organs.D_Execution.organs.engine.swarm_result_collector import SwarmResultCollector

    _HAS_RESULT_COLLECTOR = True
except ImportError:
    try:
        from engine.swarm_result_collector import SwarmResultCollector  # type: ignore[no-redef]

        _HAS_RESULT_COLLECTOR = True
    except ImportError:
        _HAS_RESULT_COLLECTOR = False

try:
    from organs.D_Execution.organs.engine.swarm_state_store import SwarmStateStore

    _HAS_STATE_STORE = True
except ImportError:
    _HAS_STATE_STORE = False

logger = logging.getLogger(__name__)

_DEGRADED_RUNTIME_EU_CAP = 0.5

try:
    from organs.D_Execution.organs.engine.consensus_monitor import ConsensusMonitor

    _HAS_CONSENSUS_MONITOR = True
except ImportError:
    try:
        from engine.consensus_monitor import ConsensusMonitor  # type: ignore[no-redef]

        _HAS_CONSENSUS_MONITOR = True
    except ImportError:
        _HAS_CONSENSUS_MONITOR = False

# ─── Valid state transitions ───────────────────────────────────────────────────
_VALID_TRANSITIONS: dict[WorkerState, set[WorkerState]] = {
    WorkerState.SPORE: {WorkerState.HATCHING},
    WorkerState.HATCHING: {WorkerState.ACTIVE, WorkerState.REAPED},
    WorkerState.ACTIVE: {WorkerState.STARVING, WorkerState.CRYSTALLIZING, WorkerState.REAPED},
    WorkerState.STARVING: {WorkerState.REAPED, WorkerState.ACTIVE, WorkerState.CRYSTALLIZING},
    WorkerState.CRYSTALLIZING: {WorkerState.REAPED},
    WorkerState.REAPED: set(),  # terminal
}


class InvalidTransitionError(RuntimeError):
    """Raised when a requested state transition is not permitted."""


class WorkerNotFoundError(LookupError):
    """Raised when a worker_id is not in the active registry."""


class SwarmLifecycleManager(BaseMembrane, ISwarmLifecycle):
    """
    Thread-safe state machine for Swarm Worker lifecycle management.

    Responsibilities:
    - Translate capability requests → spore templates via SporeRegistry.
    - Delegate process spawning to Hatcher.
    - Maintain an internal ``{worker_id: WorkerHandle}`` registry under RLock.
    - Register/unregister live workers with SynapseRegistry for discovery.
    - Enforce the WorkerState machine transitions.

    Usage::

        manager = SwarmLifecycleManager()
        handle = manager.spawn("code.generation.python", eu_budget=5000.0, task_prompt="Write a sort")
        bundle = manager.reap(handle.worker_id)
    """

    def __init__(
        self,
        spore_registry: SporeRegistry | None = None,
        hatcher: Hatcher | None = None,
        db_path: str | Path | None = None,
    ) -> None:
        super().__init__(metadata_path="D-Execution/organs/swarm_lifecycle_manager.py")
        self._lock = RLock()
        self._workers: dict[str, WorkerHandle] = {}
        self._bundles: dict[str, WorkerBundle] = {}
        self._heartbeats: dict[str, float] = {}
        self._heartbeat_timeout: float = 30.0

        # SQLite persistence (optional)
        self._state_store: SwarmStateStore | None = None
        if db_path is not None and _HAS_STATE_STORE:
            self._state_store = SwarmStateStore(db_path)

        # Injected or auto-instantiated dependencies
        self._spore_registry = spore_registry or SporeRegistry()
        self._hatcher = hatcher or Hatcher()

        # SynapseRegistry integration (optional)
        self._synapse_registry = None
        if _HAS_SYNAPSE_REGISTRY:
            try:
                self._synapse_registry = get_synapse_registry()
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(f"[SwarmLifecycleManager] SynapseRegistry unavailable: {exc}")

        # MetabolicWatchdog integration (optional, lazy)
        self._watchdog: Any | None = None

        # NectarEngine + CrystallizationGate integration (optional, lazy)
        self._nectar_engine: Any | None = None
        self._crystal_gate: Any | None = None

        # Callbacks: worker_id → callable, invoked on state change
        self._state_change_callbacks: list[Callable[[str, WorkerState, WorkerState], None]] = []

        # Soul context: set when a possession session becomes active
        self._soul_context: dict | None = None

        # Track internal-thread worker IDs for list_active_threads()
        self._thread_worker_ids: set[str] = set()

        # Result collector — started lazily before first worker hatch
        self._result_collector: SwarmResultCollector | None = None

        # ConsensusMonitor — lazy-initialised for parallel dispatch batches
        self._consensus_monitor: Any | None = None

        self.initialize()

    # ─── IOrgan lifecycle ─────────────────────────────────────────────────────

    def initialize(self) -> None:
        super().initialize()
        logger.info("[SwarmLifecycleManager] Initialized.")
        self._emit_lifecycle_event("swarm.started", {"status": "initialized"})

    def shutdown(self) -> None:
        """Reap all active workers on shutdown."""
        if self._result_collector is not None:
            self._result_collector.stop()
            self._result_collector = None
        with self._lock:
            active_ids = [
                wid for wid, h in self._workers.items() if h.state not in (WorkerState.REAPED,)
            ]
        for wid in active_ids:
            try:
                self.reap_by_id(wid, reason="SwarmLifecycleManager.shutdown")
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(f"[SwarmLifecycleManager] Shutdown reap error for {wid}: {exc}")
        # Stop the watchdog daemon thread
        if self._watchdog is not None:
            try:
                self._watchdog.shutdown()
            except (TypeError, ValueError, AttributeError) as exc:
                logger.debug(f"[SwarmLifecycleManager] Watchdog shutdown error: {exc}")
        # Close SQLite persistence
        if self._state_store is not None:
            self._state_store.close()
            self._state_store = None
        super().shutdown()
        self._emit_lifecycle_event("swarm.stopped", {"status": "shutdown"})

    # ═══════════════════════════════════════════════════════════════════════════════
    # [RFC-024] Cluster / Federation Integration
    # ═══════════════════════════════════════════════════════════════════════════════

    def init_cluster(self, bootstrap_nodes: list[str] | None = None) -> bool:
        """
        Initialize this node as part of a cluster.

        Args:
            bootstrap_nodes: List of peer addresses (host:port) to connect to.

        Returns:
            True if cluster initialization succeeded.

        Example:
            >>> manager.init_cluster(["node1:8080", "node2:8080"])
            True
        """
        try:
            from nucleus.Z_Microkernel.orchestrator.connectivity_state import (
                ConnectivityManager,
                ConnectivityState,
            )

            self._connectivity = ConnectivityManager()
        except ImportError:
            logger.warning("[SwarmLifecycleManager] ConnectivityManager not available")
            self._connectivity = None

        # Initialize node registry
        self._nodes: dict[str, dict] = {}
        self._bootstrap_nodes = bootstrap_nodes or []

        if not self._bootstrap_nodes:
            logger.info("[SwarmLifecycleManager] Starting in STANDALONE mode (no bootstrap nodes)")
            if self._connectivity:
                self._connectivity.transition(
                    ConnectivityState.STANDALONE  # type: ignore[name-defined]
                )
            return True

        # Attempt to connect to bootstrap nodes
        if self._connectivity:
            self._connectivity.transition(ConnectivityState.CONNECTING)  # type: ignore[name-defined]

        discovered = self.discover_peers()
        if discovered:
            if self._connectivity:
                self._connectivity.transition(ConnectivityState.ONLINE)  # type: ignore[name-defined]
            logger.info(f"[SwarmLifecycleManager] Cluster initialized with {len(discovered)} peers")
            return True
        else:
            # Fall back to standalone mode
            if self._connectivity:
                self._connectivity.transition(ConnectivityState.STANDALONE)  # type: ignore[name-defined]
            logger.warning(
                "[SwarmLifecycleManager] No peers discovered, falling back to STANDALONE"
            )
            return False

    def discover_peers(self) -> list[str]:
        """
        Discover available peers via DHT or bootstrap list.

        Returns:
            List of discovered peer addresses.

        Note:
            This is a placeholder implementation. Full DHT discovery
            requires integration with D-Gateway federation router.
        """
        logger.info("Peer discovery using bootstrap probing (DHT not yet integrated)")
        discovered: list[str] = []

        # Try each bootstrap node
        for node_addr in self._bootstrap_nodes:
            try:
                logger.debug(f"[SwarmLifecycleManager] Probing bootstrap node: {node_addr}")
                # For now, assume node is reachable if address is valid
                if ":" in node_addr:
                    discovered.append(node_addr)
                    self._nodes[node_addr] = {
                        "status": "reachable",
                        "last_seen": time.time(),
                    }
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(f"[SwarmLifecycleManager] Failed to probe {node_addr}: {exc}")

        logger.info(f"[SwarmLifecycleManager] Discovered {len(discovered)} peers")
        return discovered

    def sync_state(self, node_id: str) -> bool:
        """
        Synchronize local state with a remote node via CRDT.

        Args:
            node_id: Target node address for sync.

        Returns:
            True if sync succeeded.

        Note:
            This is a placeholder for CRDT-based state synchronization.
            Full implementation requires integration with D-Memory CRDT layer.
        """
        if node_id not in self._nodes:
            logger.warning(f"[SwarmLifecycleManager] Unknown node: {node_id}")
            return False

        try:
            logger.info("State sync using direct transfer (CRDT integration pending)")
            logger.debug(f"[SwarmLifecycleManager] Syncing state with {node_id}")

            # Update last sync time
            self._nodes[node_id]["last_sync"] = time.time()
            return True

        except (TypeError, ValueError, AttributeError) as exc:
            logger.error(f"[SwarmLifecycleManager] State sync failed with {node_id}: {exc}")
            return False

    def get_cluster_status(self) -> dict:
        """
        Get current cluster/federation status.

        Returns:
            Dictionary with cluster status information.
        """
        return {
            "connectivity": self._connectivity.get_status_dict() if self._connectivity else None,
            "nodes": dict(self._nodes),
            "bootstrap_nodes": list(self._bootstrap_nodes),
            "active_workers": len([w for w in self._workers.values() if w.state.name == "ACTIVE"]),
        }

    def _ensure_watchdog(self) -> None:
        """Lazily start MetabolicWatchdog only when worker lifecycle tracking is needed."""
        if self._watchdog is not None or not _HAS_WATCHDOG:
            return
        try:
            self._watchdog = MetabolicWatchdog()
            self._watchdog.set_state_callback(self.update_state)
            self._watchdog.start()
            logger.info("[SwarmLifecycleManager] MetabolicWatchdog started.")
        except (TypeError, ValueError, AttributeError) as exc:
            logger.warning("[SwarmLifecycleManager] MetabolicWatchdog unavailable: %s", exc)
            self._watchdog = None

    def _ensure_reward_engines(self) -> None:
        """Lazily resolve reward engines on the first reap path that needs them."""
        if (
            self._nectar_engine is not None and self._crystal_gate is not None
        ) or not _HAS_REWARD_ENGINES:
            return
        try:
            if self._nectar_engine is None:
                self._nectar_engine = NectarEngine()
            if self._crystal_gate is None:
                self._crystal_gate = CrystallizationGate()
            logger.info("[SwarmLifecycleManager] NectarEngine + CrystallizationGate ready.")
        except (TypeError, ValueError, AttributeError) as exc:
            logger.warning("[SwarmLifecycleManager] Reward engines unavailable: %s", exc)
            self._nectar_engine = None
            self._crystal_gate = None

    def _ensure_result_collector(self) -> None:
        """Lazily start the result collector before workers can publish TaskResults."""
        if self._result_collector is not None or not _HAS_RESULT_COLLECTOR:
            return
        try:
            self._result_collector = SwarmResultCollector(
                result_callback=self._safe_record_task_result
            )
            self._result_collector.start()
        except (TypeError, ValueError, AttributeError) as exc:
            logger.warning("[SwarmLifecycleManager] SwarmResultCollector failed to start: %s", exc)
            self._result_collector = None

    def _ensure_consensus_monitor(self) -> None:
        """Lazily instantiate ConsensusMonitor for parallel dispatch only."""
        if self._consensus_monitor is not None or not _HAS_CONSENSUS_MONITOR:
            return
        try:
            self._consensus_monitor = ConsensusMonitor(hatcher=self._hatcher)
            logger.info("[SwarmLifecycleManager] ConsensusMonitor ready.")
        except (TypeError, ValueError, AttributeError) as exc:
            logger.warning("[SwarmLifecycleManager] ConsensusMonitor unavailable: %s", exc)
            self._consensus_monitor = None

    # ─── ISwarmLifecycle implementation ──────────────────────────────────────

    def hatch(
        self, spore_id: str, task_prompt: str, eu_budget: float, soul_context: dict | None = None
    ) -> WorkerHandle:
        """Spawn a worker directly by spore_id (ISwarmLifecycle contract).

        Prefer :meth:`spawn` for capability-based lookup.

        Args:
            spore_id:     ID of the spore template to use.
            task_prompt:  Task description passed to the worker CLI.
            eu_budget:    EU budget ceiling; if ≤ 0 uses the spore default.
            soul_context: Optional soul role context dict. When ``None`` the
                          instance-level ``_soul_context`` (set via
                          :meth:`set_soul_context`) is used automatically.
        """
        spore_config = self._spore_registry.get_spore(spore_id)
        if eu_budget <= 0:
            eu_budget = float(spore_config.get("default_eu_budget", 1000.0))
        effective_soul = soul_context if soul_context is not None else self._soul_context
        return self._do_hatch(spore_config, task_prompt, eu_budget, soul_context=effective_soul)

    def reap(self, handle: WorkerHandle, reason: str = "explicit_reap") -> WorkerBundle:
        """Terminate worker referenced by handle (ISwarmLifecycle contract)."""
        return self.reap_by_id(handle.worker_id, reason=reason)

    def list_active(self) -> list[WorkerHandle]:
        """Return all workers in ACTIVE or STARVING state."""
        with self._lock:
            return [
                h
                for h in self._workers.values()
                if h.state in (WorkerState.ACTIVE, WorkerState.STARVING)
            ]

    def list_active_threads(self) -> list[WorkerHandle]:
        """Return WorkerHandles for all active internal-thread workers.

        Filters the worker registry to those spawned via ``handler_type:
        internal_thread`` that are currently in ACTIVE or STARVING state.

        Returns:
            List of :class:`~nucleus.interfaces.swarm.WorkerHandle` objects
            (may be empty if no thread workers are active).
        """
        with self._lock:
            return [
                h
                for worker_id, h in self._workers.items()
                if worker_id in self._thread_worker_ids
                and h.state in (WorkerState.ACTIVE, WorkerState.STARVING)
            ]

    # ─── Extended public API ──────────────────────────────────────────────────

    def ping_heartbeat(self, worker_id: str) -> None:
        with self._lock:
            self._heartbeats[worker_id] = time.time()

    def get_stale_workers(self) -> list[str]:
        with self._lock:
            stale = []
            now = time.time()
            for worker_id, last_ping in self._heartbeats.items():
                if now - last_ping > self._heartbeat_timeout:
                    if worker_id in self._workers:
                        h = self._workers[worker_id]
                        if h.state == WorkerState.ACTIVE:
                            stale.append(worker_id)
            return stale

    def spawn(
        self,
        capability: str,
        eu_budget: float,
        task_prompt: str,
        cost_class: str | None = None,
        soul_context: dict | None = None,
    ) -> WorkerHandle:
        """Find the best spore by capability and hatch a new Worker.

        Args:
            capability:   Dot-separated capability string, e.g.
                          ``"code.generation.python"``.
            eu_budget:    Maximum EU the worker may consume.  If ≤ 0, the
                          spore's ``default_eu_budget`` is used.
            task_prompt:  Initial task description passed to the worker CLI.
            cost_class:   Optional cost-class constraint for spore selection.
            soul_context: Optional soul role context dict. When ``None`` the
                          instance-level ``_soul_context`` (set via
                          :meth:`set_soul_context`) is used automatically.

        Returns:
            A live :class:`WorkerHandle` in ``ACTIVE`` state.

        Raises:
            SporeNotFoundError: No spore matches the capability.
            HatchError:         Subprocess exited immediately.
            HatchTimeoutError:  Subprocess did not start within timeout.
        """
        spore_config = self._spore_registry.find_spore_by_capability(
            capability, cost_class=cost_class
        )
        if eu_budget <= 0:
            eu_budget = float(spore_config.get("default_eu_budget", 1000.0))
        effective_soul = soul_context if soul_context is not None else self._soul_context
        return self._do_hatch(spore_config, task_prompt, eu_budget, soul_context=effective_soul)

    def dispatch_parallel(
        self,
        capabilities: list[str],
        task_prompt: str,
        eu_budget: float = 0.0,
        consensus_threshold: float = 0.5,
        soul_context: dict | None = None,
    ) -> list[WorkerHandle]:
        """Spawn a parallel batch of workers and wire ConsensusMonitor for early stopping.

        Implements the Parallel-Probe pattern (arXiv:2602.03845): multiple
        workers receive the same task; as soon as a strict majority agree on
        success/failure the ConsensusMonitor cancels remaining workers, saving
        on average ~69% of compute.

        When ``ConsensusMonitor`` is unavailable the method degrades gracefully
        and simply spawns all workers without early-stopping logic.

        Args:
            capabilities:        List of capability strings — one worker is
                                 spawned per entry (duplicates allowed).
            task_prompt:         Shared task description for all workers.
            eu_budget:           Per-worker EU ceiling (<=0 uses spore default).
            consensus_threshold: Fraction of workers required for consensus
                                 (default 0.5 -> strict majority).
            soul_context:        Optional soul context forwarded to each worker.

        Returns:
            List of WorkerHandle objects for all spawned workers.
        """
        if not capabilities:
            return []

        batch_id = f"batch-{uuid.uuid4().hex[:8]}"
        handles: list[WorkerHandle] = []

        # Spawn all workers
        for cap in capabilities:
            try:
                handle = self.spawn(
                    capability=cap,
                    eu_budget=eu_budget,
                    task_prompt=task_prompt,
                    soul_context=soul_context,
                )
                handles.append(handle)
            except (OSError, ValueError, RuntimeError) as exc:
                logger.warning(
                    "[SwarmLifecycleManager] dispatch_parallel: spawn '%s' failed — %s",
                    cap,
                    exc,
                )

        if not handles:
            logger.warning("[SwarmLifecycleManager] dispatch_parallel: no workers spawned.")
            return handles

        # Wire ConsensusMonitor for early-stopping if available
        self._ensure_consensus_monitor()
        if self._consensus_monitor is not None:
            worker_ids = [h.worker_id for h in handles]
            try:
                self._consensus_monitor.create_group(
                    group_id=batch_id,
                    worker_ids=worker_ids,
                    threshold=consensus_threshold,
                )
                logger.info(
                    "[SwarmLifecycleManager] dispatch_parallel: batch '%s' monitoring %d workers "
                    "(threshold=%.2f).",
                    batch_id,
                    len(worker_ids),
                    consensus_threshold,
                )
            except (OSError, ValueError, RuntimeError) as exc:
                logger.warning(
                    "[SwarmLifecycleManager] dispatch_parallel: ConsensusMonitor.create_group "
                    "failed — %s",
                    exc,
                )
        else:
            logger.debug(
                "[SwarmLifecycleManager] dispatch_parallel: ConsensusMonitor unavailable, "
                "running without early stopping."
            )

        self._emit_lifecycle_event(
            "dispatch.parallel.started",
            {"batch_id": batch_id, "worker_count": len(handles)},
        )
        return handles

    def set_soul_context(self, soul_context: dict | None) -> None:
        """Set the soul context for all subsequent worker spawns.

        Called when a possession session becomes active (or clears on exit).
        All future :meth:`hatch` / :meth:`spawn` calls will automatically
        inject the stored soul context into subprocess environments unless
        an explicit ``soul_context`` argument is provided at call time.

        Args:
            soul_context: Role context dict from
                          ``PossessionSession.role_context()``, or ``None``
                          to clear (e.g. after ``exit_possession``).
        """
        with self._lock:
            self._soul_context = soul_context
        if soul_context is not None:
            logger.info(
                "[SwarmLifecycleManager] Soul context set: role_id=%r",
                soul_context.get("role_id"),
            )
        else:
            logger.info("[SwarmLifecycleManager] Soul context cleared.")

    def apply_governance_action(
        self,
        worker_id: str,
        *,
        action: str,
        actor_id: str,
        reason: str,
    ) -> dict[str, Any]:
        """Apply a runtime governance action to a currently tracked worker."""
        from nucleus.Z_Spore.interfaces.lineage_governance import GovernanceAction

        normalized_action = GovernanceAction(str(action).upper())

        with self._lock:
            handle = self._workers.get(worker_id)
        if handle is None:
            raise WorkerNotFoundError(
                f"[SwarmLifecycleManager] Worker '{worker_id}' not found for governance action."
            )

        governance_state = self._governance_state_from_handle(handle)
        event = governance_state.apply_action(
            normalized_action,
            actor_id=actor_id,
            reason=reason,
        )
        self._project_governance_state_onto_handle(handle, governance_state)

        runtime_effect = "status_only"
        if normalized_action is GovernanceAction.DOWNGRADE:
            handle.eu_budget = min(handle.eu_budget, _DEGRADED_RUNTIME_EU_CAP)
            if handle.state == WorkerState.ACTIVE:
                self.update_state(worker_id, WorkerState.STARVING)
            runtime_effect = "budget_capped"
        elif normalized_action is GovernanceAction.RESTORE:
            if handle.state == WorkerState.STARVING:
                self.update_state(worker_id, WorkerState.ACTIVE)
            runtime_effect = "restored"
        elif normalized_action in (GovernanceAction.FREEZE, GovernanceAction.RECLAIM):
            runtime_effect = "reaped"
            self.reap_by_id(
                worker_id,
                reason=f"governance:{normalized_action.value.lower()}:{reason}",
            )
            with self._lock:
                handle = self._workers[worker_id]
            self._project_governance_state_onto_handle(handle, governance_state)

        self._emit_lifecycle_event(
            "worker.governance.updated",
            {
                "worker_id": worker_id,
                "action": normalized_action.value,
                "status": governance_state.status.value,
                "runtime_effect": runtime_effect,
            },
        )
        return {
            "worker_id": worker_id,
            "governance_status": governance_state.status.value,
            "runtime_effect": runtime_effect,
            "last_action": event.action.value,
            "last_reason": event.reason,
        }

    def reap_by_id(self, worker_id: str, reason: str = "explicit_reap") -> WorkerBundle:
        """Terminate a worker by ID and return its lifecycle bundle.

        Args:
            worker_id: Worker to terminate.
            reason:    Human-readable reason (for logs and post-mortem).

        Returns:
            :class:`WorkerBundle` with all accumulated task results.

        Raises:
            WorkerNotFoundError: If worker_id is unknown.
        """
        with self._lock:
            handle = self._workers.get(worker_id)
        if handle is None:
            raise WorkerNotFoundError(f"[SwarmLifecycleManager] Worker '{worker_id}' not found.")

        logger.info(
            f"[SwarmLifecycleManager] Reaping worker='{worker_id}' state={handle.state.value} "
            f"reason='{reason}'"
        )

        # Unwatch from MetabolicWatchdog BEFORE process termination (prevents kill race)
        if self._watchdog is not None:
            try:
                self._watchdog.unwatch(worker_id)
            except (TypeError, ValueError, AttributeError) as exc:
                logger.debug(f"[SwarmLifecycleManager] Watchdog.unwatch skipped: {exc}")

        # Terminate the subprocess
        try:
            self._hatcher.terminate(worker_id, reason=reason)
        except KeyError:
            logger.debug(
                f"[SwarmLifecycleManager] Hatcher doesn't own '{worker_id}' — may be internal_thread"
            )
        except (TypeError, ValueError, AttributeError) as exc:
            logger.warning(f"[SwarmLifecycleManager] Terminate error for '{worker_id}': {exc}")

        # Unregister from SynapseRegistry
        self._synapse_unregister(worker_id)

        # Build and cache bundle
        bundle = self._build_bundle(worker_id)
        with self._lock:
            self._bundles[worker_id] = bundle

        # Calculate and distribute nectar rewards
        self._ensure_reward_engines()
        if self._nectar_engine is not None and bundle.task_results:
            try:
                total_nectar = 0.0
                for result in bundle.task_results:
                    task_budget = result.eu_consumed * 1.5  # estimate from consumed EU
                    nectar = self._nectar_engine.calculate_reward(result, task_budget)
                    total_nectar += nectar
                if total_nectar > 0:
                    self._nectar_engine.distribute(worker_id, total_nectar)
                    bundle.nectar_earned = total_nectar
                    logger.info(
                        f"[SwarmLifecycleManager] 💰 Nectar {total_nectar:.1f} EU "
                        f"distributed to '{worker_id}'"
                    )
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(f"[SwarmLifecycleManager] Nectar calculation skipped: {exc}")

        # Evaluate worker bundle for crystallization (before terminal REAPED state)
        if self._crystal_gate is not None:
            try:
                self._transition_state(worker_id, WorkerState.CRYSTALLIZING, _from=None)
            except (InvalidTransitionError, WorkerNotFoundError):
                pass  # state not compatible — skip crystallization phase

            try:
                proposal = self._crystal_gate.propose(bundle)
                if proposal.approved:
                    committed = self._crystal_gate.commit_with_bundle(proposal, bundle)
                    if committed:
                        logger.info(
                            f"[SwarmLifecycleManager] 💎 Worker '{worker_id}' "
                            f"crystallized (Ω={proposal.omega_score:.3f})"
                        )
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(f"[SwarmLifecycleManager] Crystallization skipped: {exc}")

        # Terminal state — REAPED
        self._transition_state(worker_id, WorkerState.REAPED, _from=None)

        # Persist reap to SQLite
        if self._state_store is not None:
            try:
                self._state_store.mark_reaped(worker_id)
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError, sqlite3.Error):
                logger.debug("[SwarmLifecycleManager] State store mark_reaped failed")

        logger.info(
            f"[SwarmLifecycleManager] ✅ Worker '{worker_id}' reaped. "
            f"tasks={bundle.total_tasks} success={bundle.successful_tasks} "
            f"eu={bundle.total_eu_consumed:.1f}"
        )
        self._emit_lifecycle_event(
            "worker.terminated",
            {"worker_id": worker_id, "reason": reason, "tasks": bundle.total_tasks},
        )
        return bundle

    def update_state(self, worker_id: str, new_state: WorkerState) -> None:
        """Transition a worker to a new state (callable by external monitors).

        Args:
            worker_id: Target worker.
            new_state: Desired next state.

        Raises:
            WorkerNotFoundError:  If worker_id is unknown.
            InvalidTransitionError: If the transition is not permitted by the
                state machine.
        """
        self._transition_state(worker_id, new_state, _from=None)

    def _safe_record_task_result(self, result: TaskResult) -> None:
        """Callback shim used by :class:`SwarmResultCollector`.

        Wraps :meth:`record_task_result` and downgrades
        :class:`WorkerNotFoundError` to a debug log so CLI workers that were
        spawned outside of this manager (e.g. standalone ``CliAvatarWorker``
        processes) do not cause unhandled exceptions in the collector thread.
        """
        try:
            self.record_task_result(result)
        except WorkerNotFoundError:
            logger.debug(
                "[SwarmLifecycleManager] TaskResult for unregistered worker '%s' "
                "received via bus — ignored (CLI worker not tracked by this manager).",
                result.worker_id,
            )

    def record_task_result(self, result: TaskResult) -> None:
        """Append a completed TaskResult to the worker's accumulating bundle data.

        Args:
            result: Completed TaskResult from the execution layer.

        Raises:
            WorkerNotFoundError: If result.worker_id is unknown.
        """
        with self._lock:
            if result.worker_id not in self._workers:
                raise WorkerNotFoundError(
                    f"[SwarmLifecycleManager] Worker '{result.worker_id}' not found "
                    f"when recording task result."
                )
            handle = self._workers[result.worker_id]
            handle.eu_consumed += result.eu_consumed
            handle.last_heartbeat = time.time()

            # Accumulate into pre-bundle list stored on the handle (as metadata)
            if not hasattr(handle, "_task_results"):
                object.__setattr__(handle, "_task_results", [])
            handle._task_results.append(result)  # type: ignore[attr-defined]

        # Persist task result to SQLite
        if self._state_store is not None:
            try:
                self._state_store.save_task_result(
                    result.worker_id,
                    {
                        "task_id": result.task_id,
                        "success": result.success,
                        "output": result.output,
                        "eu_consumed": result.eu_consumed,
                        "duration_s": result.duration_s,
                        "quality_score": result.quality_score,
                        "error": result.error,
                    },
                )
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError, sqlite3.Error):
                logger.debug("[SwarmLifecycleManager] State store save_task_result failed")

        logger.debug(
            f"[SwarmLifecycleManager] Task result recorded for '{result.worker_id}': "
            f"success={result.success} eu={result.eu_consumed:.2f}"
        )
        self._emit_lifecycle_event(
            "task.result.recorded",
            {"worker_id": result.worker_id, "success": result.success, "eu": result.eu_consumed},
        )

        # Feed result into ConsensusMonitor for early-stopping (Parallel-Probe fanout)
        if self._consensus_monitor is not None:
            try:
                self._consensus_monitor.on_result(result)
            except (AttributeError, RuntimeError, TypeError, ValueError):
                pass

    def touch_heartbeat(self, worker_id: str) -> None:
        """Update last_heartbeat timestamp for a worker (called by the worker itself).

        Args:
            worker_id: Worker whose heartbeat should be refreshed.
        """
        with self._lock:
            handle = self._workers.get(worker_id)
            if handle:
                handle.last_heartbeat = time.time()

        # Persist updated heartbeat to SQLite
        if self._state_store is not None and handle is not None:
            try:
                self._state_store.save_worker(handle)
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError, sqlite3.Error):
                logger.debug("[SwarmLifecycleManager] State store heartbeat persist failed")

    def recover_from_crash(self) -> list[str]:
        """Load workers that were ACTIVE/HATCHING at last crash and mark them REAPED.

        Returns:
            List of worker_ids that were marked as crashed-and-reaped.
        """
        if self._state_store is None:
            return []
        candidates = self._state_store.get_recovery_candidates()
        recovered_ids: list[str] = []
        for row in candidates:
            wid = row["worker_id"]
            self._state_store.record_transition(
                wid,
                row["state"],
                "REAPED",
                reason="crash_recovery",
            )
            self._state_store.mark_reaped(wid)
            recovered_ids.append(wid)
            logger.info("[SwarmLifecycleManager] Crash recovery: marked worker '%s' as REAPED", wid)
        return recovered_ids

    def register_state_change_callback(
        self, callback: Callable[[str, WorkerState, WorkerState], None]
    ) -> None:
        """Register a callable invoked on every state transition.

        Signature: ``callback(worker_id: str, old_state: WorkerState, new_state: WorkerState)``
        """
        with self._lock:
            self._state_change_callbacks.append(callback)

    def get_handle(self, worker_id: str) -> WorkerHandle:
        """Retrieve a live WorkerHandle by ID.

        Raises:
            WorkerNotFoundError: If not found.
        """
        with self._lock:
            handle = self._workers.get(worker_id)
        if handle is None:
            raise WorkerNotFoundError(f"[SwarmLifecycleManager] Worker '{worker_id}' not found.")
        return handle

    def all_handles(self) -> dict[str, WorkerHandle]:
        """Return a snapshot copy of the internal workers dict."""
        with self._lock:
            return dict(self._workers)

    # ─── Internal helpers ─────────────────────────────────────────────────────

    def _do_hatch(
        self,
        spore_config: dict[str, Any],
        task_prompt: str,
        eu_budget: float,
        soul_context: dict | None = None,
    ) -> WorkerHandle:
        """Common hatch path: register handle, run watchdog hooks."""
        spore_id = spore_config.get("id", "unknown")

        # Enforce max_instances per spore type
        max_instances = int(spore_config.get("max_instances", 99))
        with self._lock:
            current = sum(
                1
                for h in self._workers.values()
                if h.spore_id == spore_id
                and h.state in (WorkerState.HATCHING, WorkerState.ACTIVE, WorkerState.STARVING)
            )
        if current >= max_instances:
            raise RuntimeError(
                f"[SwarmLifecycleManager] Max instances ({max_instances}) reached for "
                f"spore='{spore_id}'. Cannot hatch another worker."
            )

        # Approval gate — enforced when spore metadata declares requires_approval
        if spore_config.get("requires_approval", False):
            try:
                approval_mod = importlib.import_module("organs.D_Governance.organs.approval_router")
                router = approval_mod.ApprovalRouter()
                result = router.request_approval(
                    task_id=spore_id,
                    plan=spore_config,
                    requester="SwarmLifecycleManager",
                )
                if not result.approved:
                    raise PermissionError(
                        f"[SwarmLifecycleManager] Worker hatch denied by ApprovalRouter: "
                        f"spore='{spore_id}' reason='{result.reason}'"
                    )
                _log.info(
                    "[SwarmLifecycleManager] Approval granted for spore='%s' req_id='%s'",
                    spore_id,
                    result.request_id,
                )
            except (ImportError, AttributeError) as exc:
                _log.debug("[SwarmLifecycleManager] ApprovalRouter unavailable, skipping: %s", exc)

        # Register a placeholder in HATCHING state
        placeholder_id = f"worker_{spore_id}_{uuid.uuid4().hex[:8]}"
        placeholder = WorkerHandle(
            worker_id=placeholder_id,
            spore_id=spore_id,
            pid=-1,
            state=WorkerState.HATCHING,
            eu_budget=eu_budget,
        )
        with self._lock:
            self._workers[placeholder_id] = placeholder

        try:
            self._ensure_result_collector()
            self._ensure_watchdog()
            handle = self._hatcher.hatch(
                spore_config, task_prompt, eu_budget, soul_context=soul_context
            )
        except (TypeError, ValueError, AttributeError) as exc:
            # Remove failed placeholder and propagate
            with self._lock:
                self._workers.pop(placeholder_id, None)
            logger.error(f"[SwarmLifecycleManager] Hatch failed for spore='{spore_id}': {exc}")
            raise

        # Replace placeholder with the real handle
        with self._lock:
            self._workers.pop(placeholder_id, None)
            self._workers[handle.worker_id] = handle
            # Track internal-thread workers for list_active_threads()
            if spore_config.get("handler_type") == "internal_thread":
                self._thread_worker_ids.add(handle.worker_id)

        # Persist worker to SQLite
        if self._state_store is not None:
            try:
                self._state_store.save_worker(handle)
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError, sqlite3.Error):
                logger.debug("[SwarmLifecycleManager] State store save_worker failed")

        # Wire watchdog monitoring for this worker
        self._ensure_watchdog()
        if self._watchdog is not None:
            try:
                self._watchdog.watch(handle)
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(
                    f"[SwarmLifecycleManager] Watchdog.watch failed for '{handle.worker_id}': {exc}"
                )

        logger.info(
            f"[SwarmLifecycleManager] ✅ Spawned worker='{handle.worker_id}' "
            f"spore='{spore_id}' pid={handle.pid}"
        )
        self._emit_lifecycle_event(
            "worker.spawned",
            {"worker_id": handle.worker_id, "spore_id": spore_id, "pid": handle.pid},
        )

        # Wire bos://D-Memory/store — persist agent metadata cross-domain.
        # Uses importlib so D-Memory remains an optional dependency.
        self._store_agent_metadata_via_bos(handle.worker_id, spore_id, handle.pid)

        return handle

    def _store_agent_metadata_via_bos(self, worker_id: str, spore_id: str, pid: int) -> None:
        """Persist spawned-worker metadata via bos://D-Memory/store.

        Uses importlib so that D-Memory is a soft dependency; any failure is
        silently swallowed so the hatch path is never disrupted.
        """
        try:
            import importlib as _il  # noqa: PLC0415

            _mem = _il.import_module("organs.D_Memory.organs.unified_memory_api")
            _api_cls = _mem.UnifiedMemoryAPI
        except (ImportError, ModuleNotFoundError, AttributeError) as exc:
            logger.debug("[SwarmLifecycleManager] UnifiedMemoryAPI unavailable: %s", exc)
            return

        import asyncio as _asyncio  # noqa: PLC0415
        import json as _json  # noqa: PLC0415

        key = f"bos://D-Memory/agent/{worker_id}/metadata"
        value = _json.dumps({"worker_id": worker_id, "spore_id": spore_id, "pid": pid})

        try:
            loop = _asyncio.get_running_loop()
        except RuntimeError:
            try:
                _asyncio.run(_api_cls().store(key=key, value=value, importance=0.3, ttl=3600.0))
            except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
                logger.debug("[SwarmLifecycleManager] metadata persistence skipped: %s", exc)
            return

        try:
            loop.create_task(_api_cls().store(key=key, value=value, importance=0.3, ttl=3600.0))
        except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
            logger.debug("[SwarmLifecycleManager] metadata persistence skipped: %s", exc)

    def _governance_state_from_handle(self, handle: WorkerHandle):
        """Rebuild a GovernanceState from handle attributes."""
        from nucleus.Z_Spore.interfaces.lineage_governance import (
            GovernanceAction,
            GovernanceState,
            GovernanceStatus,
            InvalidGovernanceTransition,
        )

        status_raw = str(getattr(handle, "governance_status", "") or "ACTIVE").upper()
        try:
            status = GovernanceStatus(status_raw)
        except ValueError:
            status = GovernanceStatus.ACTIVE

        state = GovernanceState(status=status)
        history = getattr(handle, "governance_history", [])
        if not isinstance(history, list):
            return state
        if history and status is not GovernanceStatus.ACTIVE:
            state = GovernanceState()
        for item in history:
            if not isinstance(item, dict) or "action" not in item:
                continue
            try:
                state.apply_action(
                    GovernanceAction(str(item["action"]).upper()),
                    actor_id=str(item.get("actor_id", "")),
                    reason=str(item.get("reason", "")),
                    occurred_at=str(item.get("occurred_at", "")) or None,
                )
            except (InvalidGovernanceTransition, ValueError):
                continue
        if not history:
            state.status = status
        return state

    @staticmethod
    def _project_governance_state_onto_handle(handle: WorkerHandle, governance_state) -> None:
        """Persist governance status/history back onto a live handle."""
        handle.governance_status = governance_state.status.value
        handle.governance_history = [
            event.to_dict() for event in governance_state.history
        ]

    def _emit_lifecycle_event(self, event_type: str, payload: dict) -> None:
        """Emit a lifecycle event on the EventBus. Best-effort; never disrupts core logic."""
        try:
            from organs.D_Execution.organs.engine.event_bus import (  # noqa: PLC0415
                EventBus,
                make_event,
            )

            bus = EventBus.get_instance()
            bus.publish(make_event(event_type, "swarm_lifecycle_manager", payload))
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError):
            pass

    def _transition_state(
        self,
        worker_id: str,
        new_state: WorkerState,
        _from: WorkerState | None,
    ) -> None:
        """Apply a state transition under the RLock and fire callbacks."""
        with self._lock:
            handle = self._workers.get(worker_id)
            if handle is None:
                raise WorkerNotFoundError(
                    f"[SwarmLifecycleManager] Cannot transition unknown worker='{worker_id}'"
                )
            old_state = handle.state

            # Validate transition
            allowed = _VALID_TRANSITIONS.get(old_state, set())
            if new_state not in allowed:
                raise InvalidTransitionError(
                    f"[SwarmLifecycleManager] Invalid transition: "
                    f"{old_state.value} → {new_state.value} for worker='{worker_id}'"
                )

            handle.state = new_state
            callbacks = list(self._state_change_callbacks)

        # Persist transition + updated worker to SQLite
        if self._state_store is not None:
            try:
                self._state_store.record_transition(
                    worker_id,
                    old_state.value,
                    new_state.value,
                )
                self._state_store.save_worker(handle)
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError, sqlite3.Error):
                logger.debug("[SwarmLifecycleManager] State store transition persist failed")

        logger.info(
            f"[SwarmLifecycleManager] Worker '{worker_id}' {old_state.value} → {new_state.value}"
        )

        # Fire callbacks outside the lock to avoid deadlocks
        for cb in callbacks:
            try:
                cb(worker_id, old_state, new_state)
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(f"[SwarmLifecycleManager] State-change callback error: {exc}")

    def _synapse_unregister(self, worker_id: str) -> None:
        """Unregister worker from SynapseRegistry if it was registered there."""
        if self._synapse_registry is None:
            return
        try:
            # SynapseRegistry stores synapse_id on the worker (if it implements ISynapseWorker)
            # For raw WorkerHandles, we use worker_id as a best-effort lookup
            self._synapse_registry.unregister(worker_id)
        except (TypeError, ValueError, AttributeError) as exc:
            logger.debug(
                f"[SwarmLifecycleManager] SynapseRegistry unregister skipped for "
                f"'{worker_id}': {exc}"
            )

    def _build_bundle(self, worker_id: str) -> WorkerBundle:
        """Assemble a WorkerBundle from accumulated task results."""
        with self._lock:
            handle = self._workers[worker_id]
            task_results: list[TaskResult] = getattr(handle, "_task_results", [])

        total_eu = sum(r.eu_consumed for r in task_results)
        total_tasks = len(task_results)
        successful = sum(1 for r in task_results if r.success)
        (sum(r.quality_score for r in task_results) / total_tasks if total_tasks > 0 else 0.0)

        return WorkerBundle(
            handle=handle,
            task_results=list(task_results),
            total_eu_consumed=total_eu,
            total_tasks=total_tasks,
            successful_tasks=successful,
            nectar_earned=0.0,  # Nectar calculation is delegated to INectarEngine
        )

    # ─── BaseMembrane.call dispatch ───────────────────────────────────────────

    def _handle_spawn(self, params: dict[str, Any]) -> dict[str, Any]:
        capability = params.get("capability", "")
        eu_budget = float(params.get("eu_budget", 0))
        task_prompt = params.get("task_prompt", "")
        cost_class = params.get("cost_class")
        handle = self.spawn(capability, eu_budget, task_prompt, cost_class=cost_class)
        return {
            "status": "ok",
            "worker_id": handle.worker_id,
            "pid": handle.pid,
            "state": handle.state.value,
        }

    def _handle_reap(self, params: dict[str, Any]) -> dict[str, Any]:
        worker_id = params.get("worker_id", "")
        reason = params.get("reason", "api_request")
        bundle = self.reap_by_id(worker_id, reason=reason)
        return {
            "status": "ok",
            "worker_id": worker_id,
            "total_tasks": bundle.total_tasks,
            "successful_tasks": bundle.successful_tasks,
            "total_eu_consumed": bundle.total_eu_consumed,
        }

    def _handle_update_state(self, params: dict[str, Any]) -> dict[str, Any]:
        worker_id = params.get("worker_id", "")
        new_state_str = params.get("new_state", "")
        try:
            new_state = WorkerState(new_state_str)
        except ValueError:
            return {"status": "error", "message": f"Unknown state: {new_state_str}"}
        self.update_state(worker_id, new_state)
        return {"status": "ok", "worker_id": worker_id, "new_state": new_state_str}

    def _handle_governance_action(self, params: dict[str, Any]) -> dict[str, Any]:
        worker_id = params.get("worker_id", "")
        action = params.get("action", "")
        actor_id = params.get("actor_id", "")
        reason = params.get("reason", "")
        result = self.apply_governance_action(
            worker_id,
            action=action,
            actor_id=actor_id,
            reason=reason,
        )
        return {"status": "ok", **result}

    def _handle_list_active(self, params: dict[str, Any]) -> dict[str, Any]:
        handles = self.list_active()
        return {
            "status": "ok",
            "workers": [
                {
                    "worker_id": h.worker_id,
                    "spore_id": h.spore_id,
                    "state": h.state.value,
                    "pid": h.pid,
                    "eu_remaining": h.eu_remaining,
                }
                for h in handles
            ],
        }


# ---------------------------------------------------------------------------
# Auto-register SwarmLifecycleManager.set_soul_context with PossessionManager
# when this module is imported.  Uses the callback registry pattern to keep
# D-Execution and D-Gateway decoupled (no circular imports).
# ---------------------------------------------------------------------------
try:
    __import__("organs.D_Gateway.organs.possession_manager")

    # We register a module-level proxy so that any SwarmLifecycleManager
    # instance created after this point will be updated.  Because the
    # SwarmLifecycleManager is typically a singleton (or created once per
    # process), we store the instance reference when it is first
    # instantiated.  Alternatively, callers may call
    # ``register_soul_context_callback(instance.set_soul_context)``
    # directly after construction.
    _log.debug(
        "[SwarmLifecycleManager] PossessionManager callback registration available — "
        "call register_soul_context_callback(instance.set_soul_context) after construction."
    )
    _POSSESSION_MANAGER_AVAILABLE = True
except ImportError:
    _POSSESSION_MANAGER_AVAILABLE = False
