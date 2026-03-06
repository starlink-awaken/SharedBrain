from organs.D_Execution.organs.intent_particle import IntentParticle, MetabolicStage
from organs.D_Execution.organs.semantic_orchestrator import SemanticOrchestrator


def test_semantic_orchestrator_role_assignment():
    orchestrator = SemanticOrchestrator()

    # Simulate a decomposed task that needs 'architecture' capability
    task = IntentParticle(
        intent="设计系统架构",
        required_capabilities=["architecture"],
        particle_type="intent",
        stage=MetabolicStage.DIGESTING
    )

    # Match worker/role for this task
    assigned_task = orchestrator.assign_role(task)

    assert assigned_task.assigned_role is not None
    # If no match in registry (expected in CI/unit test), it should differentiate a virtual role
    if "VIRTUAL" in assigned_task.assigned_role:
        assert "VIRTUAL" in assigned_task.assigned_role
        assert assigned_task.stage == MetabolicStage.ABSORBED
    else:
        # If it somehow matched
        assert "role" in assigned_task.assigned_role.lower() or "architect" in assigned_task.assigned_role.lower()
