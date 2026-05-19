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
# Test Vision Decomposition ≡ Test
# 内涵 ≝ {Test, Vision, Decomposition}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestVisionDecomposition)}
# 功能 ⊢ {Test_Vision, Vision_Decomposition, Decomposition_Init}
# =============================================================================


import pytest

from organs.D_Execution.organs.intent_digestor import IntentDigestor
from organs.D_Execution.organs.intent_particle import VisionParticle


def test_vision_decomposition_via_meta_engine(bos_sandbox):
    """验证 VisionParticle 能被正确拆解为 4 阶段 Symphony 任务"""
    digestor = IntentDigestor()

    vision = VisionParticle(
        intent="实现一个全新的分布式缓存器官", vision_domain="Infra", estimated_eu=10.0
    )

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr("organs.D_Execution.organs.intent_digestor._MetaEngineClass", None)
        sub_particles = digestor.digest(vision)

    # 验证数量
    assert len(sub_particles) == 4

    # 验证意图前缀 (Symphony 阶段)
    intents = [p.intent for p in sub_particles]
    assert any("[Anchoring]" in i for i in intents)
    assert any("[Scaffolding]" in i for i in intents)
    assert any("[Implementation]" in i for i in intents)
    assert any("[Polishing]" in i for i in intents)

    # 验证依赖关系 (DAG)
    # Scaffolding 应该依赖 Anchoring
    p_arch = next(p for p in sub_particles if "[Anchoring]" in p.intent)
    p_scaf = next(p for p in sub_particles if "[Scaffolding]" in p.intent)
    assert p_arch.id in p_scaf.dependencies

    # 验证根 ID 继承
    for p in sub_particles:
        assert p.root_id == vision.id
        assert p.parent_id == vision.id


if __name__ == "__main__":
    pytest.main([__file__])
