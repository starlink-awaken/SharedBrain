#!/usr/bin/env python3
"""
syscall_gateway.py — The Instruction Set Architecture (ISA) handler for DL-OS.
Translates DL-ASM (SYS.READ, GOV.PROPOSE, etc.) into driver calls.
V1.2 Hotfix: Fixed Ring 1 handlers and sys:// routing.
"""
import os
import subprocess
import sys
from pathlib import Path

# UI Constants
C_BOLD = "\033[1m"
C_GREEN = "\033[32m"
C_RED = "\033[31m"
C_YELLOW = "\033[33m"
C_RESET = "\033[0m"

# Ring Definitions
RING_LEVELS = {
    "SYS.READ": 3,
    "SYS.WRITE": 3,
    "SYS.INFO": 3,      # New in v1.2
    "EXEC.SPAWN": 3,
    "EXEC.SIGNAL": 3,   # New in v1.2
    "GOV.PROPOSE": 2,
    "GOV.VOTE": 2,
    "SYS.MOVE": 2,      # New in v1.2
    "SYS.DELETE": 2,    # New in v1.2
    "SEC.SCAN": 1,
    "SYS.EVOLVE": 1,
    "CORE.IDENTITY": 0,
    "CORE.HALT": 0
}

class SyscallGateway:
    def __init__(self, root_dir: Path):
        self.root = root_dir
        self.scripts = root_dir / "10-support/01-scripts"
        self.domains = {
            "doc": "04-governance/03-standards",
            "task": "05-actors/04-tasks",
            "phil": "01-philosophy",
            "origin": "00-origin",
            "gov": "06-context/30-areas/rfc/active",
            "mem": "07-memory/05-knowledge"
        }

    def execute(self, instruction: str, args: list):
        """Standard DL-ASM entry point."""
        if instruction not in RING_LEVELS:
            return f"{C_RED}Invalid Instruction: {instruction}{C_RESET}"

        ring = RING_LEVELS[instruction]
        current_circle = int(os.environ.get("SHAREDBRAIN_USER_CIRCLE", "4"))

        if current_circle > ring:
            return f"{C_RED}Security Violation: {instruction} requires Ring {ring} (Your Circle: {current_circle}){C_RESET}"

        method_name = f"_h_{instruction.replace('.', '_').lower()}"
        handler = getattr(self, method_name, self._unimplemented)
        return handler(args)

    def _unimplemented(self, args):
        return f"{C_RED}Error: Handler for instruction missing in Kernel implementation.{C_RESET}"

    # --- Ring 3: Cognition & Execution ---

    def _h_sys_info(self, args):
        """SYS.INFO [target]"""
        target = args[0] if args else "status"
        if target == "status":
            return self._run_driver("synapse.py", ["health"])
        elif target == "v5":
            # Using current bridge capabilities if possible, or fallback to status
            return self._run_driver("synapse.py", ["health"])
        return f"Unknown info target: {target}"

    def _h_sys_read(self, args):
        """SYS.READ <uri> [--lines N-M]"""
        if not args:
            return "Usage: SYS.READ <uri>"
        uri = args[0]

        # VFS Routing Logic
        if uri.startswith("mem://"):
            query = uri.replace("mem://", "")
            return self._run_driver("synapse.py", ["search", "--query", query])

        if uri.startswith("sys://"):
            return self._h_sys_info([uri.replace("sys://", "")])

        path = self._resolve_uri(uri)
        read_args = [str(path)]
        if "--lines" in args:
            read_args.extend(["--lines", args[args.index("--lines")+1]])

        return self._run_driver("doc-reader.py", read_args)

    def _h_sys_write(self, args):
        """SYS.WRITE <uri> <payload>"""
        if len(args) < 2:
            return "Usage: SYS.WRITE <uri> <payload>"
        path = self._resolve_uri(args[0])
        return f"Write operation to {path} is queued for next pulse."

    def _h_exec_signal(self, args):
        if len(args) < 2:
            return "Usage: EXEC.SIGNAL <task_id> <signal>"
        return f"{C_YELLOW}[Kernel] Signal {args[1]} sent to task {args[0]}.{C_RESET}"

    # --- Ring 2: Governance & Resource ---

    def _h_sys_move(self, args):
        if len(args) < 2:
            return "Usage: SYS.MOVE <src> <dest>"
        src = self._resolve_uri(args[0])
        dest = self._resolve_uri(args[1])
        try:
            os.rename(src, dest)
            return f"✅ Resource moved: {args[0]} -> {args[1]}"
        except Exception as e:
            return f"❌ Move Failed: {e}"

    def _h_sys_delete(self, args):
        if not args:
            return "Usage: SYS.DELETE <uri>"
        path = self._resolve_uri(args[0])
        trash_dir = self.root / ".runtime/trash"
        trash_dir.mkdir(parents=True, exist_ok=True)
        dest = trash_dir / Path(path).name
        try:
            os.rename(path, dest)
            return f"🗑️ Resource moved to trash: {args[0]}"
        except Exception as e:
            return f"❌ Delete Failed: {e}"

    def _h_gov_propose(self, args):
        return self._run_driver("rfc_proposer.py", args)

    # --- Ring 1: Security & Evolution ---

    def _h_sec_scan(self, args):
        """SEC.SCAN [uri]"""
        # Default to full audit if no URI
        return self._run_driver("antibody.py", args)

    def _h_sys_evolve(self, args):
        return self._run_driver("evolution-engine.py", args)

    # --- Ring 0: Core ---

    def _h_core_identity(self, args):
        if not args:
            return "Usage: CORE.IDENTITY <role>"
        return f"👤 Identity switch to {args[0]} requested. Pending challenge."

    # --- Kernel Internal ---

    def _resolve_uri(self, uri: str) -> Path:
        if "://" not in uri:
            return self.root / uri
        scheme, content = uri.split("://", 1)
        if scheme in self.domains:
            return self.root / self.domains[scheme] / content
        return self.root / content

    def _run_driver(self, driver_name, args):
        driver_path = self.scripts / driver_name
        if not driver_path.exists():
            # Try core systems
            search_dirs = [
                self.root / "08-infrastructure/02-systems/cortex",
                self.root / "08-infrastructure/02-systems/governance",
                self.root / "08-infrastructure/02-systems/evolution"
            ]
            for d in search_dirs:
                if (d / driver_name).exists():
                    driver_path = d / driver_name
                    break

        if not driver_path.exists():
            return f"Kernel Error: Driver {driver_name} not found."

        cmd = [sys.executable, str(driver_path)] + args
        env = os.environ.copy()
        env["PYTHONWARNINGS"] = "ignore" # Suppress noisy warnings
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, check=False, env=env)
            return res.stdout + res.stderr
        except Exception as e:
            return f"Internal Kernel Panic: {e}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("DL-OS Kernel Syscall Entry Point.")
        sys.exit(0)

    root = Path(__file__).resolve().parent.parent.parent
    gw = SyscallGateway(root)
    print(gw.execute(sys.argv[1], sys.argv[2:]))
