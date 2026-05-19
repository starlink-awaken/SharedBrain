from __future__ import annotations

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
# Test Role Assignment ≡ Test
# 内涵 ≝ {Test, Role, Assignment}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestRoleAssignment)}
# 功能 ⊢ {Test_Role, Role_Assignment, Assignment_Init}
# =============================================================================
from organs.D_Execution.organs.intent_particle import IntentParticle, MetabolicStage
from organs.D_Execution.organs.semantic_orchestrator import SemanticOrchestrator


class _NoMatchMatcher:
    def match(self, particle):
        return None


class _MatchResult:
    def __init__(self, role_id):
        self.role_id = role_id


class _DirectMatchMatcher:
    def match(self, particle):
        return _MatchResult("architect-role")


def test_semantic_orchestrator_role_assignment_stays_pending_without_real_match():
    orchestrator = SemanticOrchestrator()
    orchestrator._matcher = _NoMatchMatcher()

    task = IntentParticle(
        intent="设计系统架构",
        required_capabilities=["architecture"],
        particle_type="intent",
        stage=MetabolicStage.DIGESTING,
    )

    assigned_task = orchestrator.assign_role(task)

    assert assigned_task.assigned_role is None
    assert assigned_task.assigned_worker == "PENDING_ASSIGNMENT"
    assert assigned_task.stage == MetabolicStage.DIGESTING
    assert assigned_task.context_snapshot["assignment_status"] == "pending"
    assert assigned_task.context_snapshot["assignment_failure_reason"] == "no_capability_match"


def test_semantic_orchestrator_role_assignment_absorbs_real_match():
    orchestrator = SemanticOrchestrator()
    orchestrator._matcher = _DirectMatchMatcher()

    task = IntentParticle(
        intent="设计系统架构",
        required_capabilities=["architecture"],
        particle_type="intent",
        stage=MetabolicStage.DIGESTING,
    )

    assigned_task = orchestrator.assign_role(task)

    assert assigned_task.assigned_role == "architect-role"
    assert assigned_task.stage == MetabolicStage.ABSORBED
    assert assigned_task.context_snapshot["assignment_status"] == "assigned"
