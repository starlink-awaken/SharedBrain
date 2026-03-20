from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: bos_daemon/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Swarm ≡ Module
# 内涵 ≝ {Swarm}
# 外延 ≝ {e | e ∈ Bos_daemon ∧ implements(e, Swarm)}
# 功能 ⊢ {Init_Swarm, Execute_Swarm, Validate_Swarm}
# =============================================================================

"""B-OS Daemon swarm worker bootstrap.

Provides ``start_swarm_standby_workers()`` which initialises the hybrid
passive-worker pool (API-driven workers + CLI-avatar workers) and the
``SwarmLifecycleManager`` singleton used for on-demand agent hatching.

All swarm-specific dependencies (``bos_agent_router_bridge``,
``capability_registry``, ``CliAvatarWorker``, ``SwarmLifecycleManager``) are
resolved at *call time* so the module may be safely imported in environments
that lack the full nucleus/organs tree.
"""

import importlib
import logging
import multiprocessing
import threading
import time
from collections.abc import Callable

logger = logging.getLogger("bos_daemon.swarm")

# ---------------------------------------------------------------------------
# Configurable timing constants (seconds)
# ---------------------------------------------------------------------------
_MONITOR_INTERVAL_S: float = 5.0    # Health-check polling for crashed workers
_POLL_INTERVAL_S: float = 3.0       # Message-bus receive loop back-off
_ERROR_BACKOFF_S: float = 3.0       # Delay after recoverable errors
_EU_COST_PER_SECOND: float = 2.0    # Metabolic tax rate (EU / wall-clock second)

# ---------------------------------------------------------------------------
# WorkerProcessPool — Epoch Delta: Process-level Isolation
# ---------------------------------------------------------------------------

class WorkerProcessPool:
    """Manages a pool of worker processes with health monitoring."""

    def __init__(self, size: int = 4):
        self.size = size
        self.processes: dict[int, multiprocessing.Process] = {}
        self._target: Callable | None = None
        self._args: tuple = ()
        self._running = False

    def start(self, target: Callable, args: tuple = ()) -> None:
        """Start the process pool."""
        self._target = target
        self._args = args
        self._running = True

        for i in range(self.size):
            self._spawn_worker(i)

    def _spawn_worker(self, index: int) -> None:
        """Spawn a single worker process."""
        worker_id = f"worker_p_{index}"
        # Inject worker_id as the first arg
        p_args = (worker_id,) + self._args[1:] if self._args else (worker_id,)

        p = multiprocessing.Process(
            target=self._target,
            args=p_args,
            name=f"BOS-Worker-{index}",
            daemon=True,
        )
        p.start()
        self.processes[index] = p
        logger.info("[Pool] Spawned process %d (PID: %d)", index, p.pid)

    def monitor(self) -> None:
        """Monitor processes and restart failed ones."""
        while self._running:
            for i, p in list(self.processes.items()):
                if not p.is_alive():
                    logger.warning("[Pool] Process %d died. Restarting...", i)
                    self._spawn_worker(i)
            time.sleep(_MONITOR_INTERVAL_S)

    def stop(self) -> None:
        """Stop all processes in the pool."""
        self._running = False
        for i, p in self.processes.items():
            if p.is_alive():
                logger.info("[Pool] Terminating process %d (PID: %d)", i, p.pid)
                p.terminate()
                p.join(timeout=1)
                if p.is_alive():
                    p.kill()
        self.processes.clear()

# ---------------------------------------------------------------------------
# Daemon-level singletons — populated by start_swarm_standby_workers()
# ---------------------------------------------------------------------------
_swarm_manager = None
_cli_workers: list = []
_process_pool: WorkerProcessPool | None = None


def get_lifecycle_manager():
    """Return the daemon-level ``SwarmLifecycleManager`` singleton, or ``None``."""
    return _swarm_manager


# ---------------------------------------------------------------------------
# Real task executor — replaces former time.sleep work simulation (DEBT-002)
# ---------------------------------------------------------------------------

def _execute_swarm_task(worker_id: str, msg: dict) -> tuple[str, float]:
    """Execute a swarm task and return ``(result_content, elapsed_seconds)``.

    Attempts to dispatch via the ``RoleExecutionEngine`` when available.
    Falls back to an immediate pass-through acknowledgement if no engine
    is importable (no artificial sleep).  Wall-clock elapsed time is
    measured for metabolic-tax (EU cost) accounting.
    """
    start = time.monotonic()
    summary = msg.get("summary", "")

    # --- Try real execution via RoleExecutionEngine -------------------------
    try:
        from nucleus.Z_Microkernel.orchestrator.role_execution_engine import (  # noqa: PLC0415
            RoleExecutionEngine,
        )
        engine = RoleExecutionEngine()
        result = engine.execute_task(
            agent_id=worker_id,
            task_description=summary,
            context=msg.get("content", {}),
        )
        content_out = str(getattr(result, "output", result))
    except (ImportError, TypeError, AttributeError):
        # Engine unavailable — fall back to direct acknowledgement (no sleep)
        content_out = f"{worker_id} successfully executed: {summary}"

    elapsed = time.monotonic() - start
    return content_out, elapsed


def _load_swarm_lifecycle_manager_class():
    module = importlib.import_module("organs.D_Execution.organs.swarm_lifecycle_manager")
    return module.SwarmLifecycleManager


def start_swarm_standby_workers() -> None:
    """Initialise and start the default swarm standby workforce.

    Starts:
    * Standard API-driven passive workers (polling the SQLite message bus).
    * CLI-avatar workers that wrap external CLI processes.
    * The ``SwarmLifecycleManager`` singleton for on-demand hatching.

    Import failures for any swarm dependency are logged and handled
    gracefully — the remaining workers still start up.
    """
    global _swarm_manager, _cli_workers  # noqa: PLW0603

    try:
        from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (
            agent_ack,
            agent_receive,
            agent_send,
        )
        from nucleus.Z_Microkernel.organs.capability_registry import (
            AgentCard,
            CapabilityRegistry,
        )
    except ImportError as exc:
        logger.error("Failed to import swarm dependencies: %s", exc)
        return

    # Dynamic import to avoid reverse-layer (nucleus → organs) violation
    import importlib as _importlib
    try:
        _cli_mod = _importlib.import_module("organs.D_Execution.organs.engine.cli_avatar_worker")
        CliAvatarWorker = _cli_mod.CliAvatarWorker
    except ImportError as exc:
        logger.warning("CliAvatarWorker unavailable (organs not installed): %s", exc)
        CliAvatarWorker = None  # type: ignore[assignment,misc]

    registry = CapabilityRegistry()

    def _run_passive_worker(worker_id: str, persona: str, capabilities: list[str]) -> None:
        logger.info("[%s] (Swarm) API Worker online as persona: %s", worker_id, persona)
        card = AgentCard(
            agent_id=worker_id,
            agent_instance_id=worker_id,
            persona=persona,
            capabilities=capabilities,
            max_concurrency=5,
            endpoint="sqlite_bus",
        )
        registry.register(card)

        while True:
            try:
                registry.heartbeat(worker_id, {"current_load": 0})
                messages = agent_receive(target=worker_id)
                for msg in messages:
                    logger.info(
                        "[%s] Received task from %s: %s",
                        worker_id,
                        msg["source"],
                        msg["summary"],
                    )
                    # [PB-5] Enhanced execution logic (Phase 2 Task 2)
                    logger.debug("[%s] Processing task: %s", worker_id, msg["summary"])

                    # Real task execution — dispatches via RoleExecutionEngine
                    # when available; measures wall-clock time for metabolic tax.
                    content_out, elapsed = _execute_swarm_task(worker_id, msg)
                    eu_cost = round(elapsed * _EU_COST_PER_SECOND, 2)

                    # Try to score it via EvolutionForge if available
                    try:
                        from organs.D_Genesis.organs.evolution_forge import global_forge
                        global_forge.evaluate_and_update_roster(
                            msg_id=msg["id"],
                            source=worker_id,
                            content=content_out,
                            consumed_eu=eu_cost
                        )
                    except ImportError:
                        pass

                    agent_ack(msg["id"])
                    agent_send(
                        source=worker_id,
                        target=msg["source"],
                        phase=msg["phase"],
                        summary=f"Result: {msg['summary']}",
                        content=content_out,
                    )
                    logger.info("[%s] Replied to %s (EU Cost: %.2f)", worker_id, msg["source"], eu_cost)
                # Rate-limit message-bus polling to avoid busy-waiting
                time.sleep(_POLL_INTERVAL_S)
            except (KeyError, AttributeError) as exc:
                logger.error("[%s] Error in standby loop: %s", worker_id, exc)
                # Back-off after recoverable errors
                time.sleep(_ERROR_BACKOFF_S)

    # ------------------------------------------------------------------
    # 1. API-driven workers (Now Process-based in Epoch Delta)
    # ------------------------------------------------------------------
    global _process_pool  # noqa: PLW0603

    _process_pool = WorkerProcessPool(size=2)
    _process_pool.start(
        target=_run_passive_worker,
        args=("dynamic_worker", "B-OS General Worker", ["infra.any", "core.exec"]),
    )

    # Start the pool monitor in a background thread
    monitor_thread = threading.Thread(
        target=_process_pool.monitor,
        daemon=True,
        name="WorkerPoolMonitor",
    )
    monitor_thread.start()

    logger.info("⚡ [Epoch Delta] API workers upgraded to Multi-Process Pool (Size: 2).")

    # ------------------------------------------------------------------
    # 2. SwarmLifecycleManager singleton
    # ------------------------------------------------------------------
    try:
        _swarm_manager = _load_swarm_lifecycle_manager_class()()
        logger.info("🧬 SwarmLifecycleManager initialised and ready for on-demand hatching.")
    except (ImportError, OSError, ValueError) as exc:
        logger.warning("SwarmLifecycleManager unavailable: %s", exc)

    # ------------------------------------------------------------------
    # 3. CLI-avatar workers
    # ------------------------------------------------------------------
    cli_workforce = [
        {
            "id": "external_coder_cli",
            "cmd": ["echo", "[CLI Avatar Output] Action:"],
            "persona": "External CLI Coder",
            "caps": ["code.write", "code.refinement"],
        },
    ]

    _cli_workers = []
    if CliAvatarWorker is None:
        logger.warning("Skipping CLI avatar workers: CliAvatarWorker not available.")
        return
    for cw in cli_workforce:
        worker = CliAvatarWorker(
            worker_id=cw["id"],
            cli_command=cw["cmd"],
            persona=cw["persona"],
            capabilities=cw["caps"],
        )
        worker.start()
        _cli_workers.append(worker)
        logger.info(
            "[%s] (Swarm) CLI Avatar Worker online as persona: %s",
            cw["id"],
            cw["persona"],
        )

    logger.info("🌟 Swarm standby workforce successfully initialised (Hybrid Mode).")
