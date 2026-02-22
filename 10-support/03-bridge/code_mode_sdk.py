import os
import sys
from typing import Any, Dict, List
import importlib.util

# Add necessary paths
sys.path.append(os.getcwd())

class CodeModeSDK:
    """The SDK exposed to Agents in Code Mode."""
    
    def __init__(self):
        from _brain.cedar import CedarEngine
        from 08_infrastructure.02_systems.matrix.graph_db import MatrixGraphDB
        from 08_infrastructure.02_systems.matrix.spreading_activation import SpreadingActivation
        
        self.cedar = CedarEngine()
        self.db = MatrixGraphDB()
        self.matrix = SpreadingActivation(self.db)

    def recall(self, seed_id: str, depth: int = 2) -> List[Dict]:
        """Perform spreading activation search."""
        return self.matrix.activate([(seed_id, 1.0)])

    def log_event(self, event_type: str, content: str, metadata: Dict = None):
        """Log a new event to the graph."""
        return self.db.add_node("episodic", content, metadata=metadata)

    def find_symbol(self, pattern: str) -> List[Dict]:
        """Mock implementation of symbolic search (integrates with Serena/LSP later)."""
        # For now, searching local files
        return [{"id": "mock_symbol_1", "name": pattern, "file": "mock.py"}]

def execute_plan(script_content: str):
    """Safely (well, relatively) execute the agent's plan."""
    # This is where we would implement the L4 sandbox and governor checks
    sdk = CodeModeSDK()
    local_vars = {"brain": sdk}
    try:
        exec(script_content, {"__builtins__": {}}, local_vars)
        return {"status": "success", "result": "Execution complete."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    # Example script an agent might send
    plan = """
node_id = brain.log_event("task_execution", "Implementing Code Mode SDK")
related = brain.recall(node_id, depth=1)
print(f"Logged {node_id}, found {len(related)} related items.")
"""
    # Note: print would fail because we stripped builtins, 
    # but in a real scenario we would provide a specialized log tool.
    print("Executing mock plan...")
    # For testing, we'll allow print
    exec(plan, {"brain": CodeModeSDK(), "print": print})
