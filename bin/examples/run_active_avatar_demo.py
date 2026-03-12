#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for run_active_avatar_demo.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================

"""
Active Avatar Session - End-to-End Symphony Orchestration

This script acts as the Active Avatar (Sisyphus via OpenCode).
Instead of manually routing tasks, it uses the actual `AgentOrchestrator`
from D-Execution, which relies on `CapabilityRegistry` to find our passive
workers and sends messages over the `bos-agent-router` (SQLite bus).
"""

import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(project_root, "nucleus"))

# Important: Setup paths to load D-Execution correctly
sys.path.insert(0, os.path.join(project_root, "organs", "D-Execution", "organs"))

try:
    import importlib

    bridge = importlib.import_module("Z-Microkernel.organs.bos_agent_router_bridge")
    registry_mod = importlib.import_module("Z-Microkernel.organs.capability_registry")
    from agent_orchestrator import ArterialOrchestrator
except Exception as e:  # noqa: BLE001
    print(f"Failed to load dependencies: {e}")
    sys.exit(1)


def main():
    print("=" * 50)
    print("Avatar (Sisyphus) Session Started - Direct Orchestrator Access")
    print("=" * 50)

    avatar_id = "Orchestrator"  # Sisyphus runs the Orchestrator

    # Check online agents in the Registry
    registry = registry_mod.CapabilityRegistry()
    agents = registry.list_agents(state="ONLINE")

    print(f"[{avatar_id}] Scanning CapabilityRegistry for online nodes...")
    if not agents:
        print("Warning: No agents found in registry. Did you run bin/start_passive_workers.py?")
        return

    for a in agents:
        print(
            f" - Node: {a['instance_id']} | Persona: {a['persona']} | Capabilities: {a['capabilities']}"
        )

    print(f"\n[{avatar_id}] Initializing AgentOrchestrator...")
    orchestrator = ArterialOrchestrator()

    vision_text = "Perform a full system audit and restructure the data models."
    print(f"\n[{avatar_id}] Submitting Vision: '{vision_text}'")

    # 1. Receive & Decompose
    vision_id = orchestrator.receive_vision(vision_text)
    orchestrator.decompose_vision(vision_id)

    # 2. Dispatch via Message Bus
    print(f"\n[{avatar_id}] Dispatching tasks based on capabilities...")
    orchestrator.dispatch_tasks(vision_id)

    # 3. Wait for Responses
    print(f"\n[{avatar_id}] Waiting for swarm to execute tasks...")
    max_retries = 15
    for _i in range(max_retries):
        replies = bridge.agent_receive(target=avatar_id)
        if replies:
            for r in replies:
                print(f"\n[{avatar_id}] Result received from {r['source']}:")
                print(f"   Summary: {r['summary']}")
                print(f"   Content: {r['content']}")
                bridge.agent_ack(r["id"])
        print(".", end="", flush=True)
        time.sleep(2)

    print(f"\n[{avatar_id}] Session complete. Workflow finished.")


if __name__ == "__main__":
    main()
