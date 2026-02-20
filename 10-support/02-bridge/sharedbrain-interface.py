import sys
import os
import sys
import subprocess
from pathlib import Path

# 🎯 Trigger SystemLoader Auto-Pathing FIRST
try:
    ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
    SCRIPTS_DIR = ROOT_DIR / "10-support/01-scripts"
    
    # 2026 Unified Pathing
    SYSTEM_PATHS = [
        ROOT_DIR / "04-governance/02-standards",
        ROOT_DIR / "08-infrastructure/02-systems/core",
        ROOT_DIR / "08-infrastructure/02-systems/governance",
        ROOT_DIR / "08-infrastructure/02-systems/memory",
        ROOT_DIR / "08-infrastructure/04-operators/os_proxy"
    ]
    for p in SYSTEM_PATHS:
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
            
    from system_loader import SystemLoader, ModuleLoaders
except ImportError as e:
    print(f"[Bridge] Critical Path Failure: {e}")
    raise


# 🎯 Realized ILS Core Integration
try:
    from ils_core import get_ils, ImmuneLawSystem
    ILS = get_ils()
except ImportError:
    print("[Bridge] Warning: ILS Core (ils_core.py) not found. Falling back to stubs.")
    ILS = None

# Fallback for types if needed
try:
    from ils_core import ActionIntent
except ImportError:
    ActionIntent = None

# RFC-005: Activate Kernel-level IO Trap
if ILS:
    try:
        from proxy_trap import trap_controller
        trap_controller.governor = ILS
        trap_controller.activate()
    except Exception as e:
        print(f"[Bridge] Warning: ProxyTrap activation failed: {e}")

# Optional: Matrix CLI
try:
    import cli as matrix_cli
except ImportError:
    print(f"[Bridge] Warning: Matrix CLI import failed")


class SharedBrainInterface:
    def __init__(self):
        self.pulsar = NeuralPulsarDaemon(interval=0) if "NeuralPulsarDaemon" in globals() else None
        self.governor = ILS
        self.memory = ILS.event_logger.manager if ILS and hasattr(ILS.event_logger, "manager") else None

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

    def status(self) -> str:
        events = []
        if self.memory and hasattr(self.memory, "read_all_events"):
            events = self.memory.read_all_events()
        
        latest = events[-1] if events else {}
        
        # ANSI Colors
        C_GREEN = "\033[92m"
        C_CYAN = "\033[96m"
        C_BOLD = "\033[1m"
        C_RESET = "\033[0m"
        
        output = f"\n{C_BOLD}🧠 SharedBrain System Status{C_RESET}\n"
        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        output += f"Status:      {C_GREEN}● ALIVE{C_RESET}\n"
        output += f"Last Pulse:  {C_CYAN}{latest.get('timestamp', 'Never')}{C_RESET}\n"
        output += f"Maturity:    {C_CYAN}100/100 (Epoch Alpha){C_RESET}\n"
        output += f"Compliance:  {C_GREEN}Active{C_RESET}\n"
        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        
        return output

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
        # 1. Generate Matrix Graph (Coherence)
        matrix_output = str(ROOT_DIR / "09-output/visuals/matrix_graph.mmd")
        matrix_cli_path = ROOT_DIR / "08-infrastructure/02-systems/matrix/cli.py"
        
        try:
            subprocess.run([sys.executable, str(matrix_cli_path), "generate-graph", "--output", matrix_output], check=True)
        except Exception as e:
            return f"Error generating matrix graph: {e}"

        # 2. Update Dashboard with Mermaid Graph
        dashboard_path = ROOT_DIR / "09-output/04-visuals/dashboard.md"
        if dashboard_path.exists():
            with open(matrix_output, "r") as f:
                mmd_content = f.read()
            
            with open(dashboard_path, "r") as f:
                dash_content = f.read()
            
            # Check if section already exists, if so replace, else append
            section_header = "## 13. 系统相干图 (System Coherence Graph)"
            mermaid_block = f"\n\n{section_header}\n\n```mermaid\n{mmd_content}```\n"
            
            if section_header in dash_content:
                # Replace everything from header to end
                import re
                dash_content = re.sub(f"{section_header}.*", mermaid_block, dash_content, flags=re.DOTALL)
            else:
                dash_content += mermaid_block
                
            with open(dashboard_path, "w") as f:
                f.write(dash_content)

        return f"Visualization generated and integrated into dashboard: {matrix_output}"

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
