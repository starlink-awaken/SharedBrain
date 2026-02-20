
import sys
import os
from pathlib import Path

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

# Mock some infrastructure for testing
os.environ["SHAREDBRAIN_INTERRUPT_INT0"] = "0"

from governance.standards.ils_core import get_ils, EventType, DecisionEnum

def test_ils_realization():
    ils = get_ils()
    print(f"ILS Version: {ils.version}")
    
    # 1. God Mode Bypass
    print("
[Test 1] God Mode Bypass")
    decision = ils.apply_governance("write", {"actor": "@Prime", "target_path": "SOUL.md"})
    print(f"Result: {'PASS' if decision.permitted else 'FAIL'}")
    assert decision.permitted == True
    
    # 2. Layer Alignment Enforcement (Worker L3 -> L0 SOUL.md)
    print("
[Test 2] Layer Alignment Enforcement")
    decision = ils.apply_governance("write", {
        "actor": "@worker-gemini", 
        "actor_layer": 3, 
        "target_path": str(root_dir / "SOUL.md"),
        "rfc_id": "RFC-TEST-001"
    })
    print(f"Result: {'PASS (Blocked)' if not decision.permitted else 'FAIL (Allowed)'}")
    print(f"Violations: {decision.constraints_violated}")
    assert "S4_layer_violation" in decision.constraints_violated
    
    # 3. Axiom Trace Enforcement (Missing RFC/Task ID)
    print("
[Test 3] Axiom Trace Enforcement")
    decision = ils.apply_governance("write", {
        "actor": "@worker-gemini", 
        "actor_layer": 4, 
        "target_path": "tests/temp.log"
    })
    print(f"Result: {'PASS (Blocked)' if not decision.permitted else 'FAIL (Allowed)'}")
    print(f"Violations: {decision.constraints_violated}")
    assert "S1_axiom_violation" in decision.constraints_violated

    # 4. Rule-R Overload
    print("
[Test 4] Rule-R Overload")
    # Simulate high load via environment or mock if needed, but here we just check if it logic exists
    # For this test, we'll manually check the _audit_rti if we can
    is_safe = ils._audit_rti({"priority": 2}) # Standard task
    print(f"Default RTI Audit: {'PASS' if is_safe else 'FAIL'}")
    
    print("
All realization tests completed.")

if __name__ == "__main__":
    try:
        test_ils_realization()
    except Exception as e:
        print(f"Test failed with error: {e}")
        sys.exit(1)
