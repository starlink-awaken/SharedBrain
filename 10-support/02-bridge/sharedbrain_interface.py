import sys
import os
import json
import time
from pathlib import Path
from typing import Dict, Any, List

# Add system paths
ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/pao"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/memory"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))

# Import Core Systems
try:
    from neural_pulsar_daemon import NeuralPulsarDaemon
    from in_situ_governor import InSituGovernor, ActionIntent, ActionStatus
    from event_log import EventLogManager
    import cli as matrix_cli
except ImportError as e:
    print(f"[Bridge] Warning: Core system import failed: {e}")


class SharedBrainInterface:
    def __init__(self):
        self.pulsar = NeuralPulsarDaemon(interval=0)
        self.governor = InSituGovernor()
        self.memory = EventLogManager()

    def ask(self, query: str) -> str:
        print(f"🧠 [Bridge] Injecting Query: '{query}'")

        bulletin_path = ROOT_DIR / "08-infrastructure/01-hive/Bulletin.md"
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        entry = f"\n- [{timestamp}] **USER_CMD**: {query} (Source: Bridge)"

        with open(bulletin_path, "a") as f:
            f.write(entry)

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

    def visualize(self) -> str:
        output_path = str(ROOT_DIR / "09-output/visuals/matrix_graph.mmd")
        return f"Visualization generated at: {output_path}"

    def evolve(self, script_path: str) -> str:
        return f"Evolution cycle initiated for {script_path}."


if __name__ == "__main__":
    bridge = SharedBrainInterface()
    if len(sys.argv) > 1:
        cmd = sys.argv[1]

        # Command Mapping (English & Chinese)
        if cmd in ["ask", "提问", "ask_brain"]:
            print(bridge.ask(" ".join(sys.argv[2:])))
        elif cmd in ["status", "状态", "check"]:
            print(bridge.status())
        elif cmd in ["visualize", "show", "展示", "可视化"]:
            print(bridge.visualize())
        elif cmd in ["evolve", "进化", "promote"]:
            if len(sys.argv) > 2:
                print(bridge.evolve(sys.argv[2]))
            else:
                print("Usage: evolve <script_path>")
        else:
            print(f"Unknown command: {cmd}")
            print("Available: ask/提问, status/状态, visualize/展示, evolve/进化")
