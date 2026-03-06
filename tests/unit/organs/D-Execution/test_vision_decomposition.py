import pytest
from organs.D_Execution.organs.intent_particle import IntentParticle, MetabolicStage, VisionParticle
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
