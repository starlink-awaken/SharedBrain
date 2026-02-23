import os
import sys
import json
from typing import Any, Dict, List, Optional

from secure_sandbox import SecureSandbox

# Import GBNF validator
gbnf_validator = None
try:
    sys.path.append(os.path.join(root_dir, "08-infrastructure/02-systems/cortex/gbnf"))
    from gbnf_validator import GBNFValidator
    gbnf_validator = GBNFValidator()
except ImportError:
    pass  # Graceful degradation if GBNF not available

# Add project root to sys.path
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if root_dir not in sys.path:
    sys.path.append(root_dir)

class CodeModeSDK:
    """
    The SDK exposed to Agents in Code Mode.
    Every method call is intercepted by the Cedar S5 Risk Engine.
    """
    
    def __init__(self, actor: str = "@Unknown-Worker"):
        import importlib.util
        
        def load_module(name, path):
            spec = importlib.util.spec_from_file_location(name, path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module

        self.actor = actor
        from _brain.cedar import CedarEngine
        self.cedar = CedarEngine()
        
        # Load Matrix modules
        matrix_path = os.path.join(root_dir, "08-infrastructure/02-systems/matrix")
        if matrix_path not in sys.path:
            sys.path.append(matrix_path)
        self.graph_mod = load_module("graph_db", os.path.join(matrix_path, "graph_db.py"))
        self.activation_mod = load_module("spreading_activation", os.path.join(matrix_path, "spreading_activation.py"))
        
        self.db = self.graph_mod.MatrixGraphDB()
        self.matrix = self.activation_mod.SpreadingActivation(self.db)

        # GBNF validator for 100% JSON reliability
        self.validator = gbnf_validator

    def _audit(self, action: str, target: str):
        """Internal L4 Audit check."""
        assessment = self.cedar.assess(self.actor, action, target)
        if assessment["recommendation"] == "BLOCK":
            # Log violation to event_log via cedar's internal logic or direct write
            # For now, we raise a PermissionError
            raise PermissionError(f"L4 Governor blocked {action} on {target}. Warnings: {assessment['warnings']}")
        print(f"[L4_PERMIT] {self.actor} -> {action} on {target} (Score: {assessment['score']})")

    def recall(self, seed_id: str, depth: int = 2) -> List[Dict]:
        """Perform spreading activation search."""
        self._audit("read", f"matrix_graph/{seed_id}")
        return self.matrix.activate([(seed_id, 1.0)])

    def log_event(self, event_type: str, content: str, metadata: Dict = None):
        """Log a new event to the graph."""
        self._audit("write", f"event_log/{event_type}")
        return self.db.add_node("episodic", content, metadata=metadata)

    def add_relation(self, source_id: str, target_id: str, predicate: str):
        """Establish a new relation in the graph."""
        self._audit("write", f"matrix_edges/{predicate}")
        self.db.add_edge(source_id, target_id, predicate)

    def read_context(self, path: str) -> str:
        """Restricted read of context files."""
        self._audit("read", path)
        if not path.startswith("06-context/"):
            raise PermissionError("Access denied: Can only read from 06-context/")

        full_path = os.path.join(root_dir, path)
        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()

    def validate_json(self, json_str: str) -> Dict:
        """
        Validate JSON against GBNF grammar for 100% reliability.
        Returns: {"valid": bool, "error": str or None}
        """
        if not self.validator:
            # Fallback: basic JSON parse
            try:
                json.loads(json_str)
                return {"valid": True, "error": None}
            except json.JSONDecodeError as e:
                return {"valid": False, "error": str(e)}

        valid, error = self.validator.validate(json_str)
        return {"valid": valid, "error": error}

def execute_plan(script_content: str, actor: str = "@Worker-Carrier"):
    """
    Executes an agent's plan within the SecureSandbox and under L4 supervision.
    """
    sdk = CodeModeSDK(actor=actor)
    sandbox = SecureSandbox({"brain": sdk})
    
    print(f"🚀 CodeMode: Executing plan for {actor}...")
    result = sandbox.execute(script_content)
    
    if result["status"] == "success":
        # Process locals if needed or just return success
        return {"ok": True, "message": "Execution successful.", "vars": str(result["locals"])}
    else:
        print(f"❌ CodeMode Error: {result['message']}")
        return {"ok": False, "error": result["message"]}

if __name__ == "__main__":
    # Test safe plan
    safe_plan = """
node_id = brain.log_event("self_test", "Testing secure sandbox")
brain.add_relation(node_id, "root", "ASSOCIATED_WITH")
content = brain.read_context("06-context/INDEX.md")
"""
    print("\n--- Testing Safe Plan ---")
    res = execute_plan(safe_plan)
    print(json.dumps(res, indent=2))

    # Test blocked plan (accessing outside 06-context)
    blocked_plan = """
content = brain.read_context("SOUL.md")
"""
    print("\n--- Testing Blocked Plan (Path Violation) ---")
    res = execute_plan(blocked_plan)
    print(json.dumps(res, indent=2))
    
    # Test sandbox violation
    malicious_plan = """
import os
os.system("ls")
"""
    print("\n--- Testing Sandbox Violation (Import) ---")
    res = execute_plan(malicious_plan)
    print(json.dumps(res, indent=2))
