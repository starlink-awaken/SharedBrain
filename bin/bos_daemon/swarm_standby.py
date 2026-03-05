"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for swarm_standby.py'
Tags:
- auto-metadata
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================

import logging
import os
import sys
import threading
import time

logger = logging.getLogger("bos_daemon.swarm")

# Daemon-level SwarmLifecycleManager singleton
_swarm_manager = None
_cli_workers = []


def get_lifecycle_manager():
    """Return the daemon-level SwarmLifecycleManager singleton."""
    return _swarm_manager


def start_swarm_standby_workers():
    """
    启动并挂起默认的群体被动 Worker (Passive Workers)。
    这包括普通的基于 API 轮询的 Worker，以及包装外部 CLI 的 CliAvatarWorker。
    """
    global _swarm_manager, _cli_workers
    try:
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        sys.path.insert(0, os.path.join(project_root, "nucleus"))
        sys.path.insert(0, os.path.join(project_root, "organs", "D-Execution", "organs"))

        from bos_agent_router_bridge import agent_ack, agent_receive, agent_send
        from capability_registry import AgentCard, CapabilityRegistry
        from engine.cli_avatar_worker import CliAvatarWorker
    except ImportError as e:
        logger.error(f"Failed to import Swarm dependencies: {e}")
        return

    registry = CapabilityRegistry()

    def _run_passive_worker(worker_id: str, persona: str, capabilities: list[str]):
        logger.info(f"[{worker_id}] (Swarm) API Worker online as persona: {persona}")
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
                        f"[{worker_id}] Received Task from {msg['source']}: {msg['summary']}"
                    )
                    time.sleep(1)  # Simulate execution
                    agent_ack(msg["id"])
                    agent_send(
                        source=worker_id,
                        target=msg["source"],
                        phase=msg["phase"],
                        summary=f"Result: {msg['summary']}",
                        content=f"{worker_id} successfully executed the task.",
                    )
                    logger.info(f"[{worker_id}] Replied to {msg['source']}.")
                time.sleep(3)
            except Exception as e:
                logger.error(f"[{worker_id}] Error in standby loop: {e}")
                time.sleep(3)

    # 1. Start the standard API-driven passive workers
    api_workforce = [
        {
            "id": "builtin_architect",
            "persona": "B-OS Architect",
            "caps": ["infra.scan", "architecture.design"],
        }
    ]
    for w in api_workforce:
        t = threading.Thread(
            target=_run_passive_worker,
            args=(w["id"], w["persona"], w["caps"]),
            daemon=True,
            name=f"SwarmThread-{w['id']}",
        )
        t.start()

    # NEW: Initialize SwarmLifecycleManager as daemon-level singleton
    try:
        from organs.D_Execution.organs.swarm_lifecycle_manager import SwarmLifecycleManager

        _swarm_manager = SwarmLifecycleManager()
        logger.info("🧬 SwarmLifecycleManager initialized and ready for on-demand hatching.")
    except Exception as e:
        logger.warning(f"SwarmLifecycleManager unavailable: {e}")

    # 2. Start the CLI-Avatar (Process-Possessed) Workers
    # For demonstration in the OS, we wrap a safe read-only CLI or echo.
    cli_workforce = [
        {
            "id": "external_coder_cli",
            "cmd": ["echo", "[CLI Avatar Output] Action:"],
            "persona": "External CLI Coder",
            "caps": ["code.write", "code.refinement"],
        }
    ]

    # Store references to avoid garbage collection (global declared at top of function)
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
        logger.info(f"[{cw['id']}] (Swarm) CLI Avatar Worker online as persona: {cw['persona']}")

    logger.info("🌟 Swarm Standby Workforce successfully initialized (Hybrid Mode).")
