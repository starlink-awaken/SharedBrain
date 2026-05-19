"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Trigger Hitl Intervention ≡ Module
# 内涵 ≝ {Trigger, Hitl, Intervention}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, TriggerHitlIntervention)}
# 功能 ⊢ {Trigger_Hitl, Hitl_Intervention, Intervention_Init}
# =============================================================================

import importlib.util
from pathlib import Path

if __package__ in {None, ""}:
    _bootstrap_path = Path(__file__).with_name("bootstrap.py")
    _bootstrap_spec = importlib.util.spec_from_file_location("scripts_bootstrap", _bootstrap_path)
    assert _bootstrap_spec is not None
    assert _bootstrap_spec.loader is not None
    _bootstrap_module = importlib.util.module_from_spec(_bootstrap_spec)
    _bootstrap_spec.loader.exec_module(_bootstrap_module)
    ensure_project_root_on_sys_path = _bootstrap_module.ensure_project_root_on_sys_path
else:
    from .bootstrap import ensure_project_root_on_sys_path


def main():
    ensure_project_root_on_sys_path()
    from organs.D_Governance.organs.governance.emergency.human_in_the_loop import HumanInTheLoop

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
