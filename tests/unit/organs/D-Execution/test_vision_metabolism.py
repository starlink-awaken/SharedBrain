"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Vision Metabolism ≡ Test
# 内涵 ≝ {Test, Vision, Metabolism}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestVisionMetabolism)}
# 功能 ⊢ {Test_Vision, Vision_Metabolism, Metabolism_Init}
# =============================================================================
from organs.D_Execution.organs.intent_particle import IntentParticle, MetabolicStage, VisionParticle


def test_vision_particle_creation():
    # Test creating a VISION type particle
    vision = VisionParticle(
        intent="实现一个全自动治理系统",
        stage=MetabolicStage.INGESTED
    )
    assert vision.particle_type == "vision"
    assert vision.id.startswith("VISION-")


def test_metabolic_stage_planning():
    # Test new PLANNING stage for vision decomposition
    particle = IntentParticle(
        intent="分解愿景",
        stage=MetabolicStage.PLANNING
    )
    assert particle.stage == MetabolicStage.PLANNING
