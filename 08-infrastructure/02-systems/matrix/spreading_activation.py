from typing import List, Dict, Set, Tuple
import collections
try:
    from .graph_db import MatrixGraphDB
except ImportError:
    from graph_db import MatrixGraphDB

class SpreadingActivation:
    def __init__(self, db: MatrixGraphDB, decay_factor: float = 0.7, threshold: float = 0.15, max_hops: int = 3, max_nodes: int = 20):
        self.db = db
        self.decay_factor = decay_factor
        self.threshold = threshold
        self.max_hops = max_hops
        self.max_nodes = max_nodes

    def activate(self, seed_nodes: List[Tuple[str, float]]) -> List[Dict]:
        """
        seed_nodes: List of (node_id, initial_energy)
        Returns: List of nodes with their final energy levels, sorted by energy.
        """
        # Node ID -> Current Energy
        active_nodes: Dict[str, float] = {}
        # Queue for BFS: (node_id, current_energy, current_hop)
        queue = collections.deque()

        # Initialize with seeds
        for node_id, energy in seed_nodes:
            active_nodes[node_id] = max(active_nodes.get(node_id, 0.0), energy)
            queue.append((node_id, energy, 0))

        while queue:
            # Lateral Inhibition: Stop spreading if we've already activated too many nodes
            if len(active_nodes) >= self.max_nodes:
                break

            node_id, energy, hop = queue.popleft()

            if hop >= self.max_hops:
                continue

            # Spread to neighbors
            neighbors = self.db.get_neighbors(node_id)
            for neighbor in neighbors:
                target_id = neighbor['id']
                # neighbor['weight'] is edge weight
                new_energy = energy * neighbor['weight'] * self.decay_factor

                if new_energy >= self.threshold:
                    if target_id not in active_nodes or new_energy > active_nodes[target_id]:
                        active_nodes[target_id] = new_energy
                        queue.append((target_id, new_energy, hop + 1))

        # Retrieve full node data for activated nodes
        results = []
        for node_id, final_energy in active_nodes.items():
            node_data = self.db.get_node(node_id)
            if node_data:
                node_data['activated_energy'] = final_energy
                results.append(node_data)

        # Sort by energy descending
        results.sort(key=lambda x: x['activated_energy'], reverse=True)
        return results

if __name__ == "__main__":
    # Test logic
    db = MatrixGraphDB()
    # Create a small chain
    id1 = db.add_node("episodic", "Task A")
    id2 = db.add_node("semantic", "Concept B")
    id3 = db.add_node("theme", "Domain C")
    db.add_edge(id1, id2, "CAUSAL_OF", weight=1.0)
    db.add_edge(id2, id3, "PART_OF", weight=0.8)

    engine = SpreadingActivation(db)
    print("Activating from Task A...")
    activated = engine.activate([(id1, 1.0)])
    for node in activated:
        print(f"Node: {node['content']} | Energy: {node['activated_energy']:.4f}")
