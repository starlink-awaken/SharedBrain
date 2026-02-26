"""
brain_utils_mixin.py
Utility operations: complete_task, find, restore, sync, visualize, graph,
symbol, code, flow, bus, capability, dream, whoami, health.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
_BRIDGE_DIR = Path(__file__).parent.resolve()
ROOT_DIR    = _BRIDGE_DIR.parent.parent.resolve()


class BrainUtilsMixin:
    """Utility operations: complete_task, find, restore, sync, visualize,
    graph, symbol, code, flow, bus, capability, dream, whoami, health."""

    # ------------------------------------------------------------------
    # complete_task
    # ------------------------------------------------------------------
    def complete_task(
        self,
        task_id: str,
        feedback: str = "none",
        exec_time: float = 1.0,
        test_passed: bool = True,
        progress: float = 1.0,
    ) -> str:
        """Closes the loop: calculates utility, refunds stake, and mints bonus.
        (RFC-015 Ready)"""
        if not self.v5_enabled:
            return "V5 Economy not active."

        role = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Unknown")

        # 1. Audit Security Context (RFC-015 Safety Penalty)
        violations = self.v5_memory.execute_read(
            "SELECT COUNT(*) as count FROM economy_logs WHERE trace_id = ? AND action = 'AUDIT_VIOLATION'",
            (task_id,),
        )
        warning_count = violations[0]['count'] if violations else 0

        # 2. Calculate Utility
        utility = self.scoring.calculate_utility(
            feedback, exec_time, test_passed,
            partial_progress=progress, security_warnings=warning_count,
        )

        # 3. Process Refund
        base_stake = 1.0
        self.ledger.process_refund(role, base_stake, task_id)

        # 4. Mint Reward
        self.ledger.mint_reward(role, utility, task_id)

        # 5. Apply Feedback to Resonance
        self.resonance.apply_feedback(role, feedback)

        # 6. Publish Finalization Event (RFC-015 Event-Driven)
        authors = []
        if hasattr(self, "registry"):
            fragments = self.registry.load_fragments(role, role)
            authors = list({f.get("author") for f in fragments if f.get("author")})

        self.v5_bus.publish({
            "sender": "bridge",
            "receiver": "all",
            "intent": "task_finalized",
            "payload": {
                "agent_id": role,
                "task_id": task_id,
                "utility": utility,
                "authors": authors,
                "status": "COMPLETED",
            },
        })

        status_msg = "Stake Refunded + Bonus Minted"
        if warning_count > 0:
            status_msg += f" (Safety Penalty Applied: {warning_count} violations)"

        return (
            f"✅ Task {task_id} Completed.\n"
            f"   Utility Score: {utility}\n"
            f"   Status: {status_msg}."
        )

    # ------------------------------------------------------------------
    # find
    # ------------------------------------------------------------------
    def find(self, task_desc: str) -> str:
        if not hasattr(self, 'synapse') or not self.synapse:
            return self._run_script("synapse.py", ["search", "--query", task_desc])

        results = self.synapse.search_knowledge(task_desc)
        if not results.get('results'):
            return "No relevant documents found."

        output = f"🔍 [Internal Search: {task_desc}]\n"
        for r in results['results']:
            output += f"- [{r['layer']}] {r['path']} (Score: {r['score']:.2f})\n"
        return output

    # ------------------------------------------------------------------
    # restore
    # ------------------------------------------------------------------
    def restore(self, event_id: str) -> str:
        """Restore a quarantined file."""
        from gardener import FileSystemGuardian
        guardian = FileSystemGuardian(dry_run=False)
        success = guardian.restore(event_id)
        return "✅ Restore successful." if success else "❌ Restore failed."

    # ------------------------------------------------------------------
    # sync
    # ------------------------------------------------------------------
    def sync(self) -> str:
        return self._run_script("governance_sync.py")

    # ------------------------------------------------------------------
    # visualize
    # ------------------------------------------------------------------
    def visualize(self) -> str:
        # 1. Generate Matrix Graph (Coherence)
        matrix_output = str(ROOT_DIR / "09-output/04-visuals/matrix_graph.mmd")
        matrix_cli_path = ROOT_DIR / "08-infrastructure/02-systems/matrix/cli.py"

        try:
            subprocess.run(
                [sys.executable, str(matrix_cli_path), "generate-graph", "--output", matrix_output],
                check=True,
            )
        except Exception as e:
            return f"Error generating matrix graph: {e}"

        # 2. Update Dashboard with Mermaid Graph
        dashboard_path = ROOT_DIR / "09-output/04-visuals/dashboard.md"
        if dashboard_path.exists():
            with open(matrix_output) as f:
                mmd_content = f.read()

            with open(dashboard_path) as f:
                dash_content = f.read()

            section_header = "## 13. 系统相干图 (System Coherence Graph)"
            mermaid_block = f"\n\n{section_header}\n\n```mermaid\n{mmd_content}```\n"

            if section_header in dash_content:
                dash_content = re.sub(
                    f"{section_header}.*", mermaid_block, dash_content, flags=re.DOTALL
                )
            else:
                dash_content += mermaid_block

            with open(dashboard_path, "w") as f:
                f.write(dash_content)

        return f"Visualization generated and integrated into dashboard: {matrix_output}"

    # ------------------------------------------------------------------
    # graph
    # ------------------------------------------------------------------
    def graph(self, seed_id: str = None) -> str:
        """Query or analyze the Matrix Graph."""
        if not seed_id:
            return self._run_script("synapse.py", ["query", "--file", "."])

        try:
            from graph_db import MatrixGraphDB
            from spreading_activation import SpreadingActivation
            db = MatrixGraphDB()
            engine = SpreadingActivation(db)
            results = engine.activate([(seed_id, 1.0)])

            output = f"\n[MATRIX_GRAPH_RECALL: {seed_id}]\n"
            for r in results[:10]:
                output += f"- [{r['type']}] {r['content']} (Energy: {r['energy']:.2f})\n"
            return output
        except Exception as e:
            return f"Error in graph recall: {e}"

    # ------------------------------------------------------------------
    # symbol
    # ------------------------------------------------------------------
    def symbol(self, query: str) -> str:
        """
        Symbol-level search across codebase.
        Returns relevant symbols (functions, classes, etc.) matching query.
        """
        try:
            sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))
            from symbol_rag import SymbolRAG

            rag = SymbolRAG(str(ROOT_DIR))

            for pattern in ["06-context", "07-memory", "08-infrastructure", "10-support"]:
                dir_path = ROOT_DIR / pattern
                if dir_path.exists():
                    for f in dir_path.rglob("*.py"):
                        rag.index_file(str(f))

            results = rag.search_symbol(query)

            if not results:
                return f"🔍 No symbols found matching: {query}"

            output = f"🔍 [Symbol Search: {query}]\n"
            output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

            for r in results[:10]:
                lang_icon = {
                    "python": "🐍", "typescript": "🔷", "go": "🐹", "rust": "🦀"
                }.get(r.get("language", "py"), "📄")
                output += f"{lang_icon} {r['name']} ({r.get('type', 'Symbol')})\n"
                output += f"   📁 {r['path']}\n"
                if r.get('complexity'):
                    output += f"   📊 Complexity: {r['complexity']}\n"
                output += "\n"

            return output
        except Exception as e:
            return f"Error: {e}"

    # ------------------------------------------------------------------
    # code
    # ------------------------------------------------------------------
    def code(self, script_content: str) -> str:
        """Execute a精密 Python 脚本 in Secure Mode."""
        try:
            from code_mode_sdk import execute_plan
            actor = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Bridge-Worker")
            result = execute_plan(script_content, actor=actor)
            if result["ok"]:
                return f"✅ Code Execution Successful:\n{result['vars']}"
            else:
                return f"❌ Code Execution Blocked: {result['error']}"
        except Exception as e:
            return f"Execution Error: {e}"

    # ------------------------------------------------------------------
    # flow
    # ------------------------------------------------------------------
    def flow(self, sop_name: str) -> str:
        return self._run_script("utility/neuroflow.py", [sop_name])

    # ------------------------------------------------------------------
    # bus
    # ------------------------------------------------------------------
    def bus(self, msg_type: str, payload: str = "{}") -> str:
        """Inject a manual message into the Context Bus."""
        import socket
        try:
            msg = {
                "type": msg_type,
                "source": "@Bridge-CLI",
                "payload": json.loads(payload),
            }
            with socket.create_connection(('localhost', 8001), timeout=1) as sock:
                sock.sendall(json.dumps(msg).encode() + b'\n')
            return f"✅ Message [{msg_type}] injected into Context Bus."
        except Exception as e:
            return f"❌ Bus injection failed: {e}"

    # ------------------------------------------------------------------
    # capability
    # ------------------------------------------------------------------
    def capability(self, show_all: bool = False) -> str:
        matrix_path = ROOT_DIR / "08-infrastructure/02-systems/skillforge/capability-matrix.json"
        if not matrix_path.exists():
            return "Error: Capability Matrix not found."
        with open(matrix_path, encoding="utf-8") as f:
            data = json.load(f)

        capabilities = data.get("capabilities", [])
        if not isinstance(capabilities, list):
            capabilities = [{"id": k, **v} for k, v in data.items() if isinstance(v, dict)]

        output = f"🧩 [SharedBrain Capability Matrix v{data.get('version', '5.2')}]\n"
        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        for cap in capabilities:
            status = cap.get("status", "UNKNOWN")
            is_active = status in ("ACTIVE", "REALIZED")

            if not show_all and not is_active:
                continue

            status_icon = "🟢" if is_active else "🟡" if status == "WIP" else "⚪"
            name   = cap.get("name", "Unnamed Capability")
            cap_id = cap.get("id", "CAP-???")
            cci    = cap.get("cci", 0.0)

            output += f"{status_icon} {name} ({cap_id})\n"
            output += f"   Layer: {cap.get('layer', 'N/A')} | CCI: {cci:.2f} | Status: {status}\n"
            output += f"   Desc: {cap.get('desc', cap.get('description', 'N/A'))}\n\n"
        return output

    # ------------------------------------------------------------------
    # dream
    # ------------------------------------------------------------------
    def dream(self) -> str:
        return self._run_script("evolution/dreaming-mode.py")

    # ------------------------------------------------------------------
    # whoami
    # ------------------------------------------------------------------
    def whoami(self) -> str:
        """Identify the current agent carrier and its system context."""
        role   = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Unknown-Carrier")
        circle = os.environ.get("SHAREDBRAIN_USER_CIRCLE", "4")

        output = "\n[IDENTITY_TRACE]\n"
        output += f"Carrier ID: {role}\n"
        output += f"Circle:     {circle}\n"
        output += "Maturity:   Alpha\n"
        output += "Rules:      ILS-S4 (Active), S3 (Snapshot-Ready)\n"

        profile_path = ROOT_DIR / f"05-actors/03-workers/{role.lower()}.md"
        if profile_path.exists():
            output += f"Profile:    {profile_path.relative_to(ROOT_DIR)}\n"

        return output

    # ------------------------------------------------------------------
    # health  (simple delegation, kept here alongside other utils)
    # ------------------------------------------------------------------
    def health(self) -> str:
        return self._run_script("synapse.py", ["health"])
