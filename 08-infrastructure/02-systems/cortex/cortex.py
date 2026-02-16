"""
The Cortex (Central Nervous System)
Location: 08-infrastructure/02-systems/cortex/cortex.py
Description: Unified Sense-Think-Act loop connecting Matrix (Perception) and Antibody (Action).
"""

import os
import sys
import time
from pathlib import Path
from typing import Dict, Any

# Add project root to path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.append(ROOT_DIR)

# Import Subsystems
matrix_path = os.path.join(ROOT_DIR, "08-infrastructure/02-systems/matrix")
antibody_path = os.path.join(ROOT_DIR, "08-infrastructure/02-systems/antibody/bots")

sys.path.append(matrix_path)
sys.path.append(antibody_path)

print(f"[Cortex] Debug: ROOT_DIR={ROOT_DIR}")
print(f"[Cortex] Debug: matrix_path={matrix_path}")
print(f"[Cortex] Debug: sys.path includes matrix_path? {matrix_path in sys.path}")

try:
    import matrix

    print(f"[Cortex] Debug: Imported matrix module: {matrix}")
    from matrix import MatrixEngine, ComplianceEdge
    from compliance_officer import ComplianceOfficer
    from triple_layer_bot import TripleLayerBot
    from egmp import EGMPEngine
    from flow_engine import FlowEngine
    from zeroclaw import ZeroClaw

    # Mnemosyne 2.0 Integration
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../mnemosyne")))
    from refinery import Refinery

    # Pantheon Integration
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../pantheon")))
    from pantheon import Pantheon
except ImportError as e:
    print(f"[Cortex] Critical Error: Failed to import subsystems: {e}")
    sys.exit(1)


class Cortex:
    def __init__(self, root_dir: str = ROOT_DIR):
        self.root_dir = root_dir
        self.matrix = MatrixEngine(root_dir)
        self.antibody = ComplianceOfficer(root_dir)
        self.triple_bot = TripleLayerBot(root_dir)
        self.egmp = EGMPEngine(Path(root_dir))
        self.flow_engine = FlowEngine(root_dir)
        self.zeroclaw = ZeroClaw(root_dir)
        self.refinery = Refinery(root_dir)
        self.pantheon = Pantheon(root_dir)

        self.flow_engine.register_tool("zeroclaw", self.zeroclaw)

        self.state = {
            "coherence": 0.0,
            "violations": [],
            "fractures": [],
            "protocols": [],
            "playbooks": [],
        }

    def run_loop(self):
        print("[Cortex] Awakening...")
        self.sense()
        self.think()
        self.act()
        print("[Cortex] Cycle Complete.")

    def sense(self):
        print("[Cortex] SENSING (Matrix Scan)...")
        self.matrix.load_schema()
        self.matrix.load_rules()
        self.matrix.load_lexicon()
        self.matrix.scan_reality()
        self.matrix.scan_compliance()
        self.matrix.build_matrix()

        # Load EGMP Protocols
        self.egmp.load_protocols()

        # Load NeuroFlow Playbooks
        self.flow_engine.load_playbooks()

        self.state["coherence"] = self.matrix.calculate_coherence()
        self.state["violations"] = [
            e for e in self.matrix.edges if isinstance(e, ComplianceEdge) and e.type == "violates"
        ]
        self.state["protocols"] = self.egmp.list_protocols()
        self.state["playbooks"] = list(self.flow_engine.playbooks.keys())

        # Identify Fractures (Missing Concepts)
        self.state["fractures"] = [
            e
            for e in self.matrix.edges
            if not isinstance(e, ComplianceEdge)
            and e.source == "00-origin"
            and e.target in self.matrix.nodes
            and self.matrix.nodes[e.target].actual_state < 1.0
        ]

    def think(self):
        print(f"[Cortex] THINKING (Coherence: {self.state['coherence']:.4f})...")

        v_count = len(self.state["violations"])
        f_count = len(self.state["fractures"])
        p_count = len(self.state["protocols"])
        pb_count = len(self.state["playbooks"])

        print(f"  - Detected {v_count} Compliance Violations")
        print(f"  - Detected {f_count} Conceptual Fractures")
        print(f"  - Loaded {p_count} EGMP Protocols")
        print(f"  - Loaded {pb_count} NeuroFlow Playbooks")

        if v_count > 0:
            print("  -> Decision: Trigger Antibody for immediate remediation.")

        if f_count > 0:
            print("  -> Decision: Log fractures for future architectural review.")

        if pb_count > 0:
            print(
                f"  -> Insight: {pb_count} Standard Operating Procedures available for execution."
            )

    def act(self):
        print("[Cortex] ACTING...")

        if self.state["violations"]:
            # ZeroClaw takes precedence for self-healing
            print("  [Action] Dispatching ZeroClaw (Self-Healing) via FlowEngine...")
            self.flow_engine.execute_playbook("self-healing")

        # Mnemosyne Refinery Cycle
        print("  [Action] Dispatching Mnemosyne Refinery...")
        self.refinery.refine()

        # Pantheon Governance Cycle (Simulation)
        # In a real scenario, this would process a queue of tasks
        print("  [Action] Checking Pantheon Governance...")
        # self.pantheon.dispatch_task("System Health Check", ["Analyst"])

        # Legacy bots (Antibody/TripleBot) can be phased out or used as fallback
        # print("  [Action] Dispatching Compliance Officer...")
        # issues = self.antibody.scan()
        # self.antibody.fix(issues, dry_run=False)

        # print("  [Action] Dispatching Triple Layer Bot...")
        # self.triple_bot.scan_and_fix(dry_run=False)


if __name__ == "__main__":
    cortex = Cortex()
    cortex.run_loop()
