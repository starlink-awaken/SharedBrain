import json


class TelemetryAggregator:
    def __init__(self, event_bus=None):
        self.event_bus = event_bus
        self.nodes = {}
        self.edges = []

    def handle_event(self, event):
        """
        Mock event handler to update the physics state graph.
        """
        if event.get("intent") == "TASK_CREATED":
            task_id = event.get("payload", {}).get("task_id")
            priority = event.get("payload", {}).get("priority", 1)
            self.nodes[task_id] = {"id": task_id, "type": "task", "mass": priority * 10}
        elif event.get("intent") == "AGENT_ASSIGNED":
            agent_id = event.get("sender")
            task_id = event.get("payload", {}).get("task_id")
            self.nodes[agent_id] = {"id": agent_id, "type": "agent", "mass": 5}
            self.edges.append({"source": agent_id, "target": task_id, "tension": 0.5})

    def get_state_graph(self) -> str:
        """
        Returns the current state as a JSON string.
        """
        return json.dumps({"nodes": list(self.nodes.values()), "edges": self.edges})
