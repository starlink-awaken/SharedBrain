"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for main.py'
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

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

import yaml

DAEMON_URL = os.environ.get("BOS_DAEMON_URL", "http://127.0.0.1:7420")
SESSION_FILE = os.path.join(os.getcwd(), ".bos_session")

# Inject project root for local tool imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, "nucleus"))
sys.path.insert(0, os.path.join(project_root, "organs", "D-Execution", "organs"))


def _get_bridge():
    """Lazily load the bridge to avoid slowing down other CLI commands if not needed."""
    try:
        import importlib

        bridge = importlib.import_module("Z-Microkernel.organs.bos_agent_router_bridge")
        return bridge
    except Exception as e:
        print(f"Error loading Swarm messaging bridge: {e}", file=sys.stderr)
        sys.exit(1)


def _get_registry():
    try:
        import importlib

        registry_mod = importlib.import_module("Z-Microkernel.organs.capability_registry")
        return registry_mod.CapabilityRegistry()
    except Exception as e:
        print(f"Error loading Capability Registry: {e}", file=sys.stderr)
        sys.exit(1)


def _get_orchestrator():
    try:
        import os
        import sys

        sys.path.insert(0, os.path.join(project_root, "nucleus", "Z-Microkernel", "organs"))
        from agent_orchestrator import ArterialOrchestrator

        return ArterialOrchestrator()
    except Exception as e:
        print(f"Error loading Agent Orchestrator: {e}", file=sys.stderr)
        sys.exit(1)


# --- Original Commands ---


# --- Possession Commands ---


def possess_role(soul_path):
    """Load a soul file and create a session in the daemon."""
    try:
        with open(soul_path) as f:
            soul_data = yaml.safe_load(f)
    except Exception as e:
        print(f"❌ Failed to read soul file: {e}", file=sys.stderr)
        return

    data = json.dumps({"soul_data": soul_data}).encode("utf-8")
    req = urllib.request.Request(
        f"{DAEMON_URL}/bos/session/create",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode())
            if result.get("status") == "success":
                session_id = result.get("session_id")
                role_id = soul_data.get("identity", {}).get("role_id", "unknown")

                # Save local session context
                with open(SESSION_FILE, "w") as f:
                    json.dump({"session_id": session_id, "role_id": role_id}, f)

                print(f"🎭 [Possession] Successfully possessed role: {role_id}")
                print(f"🔑 Session ID: {session_id}")
            else:
                print(f"❌ Daemon error: {result.get('message')}", file=sys.stderr)
    except Exception as e:
        print(f"❌ Failed to connect to daemon: {e}", file=sys.stderr)


def get_status():
    req = urllib.request.Request(f"{DAEMON_URL}/status", method="GET")
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            print(json.dumps(data, indent=2))
    except urllib.error.HTTPError as e:
        print(f"Error from daemon: {e.code} {e.reason}", file=sys.stderr)
    except urllib.error.URLError as e:
        print(f"Failed to connect to daemon: {e}", file=sys.stderr)


def make_call(uri, payload_str):
    payload = {}
    if payload_str:
        payload = json.loads(payload_str)

    data = json.dumps({"uri": uri, "payload": payload}).encode("utf-8")
    req = urllib.request.Request(
        f"{DAEMON_URL}/call", data=data, headers={"Content-Type": "application/json"}, method="POST"
    )

    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode())
            print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)


# --- Swarm Commands ---


def swarm_discover(role_id):
    bridge = _get_bridge()
    registry = _get_registry()

    bridge.register_node(role_id, "CLI-Avatar", node_type="active")
    bridge.heartbeat(role_id)

    agents = registry.list_agents(state="ONLINE")

    print("\n=== 🌐 B-OS Swarm Status ===")
    if not agents:
        print("No passive workers are currently online.")
    else:
        print(f"Found {len(agents)} active nodes in the Swarm:")
        for a in agents:
            print(
                f" - [{a['instance_id']}] Persona: {a['persona']} | Capabilities: {a['capabilities']}"
            )


def swarm_vision(role_id, vision_text):
    bridge = _get_bridge()
    orchestrator = _get_orchestrator()

    bridge.register_node(role_id, "CLI-Avatar", node_type="active")
    bridge.heartbeat(role_id)

    vision_id = orchestrator.receive_vision(vision_text)
    orchestrator.decompose_vision(vision_id)
    orchestrator.dispatch_tasks(vision_id)

    print(f"\n✅ Vision [{vision_id}] accepted and decomposed.")
    print("Tasks have been dispatched to the Swarm based on capabilities.")


def swarm_inbox(role_id):
    bridge = _get_bridge()

    bridge.register_node(role_id, "CLI-Avatar", node_type="active")
    bridge.heartbeat(role_id)

    replies = bridge.agent_receive(target=role_id)

    print(f"\n=== 📬 Inbox for {role_id} ===")
    if not replies:
        print("Inbox is empty. No new results from the Swarm.")
        return

    for r in replies:
        print(f"\nFrom: {r['source']}")
        print(f"Summary: {r['summary']}")
        print(f"Content: {r['content']}")
        bridge.agent_ack(r["id"])


def _get_lifecycle_manager():
    """Get SwarmLifecycleManager from the running daemon via HTTP."""
    # Since manager runs in daemon, we use the BOS-URI call interface
    return None  # CLI talks to daemon via HTTP, not direct import


def swarm_spawn(capability: str, eu_budget: float, task_prompt: str):
    """Spawn a worker via daemon BOS-URI call."""
    data = json.dumps(
        {
            "uri": "bos://execution/swarm/spawn",
            "payload": {
                "capability": capability,
                "eu_budget": eu_budget,
                "task_prompt": task_prompt,
            },
        }
    ).encode()
    req = urllib.request.Request(
        f"{DAEMON_URL}/call", data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode())
            worker_id = result.get("result", {}).get("worker_id", "unknown")
            print(f"✅ Spawned worker: {worker_id}")
            print(json.dumps(result, indent=2))
    except Exception:
        # Fallback: try direct SwarmLifecycleManager import
        try:
            sys.path.insert(0, os.path.join(project_root, "organs", "D-Execution", "organs"))
            from swarm_lifecycle_manager import SwarmLifecycleManager

            mgr = SwarmLifecycleManager()
            handle = mgr.spawn(capability, eu_budget=eu_budget, task_prompt=task_prompt)
            print(f"✅ Spawned worker: {handle.worker_id} (pid={handle.pid})")
            print(f"   Spore: {handle.spore_id} | EU Budget: {handle.eu_budget}")
            mgr.shutdown()
        except Exception as e2:
            print(f"Error spawning worker: {e2}", file=sys.stderr)


def swarm_radar():
    """Show all active workers and their metabolic status."""
    try:
        sys.path.insert(0, os.path.join(project_root, "organs", "D-Execution", "organs"))
        from swarm_lifecycle_manager import SwarmLifecycleManager

        mgr = SwarmLifecycleManager()
        handles = mgr.list_active()
        print("\n=== 🌐 B-OS Swarm Radar ===")
        if not handles:
            print("No active workers.")
        else:
            for h in handles:
                eu_pct = (1 - h.eu_consumed / h.eu_budget) * 100 if h.eu_budget > 0 else 0
                print(f" 🔵 {h.worker_id}")
                print(f"    Spore: {h.spore_id} | PID: {h.pid} | State: {h.state.value}")
                print(f"    EU: {h.eu_consumed:.0f}/{h.eu_budget:.0f} ({eu_pct:.0f}% remaining)")
                print(f"    Caps: {', '.join(h.capabilities)}")
        mgr.shutdown()
    except Exception as e:
        print(f"Error reading swarm state: {e}", file=sys.stderr)


def swarm_reap(worker_id: str):
    """Force-reap a worker by ID."""
    try:
        sys.path.insert(0, os.path.join(project_root, "organs", "D-Execution", "organs"))
        from swarm_lifecycle_manager import SwarmLifecycleManager

        mgr = SwarmLifecycleManager()
        bundle = mgr.reap_by_id(worker_id, reason="manual_reap_cli")
        print(f"✅ Reaped worker: {worker_id}")
        print(f"   Tasks: {bundle.total_tasks} total, {bundle.successful_tasks} successful")
        print(f"   EU consumed: {bundle.total_eu_consumed:.1f}")
        print(f"   Nectar earned: {bundle.nectar_earned:.1f}")
        mgr.shutdown()
    except Exception as e:
        print(f"Error reaping worker '{worker_id}': {e}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="B-OS CLI Client")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # status
    subparsers.add_parser("status", help="Get OS health status")

    # possess
    possess_parser = subparsers.add_parser("possess", help="Possess a role by loading a soul file")
    possess_parser.add_argument("soul_path", help="Path to the soul.yaml file")

    # call
    call_parser = subparsers.add_parser("call", help="Make a call to a URI")
    call_parser.add_argument("uri", help="The URI to call (e.g., bos://...)")
    call_parser.add_argument("--payload", help="JSON payload string")

    # start
    subparsers.add_parser("start", help="Show instructions to start the daemon")

    # swarm
    swarm_parser = subparsers.add_parser("swarm", help="Interact with the B-OS Swarm")
    swarm_subparsers = swarm_parser.add_subparsers(dest="swarm_cmd", required=True)

    swarm_discover_cmd = swarm_subparsers.add_parser("discover", help="Discover online Swarm nodes")
    swarm_discover_cmd.add_argument(
        "--role", default="Avatar-CLI", help="Your active Avatar Role ID"
    )

    swarm_vision_cmd = swarm_subparsers.add_parser("vision", help="Dispatch a Vision to the Swarm")
    swarm_vision_cmd.add_argument("text", help="The vision/task description")
    swarm_vision_cmd.add_argument(
        "--role",
        default="Avatar-CLI",
        help="Your active Avatar Role ID (for Orchestrator it expects 'Orchestrator' as return addr currently)",
    )

    swarm_inbox_cmd = swarm_subparsers.add_parser(
        "inbox", help="Check your messages from the Swarm"
    )
    swarm_inbox_cmd.add_argument(
        "--role", default="Orchestrator", help="Your active Avatar Role ID"
    )

    # spawn
    swarm_spawn_cmd = swarm_subparsers.add_parser("spawn", help="Spawn an on-demand worker")
    swarm_spawn_cmd.add_argument(
        "capability", help="Required capability (e.g. code.generation.python)"
    )
    swarm_spawn_cmd.add_argument("--budget", type=float, default=1000.0, help="EU budget")
    swarm_spawn_cmd.add_argument("--task", default="", help="Task prompt for the worker")

    # radar
    swarm_subparsers.add_parser("radar", help="Show active workers and EU status")

    # reap
    swarm_reap_cmd = swarm_subparsers.add_parser("reap", help="Force-reap a worker by ID")
    swarm_reap_cmd.add_argument("worker_id", help="Worker ID to reap")

    args = parser.parse_args()

    if args.command == "status":
        get_status()
    elif args.command == "possess":
        possess_role(args.soul_path)
    elif args.command == "call":
        make_call(args.uri, args.payload)
    elif args.command == "start":
        print("Please start the daemon with `python3 bin/bos_daemon/main.py`")
    elif args.command == "swarm":
        if args.swarm_cmd == "discover":
            swarm_discover(args.role)
        elif args.swarm_cmd == "vision":
            # Override role for vision specifically since AgentOrchestrator hardcodes "Orchestrator" as the source
            swarm_vision("Orchestrator", args.text)
        elif args.swarm_cmd == "inbox":
            swarm_inbox(args.role)
        elif args.swarm_cmd == "spawn":
            swarm_spawn(args.capability, args.budget, args.task)
        elif args.swarm_cmd == "radar":
            swarm_radar()
        elif args.swarm_cmd == "reap":
            swarm_reap(args.worker_id)


if __name__ == "__main__":
    main()
