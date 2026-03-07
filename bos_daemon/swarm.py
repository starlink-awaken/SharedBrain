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

import logging
import os
import sys
import threading
import time
from pathlib import Path

logger = logging.getLogger("bos_daemon.swarm")

# ---------------------------------------------------------------------------
# Daemon-level singletons — populated by start_swarm_standby_workers()
# ---------------------------------------------------------------------------
_swarm_manager = None
_cli_workers: list = []

def get_lifecycle_manager():
    """Return the daemon-level ``SwarmLifecycleManager`` singleton, or ``None``."""
    return _swarm_manager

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

    _repo_root = Path(__file__).parent.parent
    nucleus_path = str(_repo_root / "nucleus")
    organs_path = str(_repo_root / "organs" / "D-Execution" / "organs")

    for extra in (nucleus_path, organs_path):
        if extra not in sys.path:
            sys.path.insert(0, extra)

    try:
        from bos_agent_router_bridge import agent_ack, agent_receive, agent_send
        from capability_registry import AgentCard, CapabilityRegistry
        from engine.cli_avatar_worker import CliAvatarWorker
    except ImportError as exc:
        logger.error("Failed to import swarm dependencies: %s", exc)
        return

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
                    time.sleep(1)  # simulate execution
                    agent_ack(msg["id"])
                    agent_send(
                        source=worker_id,
                        target=msg["source"],
                        phase=msg["phase"],
                        summary=f"Result: {msg['summary']}",
                        content=f"{worker_id} successfully executed the task.",
                    )
                    logger.info("[%s] Replied to %s.", worker_id, msg["source"])
                time.sleep(3)
            except Exception as exc:  # noqa: BLE001
                logger.error("[%s] Error in standby loop: %s", worker_id, exc)
                time.sleep(3)

    # ------------------------------------------------------------------
    # 1. API-driven passive workers
    # ------------------------------------------------------------------
    api_workforce = [
        {
            "id": "builtin_architect",
            "persona": "B-OS Architect",
            "caps": ["infra.scan", "architecture.design"],
        },
    ]
    for w in api_workforce:
        t = threading.Thread(
            target=_run_passive_worker,
            args=(w["id"], w["persona"], w["caps"]),
            daemon=True,
            name=f"SwarmThread-{w['id']}",
        )
        t.start()

    # ------------------------------------------------------------------
    # 2. SwarmLifecycleManager singleton
    # ------------------------------------------------------------------
    try:
        from organs.D_Execution.organs.swarm_lifecycle_manager import SwarmLifecycleManager

        _swarm_manager = SwarmLifecycleManager()
        logger.info("🧬 SwarmLifecycleManager initialised and ready for on-demand hatching.")
    except Exception as exc:  # noqa: BLE001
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
