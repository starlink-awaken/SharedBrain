import json
import time
import random

class TelemetryAggregator:
    def __init__(self, event_bus=None):
        self.event_bus = event_bus
        self.nodes = {}
        self.edges = []
        self.last_update = time.time()

    def handle_event(self, event):
        """
        Processes Hive events and updates the internal graph state (RFC-016).
        """
        intent = event.get("intent")
        sender = event.get("sender", "unknown")
        payload = event.get("payload", {})

        if intent == "TASK_CREATED":
            task_id = payload.get("task_id", f"task-{int(time.time())}")
            priority = payload.get("priority", 1)
            self.nodes[task_id] = {
                "id": task_id, 
                "name": f"Task: {task_id[:8]}",
                "type": "task", 
                "mass": priority * 10,
                "red_shift": 0.1,
                "last_pulse": time.time()
            }
        elif intent == "system_pulse":
            # Update all nodes with a heartbeat 'breathing' effect
            pulse_id = payload.get("pulse_id", 0)
            for node in self.nodes.values():
                node["red_shift"] = 0.1 + (random.random() * 0.2)
                node["last_pulse"] = time.time()
        elif intent == "system_patch_applied":
            gene_id = payload.get("gene_id")
            self.nodes[gene_id] = {
                "id": gene_id,
                "name": f"Patch: {gene_id}",
                "type": "defense",
                "mass": 20,
                "red_shift": 0.0, # High stability
                "last_pulse": time.time()
            }
            # Connect defense patch to system core
            self.edges.append({
                "source": "Brain-Core", 
                "target": gene_id, 
                "tension": 0.8,
                "type": "shield"
            })

    def get_state_graph(self) -> dict:
        """
        Returns the current state as a dictionary.
        """
        # Ensure base nodes exist
        if "Brain-Core" not in self.nodes:
            self.nodes["Brain-Core"] = {"id": "Brain-Core", "name": "SharedBrain Core", "type": "system", "mass": 50, "red_shift": 0.0}
        
        return {"nodes": list(self.nodes.values()), "edges": self.edges}
