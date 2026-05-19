"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Spontaneous Refactoring ≡ Module
# 内涵 ≝ {Spontaneous, Refactoring}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, SpontaneousRefactoring)}
# 功能 ⊢ {Spontaneous_Refactoring, Init_Spontaneous, Validate_Refactoring}
# =============================================================================

"""
[RFC-023] Spontaneous Committee Refactoring Experiment.
Simulates a committee deliberation for refactoring the FactGraph module.
"""
import json

from organs.D_Governance.organs.committee import Committee, CommitteeRole


def run_experiment():
    print("🧠 [Experiment] Starting Spontaneous Committee Refactoring...")

    # 1. Create a specialized architecture committee
    committee = Committee(
        name="FactGraph Refactoring Board",
        purpose="Decide on modularization strategy for FactGraph core."
    )
    committee.add_role(CommitteeRole.prime())    # CTO
    committee.add_role(CommitteeRole.guardian()) # QA
    committee.add_role(CommitteeRole.forge())    # Tech Lead

    print(f"👥 Committee established: {', '.join(committee.role_names())}")

    # 2. Start Deliberation
    item = committee.deliberate(
        question="Should we extract CRDT logic from FactGraph into a separate 'CrdtEngine' class?",
        context="FactGraph is becoming too large (600+ lines). Modularization improves maintainability.",
        options=["Yes, fully extract", "No, keep it coupled", "Partial extraction (helper only)"]
    )

    # 3. Record Perspectives (Simulated LLM Role Outputs)
    perspectives = {
        "@Prime": "Supported. Decoupling CRDT logic allows us to reuse it for other D-Domains (e.g. D-Economy).",
        "@Guardian": "Approved, provided that existing unit tests remain at 100% pass rate. We need a clean migration path.",
        "@Forge": "Ready to implement. Extraction will take ~2 EU cycles. I recommend a separate 'crdt_engine.py'."
    }

    # 4. Final Decision
    committee.record_decision(
        result=item,
        decision="Yes, fully extract",
        rationale="Strong alignment between CTO reuse vision and Tech Lead implementation readiness. QA requirements noted.",
        perspectives=perspectives
    )

    # 5. Output Result
    log = committee.get_decision_log()
    print("\n✅ [Experiment] Deliberation Successful!")
    print(json.dumps(log, indent=2, ensure_ascii=False))

    # Save result to fact graph as a 'governance fact'
    try:
        from organs.D_Memory.organs.fact_graph import get_graph
        graph = get_graph()
        graph.add_fact(
            "FactGraph",
            "decision_to_refactor",
            "CrdtEngineExtraction",
            {"committee": committee.name, "decision": "Yes", "status": "approved"}
        )
        print("\n📥 Decision registered in FactGraph.")
    except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as e:
        print(f"\n⚠️ Could not register fact: {e}")

if __name__ == "__main__":
    run_experiment()
