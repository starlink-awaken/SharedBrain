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
import sys
import threading
import time
from collections.abc import Callable

logger = logging.getLogger("bos_daemon.swarm")

# ---------------------------------------------------------------------------
# Configurable timing constants (seconds)
# ---------------------------------------------------------------------------
_MONITOR_INTERVAL_S: float = 5.0  # Health-check polling for crashed workers
_POLL_INTERVAL_S: float = 3.0  # Message-bus receive loop back-off
_ERROR_BACKOFF_S: float = 3.0  # Delay after recoverable errors
_EU_COST_PER_SECOND: float = 2.0  # Metabolic tax rate (EU / wall-clock second)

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

    def resize(self, new_size: int) -> None:
        """Resize the process pool dynamically."""
        if new_size == self.size:
            return

        _log.info("[Pool] Resizing pool from %d to %d", self.size, new_size)
        if new_size > self.size:
            # Scale up
            for i in range(self.size, new_size):
                self._spawn_worker(i)
        else:
            # Scale down
            for i in range(new_size, self.size):
                if i in self.processes:
                    p = self.processes.pop(i)
                    if p.is_alive():
                        logger.info("[Pool] Terminating process %d (PID: %d) due to scale-down", i, p.pid)
                        p.terminate()

        self.size = new_size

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
        alive_processes: list[tuple[int, multiprocessing.Process]] = []
        for i, p in self.processes.items():
            if p.is_alive():
                logger.info("[Pool] Terminating process %d (PID: %d)", i, p.pid)
                p.terminate()
                alive_processes.append((i, p))
        for _i, p in alive_processes:
            p.join(timeout=1)
        for i, p in alive_processes:
            if p.is_alive():
                logger.warning("[Pool] Killing unresponsive process %d (PID: %d)", i, p.pid)
                p.kill()
        self.processes.clear()


# ---------------------------------------------------------------------------
# Daemon-level singletons — populated by start_swarm_standby_workers()
# ---------------------------------------------------------------------------
_swarm_manager = None
_cli_workers: list = []
_process_pool: WorkerProcessPool | None = None


def _load_evolution_forge():
    module = sys.modules.get("organs.D_Genesis.organs.evolution_forge")
    if module is None:
        try:
            module = importlib.import_module("organs.D_Genesis.organs.evolution_forge")
        except ImportError:
            return None
    return getattr(module, "global_forge", None)


def _load_cli_avatar_worker_class():
    try:
        module = importlib.import_module("organs.D_Execution.organs.engine.cli_avatar_worker")
    except ImportError:
        module = sys.modules.get("organs.D_Execution.organs.engine.cli_avatar_worker")
        if module is None:
            return None
    return getattr(module, "CliAvatarWorker", None)


def get_lifecycle_manager():
    """Return the daemon-level ``SwarmLifecycleManager`` singleton, or ``None``."""
    return _swarm_manager


# ---------------------------------------------------------------------------
# Module-level worker function (must be picklable for multiprocessing)
# ---------------------------------------------------------------------------
_registry_singleton: CapabilityRegistry | None = None


def _set_registry_singleton(registry: CapabilityRegistry) -> None:
    """Set the global registry singleton for worker processes."""
    global _registry_singleton
    _registry_singleton = registry


def _run_passive_worker(worker_id: str, persona: str, capabilities: list[str]) -> None:
    """Run a passive worker that polls for tasks on the message bus.

    This function is defined at module level so it can be pickled for
    multiprocessing. It imports dependencies at runtime for subprocess context.
    """
    global _registry_singleton

    # Import dependencies needed in subprocess context
    from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (
        agent_ack,
        agent_receive,
        agent_send,
    )
    from nucleus.Z_Microkernel.organs.capability_registry import (
        AgentCard,
        CapabilityRegistry,
    )

    if _registry_singleton is None:
        # Fallback: create our own registry if singleton not set
        _registry_singleton = CapabilityRegistry()

    registry = _registry_singleton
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

    # Also register with SynapseRegistry for dynamic discovery
    # Initialize at function scope so worker loop can access them
    synapse_registry = None
    synapse_id = None

    try:
        from nucleus.Z_Microkernel.mesh.synapse.registry import get_synapse_registry
        from nucleus.Z_Spore.interfaces.synapse import AgentCard as SynapseAgentCard
        from nucleus.Z_Spore.interfaces.synapse import ISynapseWorker

        # Create a minimal ISynapseWorker adapter for this process worker
        class ProcessWorkerAdapter(ISynapseWorker):
            def __init__(self, wid, caps):
                self.worker_id = wid
                self._caps = caps

            def describe(self):
                return SynapseAgentCard(
                    capabilities=self._caps, cost_class="low", mode="passive", max_eu_budget=100.0
                )

            def accept(self, envelope):
                from nucleus.Z_Spore.interfaces.synapse import Receipt

                return Receipt(envelope_id=envelope.id)

            def heartbeat(self):
                return {"load": 0, "health": "healthy", "remaining_eu": 100.0}

        synapse_registry = get_synapse_registry()
        adapter = ProcessWorkerAdapter(worker_id, capabilities)
        synapse_id = synapse_registry.register(adapter)
        logger.info("[%s] (Swarm) Registered with SynapseRegistry: %s", worker_id, synapse_id)
    except ImportError as e:
        logger.debug("[%s] (Swarm) SynapseRegistry not available: %s", worker_id, e)
    except (RuntimeError, OSError) as e:
        logger.warning("[%s] (Swarm) Failed to register with SynapseRegistry: %s", worker_id, e)

    while True:
        try:
            # Update CapabilityRegistry heartbeat
            registry.heartbeat(worker_id, {"current_load": 0})

            # Update SynapseRegistry heartbeat to prevent timeout (60s)
            # This must be called periodically (<60s) to keep workers HEALTHY
            if synapse_registry is not None and synapse_id is not None:
                try:
                    synapse_registry.update_heartbeat(synapse_id)
                except (RuntimeError, OSError) as hb_exc:
                    logger.debug(
                        "[%s] Failed to update SynapseRegistry heartbeat: %s", worker_id, hb_exc
                    )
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
                global_forge = _load_evolution_forge()
                if global_forge is not None:
                    global_forge.evaluate_and_update_roster(
                        msg_id=msg["id"], source=worker_id, content=content_out, consumed_eu=eu_cost
                    )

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


# ---------------------------------------------------------------------------
# Real task executor — replaces former time.sleep work simulation (DEBT-002)
# ---------------------------------------------------------------------------


def _execute_swarm_task(worker_id: str, msg: dict) -> tuple[str, float]:
    """Execute a swarm task and return ``(result_content, elapsed_seconds)``.

    Attempts to dispatch via the ``RoleExecutionEngine`` when available.
    Falls back to an immediate explicit non-success status if engine import
    or initialisation fails (no artificial sleep). Wall-clock elapsed time is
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
        # Create a new session for each task (simple approach)
        session = engine.create_session(role_id=worker_id, eu_budget=100.0)

        result = engine.execute_task(
            session_id=session.session_id,
            task=summary,
            required_capabilities=["code.*", "task.*"],
            payload=msg.get("content", {}),
            eu_cost=2.0,
        )
        content_out = str(getattr(result, "output", result))
    except (ImportError, TypeError, AttributeError) as e:
        # Engine unavailable — return explicit non-success instead of synthetic success.
        logger.warning("[%s] RoleExecutionEngine import/init failed: %s", worker_id, e)
        content_out = (
            "NOT-EXECUTED: "
            f"worker={worker_id}; "
            f"summary={summary}; "
            "reason=RoleExecutionEngine import/init failed; "
            f"error={type(e).__name__}: {e}"
        )

    elapsed = time.monotonic() - start
    return content_out, elapsed


def _load_swarm_lifecycle_manager_class():
    try:
        module = importlib.import_module("organs.D_Execution.organs.swarm_lifecycle_manager")
    except ImportError:
        module = sys.modules.get("organs.D_Execution.organs.swarm_lifecycle_manager")
        if module is None:
            logger.debug("SwarmLifecycleManager unavailable (D-Execution not installed)")
            return None
    return getattr(module, "SwarmLifecycleManager", None)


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
            agent_ack,  # noqa: F401
            agent_receive,  # noqa: F401
            agent_send,  # noqa: F401
        )
        from nucleus.Z_Microkernel.organs.capability_registry import (
            AgentCard,  # noqa: F401
            CapabilityRegistry,
        )
    except ImportError as exc:
        logger.error("Failed to import swarm dependencies: %s", exc)
        return

    CliAvatarWorker = _load_cli_avatar_worker_class()
    if CliAvatarWorker is None:
        logger.warning("CliAvatarWorker unavailable (organs not installed)")

    registry = CapabilityRegistry()
    # Set the global registry singleton for worker processes to use
    _set_registry_singleton(registry)

    # ------------------------------------------------------------------
    # 1. API-driven workers (Now Process-based in Epoch Delta)
    # ------------------------------------------------------------------
    global _process_pool  # noqa: PLW0603

    _process_pool = WorkerProcessPool(size=8)

    _process_pool.start(
        target=_run_passive_worker,
        args=(
            "dynamic_worker",
            "B-OS General Worker",
            ["infra.any", "core.exec", "general.task.*"],
        ),
    )

    # Start the pool monitor in a background thread
    monitor_thread = threading.Thread(
        target=_process_pool.monitor,
        daemon=True,
        name="WorkerPoolMonitor",
    )
    monitor_thread.start()

    logger.info("⚡ [Epoch Delta] API workers upgraded to Multi-Process Pool (Size: 8).")


    # ------------------------------------------------------------------
    # 2. SwarmLifecycleManager singleton
    # ------------------------------------------------------------------
    swarm_manager_cls = _load_swarm_lifecycle_manager_class()
    if swarm_manager_cls is None:
        logger.warning("SwarmLifecycleManager unavailable")
    else:
        try:
            _swarm_manager = swarm_manager_cls()
            logger.info("🧬 SwarmLifecycleManager initialised and ready for on-demand hatching.")
        except (OSError, ValueError) as exc:
            logger.warning("SwarmLifecycleManager unavailable: %s", exc)

    # ------------------------------------------------------------------
    # 3. CLI-avatar workers — wrap real CLI tools as swarm workers
    # ------------------------------------------------------------------
    cli_workforce = [
        {
            "id": "claude-code-worker",
            "cmd": ["claude", "--dangerously-skip-permissions", "-p", "{TASK_PROMPT}"],
            "persona": "Claude Code CLI — code generation & analysis",
            "caps": ["code.generation.*", "code.review.*", "code.debug.*", "code.architecture.*"],
        },
        {
            "id": "codex-worker",
            "cmd": ["codex", "-p", "{TASK_PROMPT}"],
            "persona": "OpenAI Codex CLI — code generation & review",
            "caps": ["code.generation.*", "code.debug.*", "code.test.*"],
        },
        {
            "id": "opencode-worker",
            "cmd": ["opencode", "-m", "-p", "{TASK_PROMPT}"],
            "persona": "OpenCode CLI — code generation & debugging",
            "caps": ["code.generation.*", "code.debug.*"],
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


def stop_swarm_standby_workers() -> None:
    """Stop swarm standby workers and release daemon-level singleton state."""
    global _swarm_manager, _cli_workers, _process_pool  # noqa: PLW0603

    for worker in _cli_workers:
        try:
            worker.stop()
        except (AttributeError, RuntimeError, OSError, ValueError) as exc:
            logger.warning("Failed to stop CLI avatar worker %r: %s", worker, exc)
    _cli_workers = []

    if _process_pool is not None:
        try:
            _process_pool.stop()
        except (RuntimeError, OSError, ValueError) as exc:
            logger.warning("Failed to stop worker process pool cleanly: %s", exc)
        _process_pool = None

    if _swarm_manager is not None:
        stop_method = getattr(_swarm_manager, "stop", None)
        if callable(stop_method):
            try:
                stop_method()
            except (RuntimeError, OSError, ValueError) as exc:
                logger.warning("Failed to stop SwarmLifecycleManager cleanly: %s", exc)
        _swarm_manager = None

def resize_worker_pool(new_size: int) -> None:
    """Resize the global worker process pool."""
    global _process_pool
    if _process_pool is not None:
        _process_pool.resize(new_size)
