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
# Test Vision Decomposition ≡ Test
# 内涵 ≝ {Test, Vision, Decomposition}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestVisionDecomposition)}
# 功能 ⊢ {Test_Vision, Vision_Decomposition, Decomposition_Init}
# =============================================================================

from organs.D_Execution.organs.intent_particle import MetabolicStage, VisionParticle
from organs.D_Execution.organs.vision_metabolizer import VisionMetabolizer


def test_vision_decomposition_to_dag():
    metabolizer = VisionMetabolizer()
    vision = VisionParticle(
        intent="实现一个具有 Web 界面的天气查询工具",
        stage=MetabolicStage.INGESTED
    )

    # Decompose vision into sub-tasks (IntentParticles)
    tasks = metabolizer.decompose(vision)

    assert len(tasks) > 0
    # Should contain core phases of Symphony
    task_intents = [t.intent.lower() for t in tasks]
    assert any("architecture" in ti or "架构" in ti or "system" in ti for ti in task_intents)

    # Verify root_id linkage
    for t in tasks:
        assert t.root_id == vision.id
        assert t.parent_id == vision.id
