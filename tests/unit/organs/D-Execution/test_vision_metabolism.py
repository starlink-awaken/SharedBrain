import pytest
from organs.D_Execution.organs.intent_particle import IntentParticle, MetabolicStage

def test_vision_particle_creation():
    # Test creating a VISION type particle
    vision = IntentParticle(
        intent="实现一个全自动治理系统",
        particle_type="VISION",
        stage=MetabolicStage.INGESTED
    )
    assert vision.particle_type == "VISION"
    assert vision.id.startswith("VISION-")

def test_metabolic_stage_planning():
    # Test new PLANNING stage for vision decomposition
    particle = IntentParticle(
        intent="分解愿景",
        stage=MetabolicStage.PLANNING
    )
    assert particle.stage == MetabolicStage.PLANNING
