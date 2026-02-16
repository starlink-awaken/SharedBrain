import os
import sys

# import yaml
# import numpy as np
from typing import Dict, List, Any
from dataclasses import dataclass

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))


@dataclass
class Node:
    id: str
    layer: str
    type: str
    ideal_state: float = 1.0
    actual_state: float = 0.0


@dataclass
class Edge:
    source: str
    target: str
    type: str  # 'derives', 'constrains', 'implements'
    weight: float  # 0.0 to 1.0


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

        # Define Constraints (The Neural Weights)
        # Example: L0 constrains everything below it
        self.add_edge("02-heaven", "04-governance", "constrains", 1.0)
        self.add_edge("02-heaven", "05-actors", "constrains", 1.0)
        self.add_edge("04-governance", "05-actors", "governs", 0.8)

    def scan_reality(self):
        """
        Scan the filesystem to determine Actual State.
        """
        print("[Matrix] Scanning Reality...")

        for node_id, node in self.nodes.items():
            path = os.path.join(self.root_dir, node_id)
            if os.path.exists(path):
                node.actual_state = 1.0
                # Check for emptiness (Entropy)
                if os.path.isdir(path) and not os.listdir(path):
                    node.actual_state = 0.5  # Exists but empty
            else:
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


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
    engine = MatrixEngine(root)

    engine.load_schema()
    engine.scan_reality()
    engine.build_matrix()

    score = engine.calculate_coherence()
    print(f"\n[Matrix] System Coherence Score: {score:.4f}")

    if score < 1.0:
        print("[Matrix] Status: UNSTABLE (Entropy Detected)")
    else:
        print("[Matrix] Status: STABLE (Homeostasis)")
