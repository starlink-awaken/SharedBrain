#!/usr/bin/env python3
"""
B-OS Unified Shell Interface (bos-shell)
Provides a unified entry point for all B-OS subsystems:
Daemon management, Swarm orchestration, and MCP server exposure.
"""
import argparse
import sys
import os
import subprocess
import time
import urllib.request
import urllib.error
import json
import cmd

# Set up paths
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'nucleus'))
sys.path.insert(0, os.path.join(project_root, 'organs', 'D-Execution', 'organs'))

DAEMON_URL = os.environ.get("BOS_DAEMON_URL", "http://127.0.0.1:7420")

# --- Lazy Loaders for Swarm/MCP to prevent slow startup ---
def _get_registry():
    import importlib
    registry_mod = importlib.import_module("Z-Microkernel.organs.capability_registry")
    return registry_mod.CapabilityRegistry()

def _get_bridge():
    import importlib
    return importlib.import_module("Z-Microkernel.organs.bos_agent_router_bridge")

def _get_orchestrator():
    from agent_orchestrator import ArterialOrchestrator
    return ArterialOrchestrator()

# --- Command Implementations ---

def cmd_daemon_start():
    print("Starting B-OS Daemon in the background...")
    daemon_path = os.path.join(project_root, "bin", "bos_daemon", "main.py")
    log_path = os.path.join(project_root, "daemon.log")
    
    with open(log_path, 'w') as f:
        process = subprocess.Popen([sys.executable, daemon_path], stdout=f, stderr=subprocess.STDOUT)
    
    print(f"Daemon started with PID {process.pid}. Logs at {log_path}")
    print("Wait a few seconds for initialization...")

def cmd_daemon_status():
    req = urllib.request.Request(f"{DAEMON_URL}/status", method="GET")
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            print(json.dumps(data, indent=2))
    except Exception as e:
        print(f"Daemon is NOT reachable. (Error: {e})")

def cmd_mcp_run():
    print("Starting B-OS MCP Server Interface (stdio)...")
    mcp_path = os.path.join(project_root, "organs", "D-Microkernel", "organs", "mcp_server", "server.py")
    if os.path.exists(mcp_path):
        os.system(f"{sys.executable} {mcp_path}")
    else:
        print("MCP Server module not found at expected path.")

def cmd_swarm_discover():
    registry = _get_registry()
    agents = registry.list_agents(state="ONLINE")
    print("\n=== 🌐 B-OS Swarm Radar ===")
    if not agents:
        print("No Swarm nodes are currently online.")
    else:
        print(f"Found {len(agents)} active node(s):")
        for a in agents:
            print(f" - [{a['instance_id']}] Persona: {a['persona']} | Capabilities: {a['capabilities']}")

def cmd_swarm_vision(vision_text, role_id="Avatar-CLI"):
    print(f"\n[Master: {role_id}] Dispatching Vision: '{vision_text}'")
    orchestrator = _get_orchestrator()
    vision_id = orchestrator.receive_vision(vision_text)
    orchestrator.decompose_vision(vision_id)
    orchestrator.dispatch_tasks(vision_id)
    print(f"✅ Vision [{vision_id}] accepted. Tasks injected into Swarm workflow.")

def cmd_swarm_inbox(role_id="Orchestrator"):
    bridge = _get_bridge()
    replies = bridge.agent_receive(target=role_id)
    print(f"\n=== 📬 Inbox for {role_id} ===")
    if not replies:
        print("Inbox is empty.")
        return
    for r in replies:
        print(f"\nFrom: {r['source']} | Task: {r['summary']}")
        print(f"Content: {r['content']}")
        bridge.agent_ack(r['id'])

# --- Interactive Shell ---

class BosShell(cmd.Cmd):
    intro = "\nWelcome to the B-OS (SharedBrain) Unified Shell. Type help or ? to list commands.\n"
    prompt = '(bos) '

    def do_status(self, arg):
        """Check daemon status: status"""
        cmd_daemon_status()
        
    def do_start(self, arg):
        """Start the background daemon: start"""
        cmd_daemon_start()

    def do_radar(self, arg):
        """Scan for online swarm workers: radar"""
        try:
            cmd_swarm_discover()
        except Exception as e:
            print(f"Error connecting to registry: {e}")

    def do_vision(self, arg):
        """Send a macro-task to the swarm: vision <description>"""
        if not arg:
            print("Error: Please provide a vision description.")
            return
        try:
            cmd_swarm_vision(arg)
        except Exception as e:
            print(f"Error dispatching vision: {e}")

    def do_inbox(self, arg):
        """Check results from the swarm: inbox"""
        try:
            cmd_swarm_inbox()
        except Exception as e:
            print(f"Error reading inbox: {e}")

    def do_exit(self, arg):
        """Exit the shell"""
        print("Disconnecting from B-OS...")
        return True

    def do_EOF(self, arg):
        return True

# --- Main Entry Point ---

def main():
    parser = argparse.ArgumentParser(description="B-OS Unified Command Line Interface")
    subparsers = parser.add_subparsers(dest="command", help="Sub-commands")

    # Interactive mode
    subparsers.add_parser("shell", help="Enter interactive REPL shell")

    # Daemon commands
    daemon_parser = subparsers.add_parser("daemon", help="Manage background daemon")
    daemon_parser.add_argument("action", choices=["start", "status"])

    # MCP commands
    mcp_parser = subparsers.add_parser("mcp", help="Manage MCP Server")
    mcp_parser.add_argument("action", choices=["run"])

    # Swarm commands
    swarm_parser = subparsers.add_parser("swarm", help="Swarm orchestration")
    swarm_sub = swarm_parser.add_subparsers(dest="swarm_cmd", required=True)
    swarm_sub.add_parser("discover")
    swarm_sub.add_parser("inbox")
    
    vision_parser = swarm_sub.add_parser("vision")
    vision_parser.add_argument("text", help="The vision text")

    args = parser.parse_args()

    # No arguments = interactive shell
    if len(sys.argv) == 1 or args.command == "shell":
        BosShell().cmdloop()
        return

    if args.command == "daemon":
        if args.action == "start": cmd_daemon_start()
        elif args.action == "status": cmd_daemon_status()
        
    elif args.command == "mcp":
        if args.action == "run": cmd_mcp_run()
        
    elif args.command == "swarm":
        if args.swarm_cmd == "discover": cmd_swarm_discover()
        elif args.swarm_cmd == "inbox": cmd_swarm_inbox()
        elif args.swarm_cmd == "vision": cmd_swarm_vision(args.text)

if __name__ == "__main__":
    main()
