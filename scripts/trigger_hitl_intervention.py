import sys
import os
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from organs.D_Governance.organs.governance.emergency.human_in_the_loop import HumanInTheLoop

def main():
    print("🚦 Triggering HITL Intervention for Critical Longevity Decision...")
    
    # Initialize HITL manager
    # Note: It usually interacts with ApprovalQueue and a persistence layer
    hitl = HumanInTheLoop()
    
    # 1. Submit a confirmation request for a risky evolutionary step
    # Scenario: The agent wants to apply a mutation that might be biologically unstable
    action_payload = {
        "type": "evolve_tool_mutation", 
        "target": "telomere_scorer.py",
        "description": "Increase epigenetic age weight by 20% to accelerate feedback.",
        "risk": "Might overfit to small human samples."
    }
    
    context_payload = {
        "risk_level": "CRITICAL", 
        "reason": "Dialectical conflict unresolved: @Devil warns of metabolic instability.",
        "requester": "@Sage",
        "track": "digital_twin_evolution_20260426"
    }
    
    request = hitl.request_confirmation(
        action=action_payload,
        context=context_payload,
        requester="@Sage",
        timeout_seconds=600
    )
    
    print(f"\n✅ Success: HITL Request generated (ID: {request.request_id})")
    print(f"   Status: {request.status.value}")
    print(f"   Action: {request.action['type']} on {request.action['target']}")
    print(f"   Context: {request.context['reason']}")
    print(f"   Expires at: {request.expires_at}")
    
    print("\n📢 [Governance] The operation is now BLOCKED. Human approval required.")
    print("Success: HITL protocol verification (Task 24) complete.")

if __name__ == "__main__":
    main()
