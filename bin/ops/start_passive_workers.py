#!/usr/bin/env python3

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================

"""
Standby Daemon for Passive Workers in B-OS Swarm Mode

Registers workers in the CapabilityRegistry (Z-Microkernel) and
listens for tasks on the bos_agent_router_bridge (Message Bus).
"""

import os
import sys
import threading
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(project_root, "nucleus"))

try:
    from Z_Microkernel.organs.bos_agent_router_bridge import agent_ack, agent_receive, agent_send
    from Z_Microkernel.organs.capability_registry import AgentCard, CapabilityRegistry
except ImportError:
    import importlib

    bridge = importlib.import_module("Z-Microkernel.organs.bos_agent_router_bridge")
    registry_mod = importlib.import_module("Z-Microkernel.organs.capability_registry")
    agent_send = bridge.agent_send
    agent_receive = bridge.agent_receive
    agent_ack = bridge.agent_ack
    CapabilityRegistry = registry_mod.CapabilityRegistry
    AgentCard = registry_mod.AgentCard

registry = CapabilityRegistry()


def run_passive_worker(worker_id, persona, capabilities):
    print(f"[{worker_id}] Starting passive worker loop as persona: {persona}")

    # 1. Register in CapabilityRegistry
    card = AgentCard(
        agent_id=worker_id,
        agent_instance_id=worker_id,  # force ID for deterministic routing
        persona=persona,
        capabilities=capabilities,
        max_concurrency=5,
        endpoint="sqlite_bus",
    )
    registry.register(card)

    while True:
        try:
            # 2. Heartbeat to CapabilityRegistry
            registry.heartbeat(worker_id, {"current_load": 0})

            # 3. Check inbox on the Message Bus
            messages = agent_receive(target=worker_id)
            for msg in messages:
                print(f"[{worker_id}] Received Task from {msg['source']}: {msg['summary']}")
                time.sleep(1)  # Simulate execution

                # Acknowledge receipt
                agent_ack(msg["id"])

                # Reply
                agent_send(
                    source=worker_id,
                    target=msg["source"],
                    phase=msg["phase"],
                    summary=f"Result: {msg['summary']}",
                    content=f"{worker_id} successfully executed the task.",
                )
                print(f"[{worker_id}] Replied to {msg['source']}.")

            time.sleep(2)
        except Exception as e:
            print(f"[{worker_id}] Error: {e}")
            time.sleep(2)


if __name__ == "__main__":
    print("Initializing Passive Workers Daemon with CapabilityRegistry...")
    # Clean DBs for clean demo
    db_path = os.environ.get("BOS_MESSAGES_DB", os.path.expanduser("~/.bos-mcp/messages.db"))
    if os.path.exists(db_path):
        os.remove(db_path)
    reg_path = os.environ.get("BOS_REGISTRY_DB", registry.db_path)
    if os.path.exists(reg_path):
        os.remove(reg_path)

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
        except Exception:
            pass

    registry.initialize()
    if os.path.exists(db_path):
        os.remove(db_path)
    if os.path.exists(registry.db_path):
        os.remove(registry.db_path)

    # Init schemas
    try:
        from Z_Microkernel.organs.bos_agent_router_bridge import _ensure_db as ensure_db_func

        ensure_db_func()
    except ImportError:
        try:
            import os, sys

            sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
            from bos_agent_router_bridge import _ensure_db as ensure_db_func

            ensure_db_func()
        except Exception:
            pass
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
        except Exception:
            pass
    bridge._ensure_db()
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

    print("All passive workers registered and polling. Press Ctrl+C to exit.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down passive workers.")
        sys.exit(0)
