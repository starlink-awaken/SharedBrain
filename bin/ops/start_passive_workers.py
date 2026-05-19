from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.4
Owner: '@Sisyphus'
Layer: L3
Summary: "Start passive workers for Swarm Mode demo with local DBs and DELETE journal mode"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


if __name__ == "__main__" and __package__ is None:
    import runpy as _runpy

    from bootstrap import ensure_project_root_on_sys_path as _ensure_project_root_on_sys_path

    _ensure_project_root_on_sys_path()
    _runpy.run_module("bin.ops.start_passive_workers", run_name="__main__", alter_sys=True)
    raise SystemExit(0)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Start Passive Workers ≡ Worker
# 内涵 ≝ {Start, Passive, Workers}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, StartPassiveWorkers)}
# 功能 ⊢ {Start_Passive, Passive_Workers, Workers_Init}
# =============================================================================
import os
import sys
import threading
import time

import click

from bin.ops.bootstrap import ensure_project_root_on_sys_path
from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (
    _ensure_db as ensure_bridge_db,
)
from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (
    register_node,
)
from nucleus.Z_Microkernel.organs.capability_registry import AgentCard, CapabilityRegistry
from nucleus.Z_Microkernel.organs.paths import ProjectPaths


def _configure_runtime_env() -> None:
    bos_root = str(ensure_project_root_on_sys_path())
    os.environ["BOS_ROOT"] = bos_root
    os.environ["BOS_REGISTRY_DB"] = str(ProjectPaths.get_core_db_path("registry.db"))
    os.environ["BOS_ROUTER_DB"] = str(ProjectPaths.get_core_db_path("messages.db"))


def run_passive_worker(instance_id, persona, capabilities):
    click.echo(f"[*] Starting passive worker: {instance_id} ({persona})")
    # Register in registry
    registry = CapabilityRegistry()
    card = AgentCard(
        agent_id=persona.lower(),
        agent_instance_id=instance_id,
        persona=persona,
        capabilities=capabilities,
    )
    registry.register(card)

    # Register in message bridge
    register_node(instance_id, persona, "active")

    click.echo(f"[+] Worker {instance_id} online and polling...")
    while True:
        # Heartbeat
        registry.heartbeat(instance_id, {"current_load": 0})
        time.sleep(2)


if __name__ == "__main__":
    _configure_runtime_env()
    click.echo("Initializing Passive Workers Daemon with CapabilityRegistry...")
    # Clean DBs for clean demo
    db_path = os.environ["BOS_ROUTER_DB"]
    reg_path = os.environ["BOS_REGISTRY_DB"]
    if os.path.exists(reg_path):
        os.remove(reg_path)
    if os.path.exists(db_path):
        os.remove(db_path)

    # Init schemas
    ensure_bridge_db()

    registry = CapabilityRegistry()
    registry.initialize()

    workforce = [
        {
            "id": "inst_architect_01",
            "persona": "Rhodes",
            "caps": ["infra.scan", "architecture.design"],
        },
        {"id": "inst_coder_01", "persona": "CodeSmith", "caps": ["code.refinement", "code.write"]},
    ]

    threads = []
    for w in workforce:
        t = threading.Thread(
            target=run_passive_worker, args=(w["id"], w["persona"], w["caps"]), daemon=True
        )
        t.start()
        threads.append(t)

    click.echo("All passive workers registered and polling. Press Ctrl+C to exit.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        click.echo("\nShutting down passive workers.")
        sys.exit(0)
