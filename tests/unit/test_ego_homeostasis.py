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
# Test Ego Homeostasis ≡ Test
# 内涵 ≝ {Test, Ego, Homeostasis}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestEgoHomeostasis)}
# 功能 ⊢ {Test_Ego, Ego_Homeostasis, Homeostasis_Init}
# =============================================================================

from organs.D_Genesis.organs.ego_engine import EgoEngine


def test_ego_motivation_survive():
    """验证 EU 低于阈值时进入 SURVIVE 状态。"""
    engine = EgoEngine()
    state = {
        "eu_balance": 10.0,  # 低于 20.0
        "failed_tasks_count": 0,
        "load_factor": 0.1,
    }

    motivation = engine._evaluate_motivation(state)
    assert motivation == "SURVIVE"

    weight = engine.compute_intervention_weight(state)
    assert weight > 0.3  # 应有显著的干预权重


def test_ego_motivation_explore():
    """验证 EU 充足时进入 EXPLORE 状态。"""
    engine = EgoEngine()
    state = {
        "eu_balance": 250.0,  # 高于 200.0
        "failed_tasks_count": 0,
        "load_factor": 0.1,
    }

    motivation = engine._evaluate_motivation(state)
    assert motivation == "EXPLORE"

    weight = engine.compute_intervention_weight(state)
    assert weight < 0.1  # 干预权重应极低
