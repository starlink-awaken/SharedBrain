import os
import sys
import re
import yaml
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from pathlib import Path

import importlib.util

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))


def load_kebab_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec and spec.loader:
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    return None


try:
    # Dynamic import for law-parser.py (kebab-case)
    current_dir = os.path.dirname(__file__)
    law_parser_mod = load_kebab_module("law_parser", os.path.join(current_dir, "law-parser.py"))
    LawParser = law_parser_mod.LawParser

    from judge import Judge

    cortex_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../cortex"))
    if os.path.exists(cortex_path):
        sys.path.append(cortex_path)
        try:
            from lexicon import ConceptLexicon
        except ImportError:
            ConceptLexicon = None
    else:
        ConceptLexicon = None

except Exception as e:
    print(f"[Matrix] Import Error: {e}")
    LawParser = None
    Judge = None
    ConceptLexicon = None


@dataclass
class Node:
    id: str
    layer: str
    type: str
    ideal_state: float = 1.0
    actual_state: float = 0.0


@dataclass
class RuleNode(Node):
    """
    Represents a Governance Rule (L0) in the Matrix.
    """

    constraint: Dict[str, Any] = None
    severity: str = "REQUIRED"  # REQUIRED, PREFERRED, OPTIONAL


@dataclass
class ConceptNode(Node):
    definition: str = ""
    relations: List[str] = None


@dataclass
class Edge:
    source: str
    target: str
    type: str  # 'derives', 'constrains', 'implements', 'complies_with', 'violates'
    weight: float  # 0.0 to 1.0


@dataclass
class ComplianceEdge(Edge):
    """
    Represents a compliance relationship between a File (Reality) and a Rule (Ideal).
    """

    violation_details: Optional[str] = None


IGNORE_DIRS = {
    ".git",
    ".obsidian",
    ".trash",
    "node_modules",
    "__pycache__",
    ".DS_Store",
    "06-context/01-rfc/active/reviews",
    "09-output",
    ".spec-workflow",
    ".ruff_cache",
    ".claude",
    ".github",
    ".vscode",
    ".idea",
    ".serena",
    ".sisyphus",
    ".brain",
    "tests",
}

IGNORE_FILES = {
    ".DS_Store",
    ".gitignore",
    "package.json",
    "package-lock.json",
    "requirements.txt",
    "README.md",
    "LICENSE",
    "CLAUDE.md",
    "AGENTS.md",
    "SOUL.md",
    "METAX.md",
    "Makefile",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
}


class MatrixEngine:
    """
    The Matrix: A Neuro-Symbolic Governance Engine.
    Models the system as a weighted graph to calculate coherence and energy.
    """

    def __init__(self, root_dir: str):
        self.root_dir = root_dir
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
        # self.adjacency_matrix = None
        self.node_index = {}
        self.rules: List[Dict[str, Any]] = []
        self.lexicon = None

    def load_lexicon(self):
        if not ConceptLexicon:
            print("[Matrix] Warning: ConceptLexicon not available.")
            return

        print("[Matrix] Loading Concept Lexicon (Reverse Engine)...")
        self.lexicon = ConceptLexicon(Path(self.root_dir))
        self.lexicon.build()

        for cid in self.lexicon.list_concepts():
            concept = self.lexicon.get_concept(cid)
            self.nodes[cid] = ConceptNode(
                id=cid,
                layer=concept.layer,
                type="Concept",
                ideal_state=1.0,
                actual_state=1.0,
                definition=concept.path,
                relations=list(concept.relations),
            )
            self.add_edge("00-origin", cid, "defines", 1.0)

            for rel in concept.relations:
                if rel in self.nodes:
                    self.add_edge(cid, rel, "relates_to", 0.8)

    def load_rules(self):
        """
        Load dynamic rules from L0 Heaven layer using LawParser.
        """
        print("[Matrix] Loading Law-Code Isomorphism Rules...")
        parser = LawParser(Path(self.root_dir))
        self.rules = parser.scan_laws()

        for rule in self.rules:
            rule_id = rule.get("id")
            # Add Rule as a Node in the Matrix
            # Rules are part of L0 (Heaven)
            self.nodes[rule_id] = RuleNode(
                id=rule_id,
                layer="L0",
                type="Rule",
                ideal_state=1.0,
                actual_state=1.0,  # Rules exist by definition
                constraint=rule.get("constraint"),
                severity=rule.get("severity", "REQUIRED"),
            )
            # Link Rule to Heaven Layer
            self.add_edge("02-heaven", rule_id, "defines", 1.0)
            print(f"  [Rule] Loaded {rule_id}: {rule.get('name')}")

    def load_schema(self):
        """
        Load the Ideal Architecture (L-3 to L2) into the Matrix.
        In a real version, this would parse SPDL or Markdown files.
        For MVP, we hardcode the Ten Pillars structure.
        """
        print("[Matrix] Loading Ideal Schema...")

        # Define Layers (The Backbone)
        layers = ["L-3", "L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]
        for i, layer in enumerate(layers):
            self.add_node(layer, "Meta", "Layer")
            if i > 0:
                # Downward derivation (High weight)
                self.add_edge(layers[i - 1], layer, "derives", 1.0)

        # Define Pillars (The Organs)
        pillars = {
            "00-origin": "L-2",
            "01-philosophy": "L-1",
            "02-heaven": "L0",
            "03-vision": "L1",
            "04-governance": "L2",
            "05-actors": "L3",
            "06-context": "L3",
            "07-memory": "L3",
            "08-infrastructure": "L4",
            "09-output": "L4",
            "10-support": "L4",
        }

        for pillar, layer in pillars.items():
            self.add_node(pillar, layer, "Pillar")
            self.add_edge(layer, pillar, "contains", 1.0)

        # Define Tri-Brain Components (L4)
        self.add_node("08-infrastructure/02-systems/zeroclaw", "L4", "System")
        self.add_node("08-infrastructure/02-systems/memex", "L4", "System")
        self.add_node("08-infrastructure/02-systems/genesis-cortex", "L4", "System")

        self.add_edge("08-infrastructure", "08-infrastructure/02-systems/zeroclaw", "contains", 1.0)
        self.add_edge("08-infrastructure", "08-infrastructure/02-systems/memex", "contains", 1.0)
        self.add_edge(
            "08-infrastructure", "08-infrastructure/02-systems/genesis-cortex", "contains", 1.0
        )

        # Define Constraints (The Neural Weights)
        # Example: L0 constrains everything below it
        self.add_edge("02-heaven", "04-governance", "constrains", 1.0)
        self.add_edge("02-heaven", "05-actors", "constrains", 1.0)
        self.add_edge("04-governance", "05-actors", "governs", 0.8)

    def scan_compliance(self):
        """
        Scan Reality against Rules (Compliance Check).
        Creates ComplianceEdges between Files and Rules.
        """
        print("[Matrix] Scanning Compliance (Law-Code Isomorphism)...")

        # Ensure we have rules
        if not self.rules:
            self.load_rules()

        root_path = Path(self.root_dir)
        violation_count = 0
        judge = Judge(root_path)

        for root, dirs, files in os.walk(root_path):
            # Filter ignored directories
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

            for file in files:
                if file in IGNORE_FILES or file.startswith("."):
                    continue

                file_path = Path(root) / file
                rel_path = str(file_path.relative_to(root_path))

                file_node_id = rel_path

                for rule in self.rules:
                    violations = judge.check_rule(file_path, rule)

                    if violations:
                        violation_count += 1
                        # Add File Node if not exists
                        if file_node_id not in self.nodes:
                            self.add_node(file_node_id, "Reality", "File")
                            self.nodes[file_node_id].actual_state = 0.5  # Penalize for violation

                        # Add Violation Edge
                        self.edges.append(
                            ComplianceEdge(
                                source=file_node_id,
                                target=rule.get("id"),
                                type="violates",
                                weight=1.0,
                                violation_details="; ".join(violations),
                            )
                        )

        print(f"[Matrix] Compliance Scan Complete. Found {violation_count} violations.")

    def scan_reality(self):
        """
        Scan the filesystem to determine Actual State.
        """
        print("[Matrix] Scanning Reality...")

        for node_id, node in self.nodes.items():
            # Skip abstract nodes (Rules, Meta-Layers if they don't map to folders)
            if node.type == "Rule":
                continue

            if isinstance(node, ConceptNode):
                # For ConceptNodes, use the definition path (which is the actual file path)
                path = node.definition
                # If path is relative, join with root_dir
                if not os.path.isabs(path):
                    path = os.path.join(self.root_dir, path)
            else:
                path = os.path.join(self.root_dir, node_id)

            if os.path.exists(path):
                node.actual_state = 1.0
                # Check for emptiness (Entropy)
                if os.path.isdir(path) and not os.listdir(path):
                    node.actual_state = 0.5  # Exists but empty
            else:
                # Only penalize if it's expected to be a physical directory
                # Layers like L-3, L-2 might not be directories?
                # In load_schema, we added them.
                # If they are not directories, they will be 0.0.
                # For now, let's assume everything except Rules is physical.
                node.actual_state = 0.0  # Missing

    def build_matrix(self):
        """
        Convert graph to Adjacency Matrix (List of Lists) for calculation.
        """
        n = len(self.nodes)
        # self.adjacency_matrix = np.zeros((n, n))
        self.adjacency_matrix = [[0.0] * n for _ in range(n)]
        self.node_list = list(self.nodes.keys())
        self.node_index = {node_id: i for i, node_id in enumerate(self.node_list)}

        for edge in self.edges:
            i = self.node_index.get(edge.source)
            j = self.node_index.get(edge.target)
            if i is not None and j is not None:
                self.adjacency_matrix[i][j] = edge.weight

    def calculate_coherence(self):
        """
        Calculate System Coherence (Energy).
        Coherence = 1 - (Free Energy / Max Energy)
        """
        print("[Matrix] Calculating Coherence...")

        total_energy = 0.0
        max_energy = 0.0

        for edge in self.edges:
            # Handle Compliance Edges (LCI)
            if isinstance(edge, ComplianceEdge):
                if edge.type == "violates":
                    # Violation = High Energy (Bad)
                    # Weight depends on Rule Severity (TODO: Add severity to weight mapping)
                    loss = edge.weight * 1.0  # Full penalty
                    total_energy += loss
                    max_energy += edge.weight
                    # print(f"  [Violation] {edge.source} violates {edge.target}")
                continue

            # Handle Structural Edges
            if edge.source not in self.nodes or edge.target not in self.nodes:
                continue

            source = self.nodes[edge.source]
            target = self.nodes[edge.target]

            # If Source exists, Target MUST exist (based on weight)
            # Energy Loss = Weight * (Source.Actual - Target.Actual)
            # Only if Source > Target (Missing dependency)

            gap = max(0, source.actual_state - target.actual_state)
            loss = edge.weight * gap

            total_energy += loss
            max_energy += edge.weight

            if gap > 0:
                print(
                    f"  [Fracture] {edge.source} -> {edge.target} (Gap: {gap:.1f}, Weight: {edge.weight})"
                )

        coherence = 1.0 - (total_energy / max_energy) if max_energy > 0 else 1.0
        return coherence

    def add_node(self, id, layer, type):
        self.nodes[id] = Node(id, layer, type)

    def add_edge(self, source, target, type, weight):
        self.edges.append(Edge(source, target, type, weight))

    def generate_report(self):
        """
        Generate a detailed Markdown report of the System State.
        """
        import datetime

        today = datetime.date.today()
        date_str = today.strftime("%Y%m%d")
        report_dir = Path(self.root_dir) / "09-output/01-reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        # Naming Convention: [YYYYMMDD]-[type]-[description].md
        filename = f"{date_str}-audit-matrix-status.md"
        report_path = report_dir / filename

        score = self.calculate_coherence()
        status = "STABLE" if score >= 1.0 else "UNSTABLE"

        with open(report_path, "w") as f:
            # Frontmatter
            f.write("---\n")
            f.write("Type: Audit\n")
            f.write(f"Date: {today}\n")
            f.write("Author: @Worker-Antigravity\n")
            f.write("Status: FINAL\n")
            f.write(f"Coherence: {score:.4f}\n")
            f.write("---\n\n")

            f.write(f"# Matrix System Status Report\n\n")
            f.write(f"**Date**: {os.popen('date').read().strip()}\n")
            f.write(f"**Coherence Score**: `{score:.4f}`\n")
            f.write(f"**Status**: {'✅ STABLE' if score >= 1.0 else '⚠️ UNSTABLE'}\n\n")

            f.write("## 1. System Metrics\n")
            f.write(f"- **Total Nodes**: {len(self.nodes)}\n")
            f.write(f"- **Total Edges**: {len(self.edges)}\n")
            f.write(f"- **Active Rules**: {len(self.rules)}\n")

            # Count violations
            violations = [
                e for e in self.edges if isinstance(e, ComplianceEdge) and e.type == "violates"
            ]
            f.write(f"- **Compliance Violations**: {len(violations)}\n\n")

            f.write("## 2. Top Violations (High Energy)\n")
            # Group by Rule
            rule_violations = {}
            for v in violations:
                if v.target not in rule_violations:
                    rule_violations[v.target] = []
                rule_violations[v.target].append(v.source)

            for rule_id, files in rule_violations.items():
                rule_name = next(
                    (r.get("name") for r in self.rules if r.get("id") == rule_id), "Unknown Rule"
                )
                f.write(f"### {rule_id}: {rule_name} ({len(files)} files)\n")
                for file in files[:5]:  # Top 5
                    f.write(f"- `{file}`\n")
                if len(files) > 5:
                    f.write(f"- ... and {len(files) - 5} more\n")
                f.write("\n")

            f.write("## 3. Structural Fractures\n")
            # List structural gaps
            for edge in self.edges:
                if isinstance(edge, ComplianceEdge):
                    continue
                if edge.source in self.nodes and edge.target in self.nodes:
                    source = self.nodes[edge.source]
                    target = self.nodes[edge.target]
                    gap = max(0, source.actual_state - target.actual_state)
                    if gap > 0:
                        f.write(
                            f"- **{edge.source} -> {edge.target}**: Gap {gap:.1f} (Missing Dependency)\n"
                        )

        print(f"[Matrix] Report generated at: {report_path}")

    def generate_visualization(self):
        """
        Generate a Mermaid Graph of the System State.
        """
        import datetime

        today = datetime.date.today()
        date_str = today.strftime("%Y%m%d")
        report_dir = Path(self.root_dir) / "09-output/01-reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{date_str}-audit-matrix-graph.mmd"
        graph_path = report_dir / filename

        with open(graph_path, "w") as f:
            f.write("graph TD\n")
            f.write("    %% Styles\n")
            f.write("    classDef rule fill:#f9f,stroke:#333,stroke-width:2px;\n")
            f.write(
                "    classDef violation stroke:#ff0000,stroke-width:2px,stroke-dasharray: 5 5;\n"
            )
            f.write(
                "    classDef fracture stroke:#ff9900,stroke-width:2px,stroke-dasharray: 5 5;\n"
            )
            f.write("    classDef stable fill:#9f9,stroke:#333,stroke-width:1px;\n\n")

            # Nodes
            for node_id, node in self.nodes.items():
                # Sanitize ID for Mermaid
                safe_id = re.sub(r"[^a-zA-Z0-9_]", "_", node_id)

                if node.type == "Rule":
                    f.write(f"    {safe_id}{{{node_id}}}:::rule\n")
                else:
                    # Only include nodes involved in edges to keep graph readable
                    is_connected = any(
                        e.source == node_id or e.target == node_id for e in self.edges
                    )
                    if is_connected:
                        f.write(f"    {safe_id}({node_id})\n")

            # Edges
            for edge in self.edges:
                source_safe = re.sub(r"[^a-zA-Z0-9_]", "_", edge.source)
                target_safe = re.sub(r"[^a-zA-Z0-9_]", "_", edge.target)

                if isinstance(edge, ComplianceEdge):
                    if edge.type == "violates":
                        f.write(f"    {source_safe} -.->|Violates| {target_safe}\n")
                else:
                    # Structural
                    if edge.source in self.nodes and edge.target in self.nodes:
                        source = self.nodes[edge.source]
                        target = self.nodes[edge.target]
                        gap = max(0, source.actual_state - target.actual_state)

                        if gap > 0:
                            f.write(f"    {source_safe} -.->|Fracture| {target_safe}\n")
                        else:
                            f.write(f"    {source_safe} --> {target_safe}\n")

        print(f"[Matrix] Visualization generated at: {graph_path}")


if __name__ == "__main__":
    # Determine root relative to this script
    # This script is in 08-infrastructure/02-systems/matrix/
    # Root is ../../..
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
    engine = MatrixEngine(root)

    engine.load_schema()
    engine.load_rules()  # Load L0 Rules
    engine.load_lexicon()
    engine.scan_reality()  # Scan Structural Reality
    engine.scan_compliance()  # Scan Legal Reality (LCI)
    engine.build_matrix()

    engine.generate_report()
    engine.generate_visualization()
