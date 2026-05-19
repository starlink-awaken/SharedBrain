from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for mcp_avatar_swarm_tools.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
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
import os
import sys

import click

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# [PB-5] sys.path.insert(0, os.path.join(project_root, "nucleus"))
# [PB-5] sys.path.insert(0, os.path.join(project_root, "organs", "D-Execution", "organs"))

try:
    import importlib

    bridge = importlib.import_module("Z-Microkernel.organs.bos_agent_router_bridge")
    registry_mod = importlib.import_module("Z-Microkernel.organs.capability_registry")
    from agent_orchestrator import ArterialOrchestrator
except ImportError as e:
    click.echo(f"Error initializing tools: {e}")
    sys.exit(1)


def discover_swarm(role_id="Avatar-OpenCode"):
    """
    List all currently online Swarm nodes/workers.
    This registers the caller as an Active Avatar if not already registered.
    """
    bridge.register_node(role_id, "OpenCode-Avatar", node_type="active")
    bridge.heartbeat(role_id)

    registry = registry_mod.CapabilityRegistry()
    agents = registry.list_agents(state="ONLINE")

    output = []
    output.append("=== 🌐 B-OS Swarm Status ===")
    if not agents:
        output.append("No passive workers are currently online.")
    else:
        output.append(f"Found {len(agents)} active nodes in the Swarm:")
        for a in agents:
            output.append(
                f" - [{a['instance_id']}] Persona: {a['persona']} | Capabilities: {a['capabilities']}"
            )

    return "\n".join(output)


def execute_vision(vision_text: str, role_id="Avatar-OpenCode") -> str:
    """
    Submits a complex Vision to the AgentOrchestrator.
    The Orchestrator will decompose it and automatically route it to
    the appropriate online Swarm workers based on their capabilities.
    """
    bridge.register_node(role_id, "OpenCode-Avatar", node_type="active")
    bridge.heartbeat(role_id)

    orchestrator = ArterialOrchestrator()
    vision_id = orchestrator.receive_vision(vision_text)
    orchestrator.decompose_vision(vision_id)
    orchestrator.dispatch_tasks(vision_id)

    return (
        f"✅ Vision [{vision_id}] accepted and decomposed. Tasks have been dispatched to the Swarm."
    )


def check_inbox(role_id="Orchestrator") -> str:
    """
    Checks the SQLite message bus for any replies or completed
    tasks from the Swarm workers. Note: AgentOrchestrator tasks
    reply to 'Orchestrator' by default.
    """
    bridge.register_node(role_id, "OpenCode-Avatar", node_type="active")
    bridge.heartbeat(role_id)

    replies = bridge.agent_receive(target=role_id)

    if not replies:
        return "Inbox is empty. No new results from the Swarm."

    output = [f"=== 📬 Inbox for {role_id} ==="]
    for r in replies:
        output.append(f"\nMessage from: {r['source']}")
        output.append(f"Summary: {r['summary']}")
        output.append(f"Content: {r['content']}")
        # Mark as processed
        bridge.agent_ack(r["id"])

    return "\n".join(output)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Avatar Swarm Interface")
    parser.add_argument("command", choices=["discover", "vision", "inbox"])
    parser.add_argument("--text", help="Vision text to execute", default="")
    args = parser.parse_args()

    if args.command == "discover":
        click.echo(discover_swarm())
    elif args.command == "vision":
        if not args.text:
            click.echo("Error: --text is required for vision command.")
        else:
            click.echo(execute_vision(args.text))
    elif args.command == "inbox":
        click.echo(check_inbox())
