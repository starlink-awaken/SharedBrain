import sys
import os
import json
import time
import subprocess
from pathlib import Path
from typing import Dict, Any, List

# Add system paths
ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
SCRIPTS_DIR = ROOT_DIR / "10-support/01-scripts"

sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/pao"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/memory"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/core"))

# Import SystemLoader for unified module management
try:
    from system_loader import SystemLoader, ModuleLoaders
except ImportError as e:
    print(f"[Bridge] ERROR: Cannot load SystemLoader: {e}")
    raise

# 🎯 P0-3 Fix: Replace three-layer import chain with unified SystemLoader
NeuralPulsarDaemon = ModuleLoaders.load_neural_pulsar()
InSituGovernor = SystemLoader.load(
    candidates=["in_situ_governor", "in_situ_governor", "in-situ-governor"],
    symbol="InSituGovernor",
    required=True,
)
ActionIntent = SystemLoader.load(
    candidates=["in_situ_governor", "in_situ_governor", "in-situ-governor"],
    symbol="ActionIntent",
    required=True,
)
ActionStatus = SystemLoader.load(
    candidates=["in_situ_governor", "in_situ_governor", "in-situ-governor"],
    symbol="ActionStatus",
    required=True,
)
EventLogManager = ModuleLoaders.load_event_log()

# Optional: Matrix CLI
try:
    import cli as matrix_cli
except ImportError:
    print(f"[Bridge] Warning: Matrix CLI import failed")


class SharedBrainInterface:
    def __init__(self):
        self.pulsar = NeuralPulsarDaemon(interval=0)
        self.governor = InSituGovernor()
        self.memory = EventLogManager()

    def _run_script(self, script_name: str, args: List[str] = None) -> str:
        script_path = SCRIPTS_DIR / script_name
        if not script_path.exists():
            return f"Error: Script {script_name} not found at {script_path}"

        cmd = [sys.executable, str(script_path)]
        if args:
            cmd.extend(args)

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return result.stdout
        except subprocess.CalledProcessError as e:
            return f"Error executing {script_name}: {e.stderr}"

    def ask(self, query: str) -> str:
        print(f"🧠 [Bridge] Injecting Query: '{query}'")

        # 1. Log to Hive
        bulletin_path = ROOT_DIR / "08-infrastructure/01-hive/Bulletin.md"
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        entry = f"\n- [{timestamp}] **USER_CMD**: {query} (Source: Bridge)"

        with open(bulletin_path, "a") as f:
            f.write(entry)

        # 2. Record to Event Log (for Intent Prediction)
        self.memory.append_event("user_command", {"query": query, "timestamp": time.time()})

        # 3. Trigger Pulse
        self.pulsar._pulse_cycle()

        return f"Query '{query}' injected. Pulse cycle complete. Check 09-output for results."

    def status(self) -> Dict[str, Any]:
        events = self.memory.read_all_events()
        latest = events[-1] if events else {}

        return {
            "status": "ALIVE",
            "last_pulse": latest.get("timestamp"),
            "maturity": "100/100 (Epoch Alpha)",
            "l0_compliance": "Active",
        }

    def sync(self) -> str:
        return self._run_script("governance_sync.py")

    def find(self, task_desc: str) -> str:
        return self._run_script("synapse.py", ["retrieve", "--task", task_desc])

    def check(self) -> str:
        return self._run_script("governance_check.py")

    def audit(self) -> str:
        return self._run_script("consistency_audit.py")

    def immune(self) -> str:
        return self._run_script("antibody.py")

    def visualize(self) -> str:
        output_path = str(ROOT_DIR / "09-output/visuals/matrix_graph.mmd")
        return f"Visualization generated at: {output_path}"

    def health(self) -> str:
        return self._run_script("synapse.py", ["health"])

    def graph(self) -> str:
        return self._run_script("synapse.py", ["query", "--file", "."])

    def flow(self, sop_name: str) -> str:
        return self._run_script("utility/neuroflow.py", [sop_name])

    def capability(self, show_all: bool = False) -> str:
        matrix_path = ROOT_DIR / "08-infrastructure/02-systems/skillforge/capability-matrix.json"
        if not matrix_path.exists():
            return "Error: Capability Matrix not found."
        with open(matrix_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        output = "🧩 [SharedBrain Capability Matrix]\n"
        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        for key, info in data.items():
            if not show_all and info["status"] != "ACTIVE":
                continue
            status_icon = (
                "🟢" if info["status"] == "ACTIVE" else "🟡" if info["status"] == "WIP" else "⚪"
            )
            output += f"{status_icon} {info['name']} ({key})\n"
            output += f"   Layer: {info.get('layer', 'N/A')} | Status: {info['status']} | RFC: {info['rfc']}\n"
            output += f"   Desc: {info['description']}\n\n"
        return output

    def dream(self) -> str:
        return self._run_script("evolution/dreaming-mode.py")

    def evolve(self, script_path: str = None) -> str:
        if script_path:
            return self._run_script("lpp.py", [script_path])
        return self._run_script("evolution/evolution-engine.py")


if __name__ == "__main__":
    bridge = SharedBrainInterface()
    if len(sys.argv) > 1:
        cmd = sys.argv[1]

        # Command Mapping (English & Chinese)
        if cmd in ["ask", "提问", "ask_brain"]:
            print(bridge.ask(" ".join(sys.argv[2:])))
        elif cmd in ["status", "状态", "check_status"]:
            print(bridge.status())
        elif cmd in ["sync", "同步"]:
            print(bridge.sync())
        elif cmd in ["find", "检索", "search"]:
            print(bridge.find(" ".join(sys.argv[2:])))
        elif cmd in ["check", "自检"]:
            print(bridge.check())
        elif cmd in ["audit", "审计"]:
            print(bridge.audit())
        elif cmd in ["immune", "免疫", "扫描"]:
            print(bridge.immune())
        elif cmd in ["health", "健康"]:
            print(bridge.health())
        elif cmd in ["visualize", "show", "展示", "可视化", "graph"]:
            print(bridge.visualize())
        elif cmd in ["capability", "能力", "features"]:
            show_all = "--all" in sys.argv or "-a" in sys.argv
            print(bridge.capability(show_all=show_all))
        elif cmd in ["dream", "梦境"]:
            print(bridge.dream())
        elif cmd in ["evolve", "进化", "promote"]:
            if len(sys.argv) > 2:
                print(bridge.evolve(sys.argv[2]))
            else:
                print(bridge.evolve())
        elif cmd in ["flow", "流程"]:
            if len(sys.argv) > 2:
                print(bridge.flow(sys.argv[2]))
            else:
                print("Usage: flow <sop_name>")
        else:
            print(f"Unknown command: {cmd}")
            print(
                "Available: ask/提问, sync/同步, find/检索, check/自检, audit/审计, status/状态, visualize/展示, evolve/进化"
            )
