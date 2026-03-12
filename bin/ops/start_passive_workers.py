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
from __future__ import annotations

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

# Setup paths
BOS_ROOT = os.getcwd()
sys.path.append(os.path.join(BOS_ROOT, "nucleus"))
sys.path.append(os.path.join(BOS_ROOT, "organs"))
sys.path.append(os.path.join(BOS_ROOT, "nucleus/Z-Microkernel/organs"))

# Force DB paths to local to avoid SMB I/O errors with WAL mode
# Use absolute paths to avoid os.makedirs("") error
os.environ["BOS_REGISTRY_DB"] = os.path.join(BOS_ROOT, "registry.db")
os.environ["BOS_MESSAGES_DB"] = os.path.join(BOS_ROOT, "messages.db")

import click
from bos_agent_router_bridge import register_node
from capability_registry import AgentCard, CapabilityRegistry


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
    click.echo("Initializing Passive Workers Daemon with CapabilityRegistry...")
    # Clean DBs for clean demo
    db_path = os.environ["BOS_MESSAGES_DB"]
    reg_path = os.environ["BOS_REGISTRY_DB"]
    if os.path.exists(reg_path):
        os.remove(reg_path)
    if os.path.exists(db_path):
        os.remove(db_path)

    # Init schemas
    try:
        from Z_Microkernel.organs.bos_agent_router_bridge import _ensure_db as ensure_db_func

        ensure_db_func()
    except ImportError:
        try:
            import os
            import sys

            sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
            from bos_agent_router_bridge import _ensure_db as ensure_db_func

            ensure_db_func()
        except Exception:  # noqa: BLE001
            pass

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
