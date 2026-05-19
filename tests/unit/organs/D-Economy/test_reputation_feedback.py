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
# Test Reputation Feedback ≡ Test
# 内涵 ≝ {Test, Reputation, Feedback}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestReputationFeedback)}
# 功能 ⊢ {Test_Reputation, Reputation_Feedback, Feedback_Init}
# =============================================================================

from organs.D_Economy.organs.reputation_ledger import ReputationLedger


def test_reputation_feedback_sigmoid(tmp_path):
    """验证点赞/踩通过 Sigmoid 启发式公式对声誉产生的真实影响。"""
    db_path = tmp_path / "rep.db"
    ledger = ReputationLedger(db_path=str(db_path))

    # 模拟一个默认节点 (默认分数通常是 0.5 或第一次正反馈后的 0.55)
    node_id = "agent-x"

    # 第一次点赞
    rep1 = ledger.apply_feedback(node_id, is_positive=True)
    assert rep1 > 0.5

    # 再次点赞，应该继续上升，但幅度应该缩小 (由于 0.15 * p * (1-p))
    rep2 = ledger.apply_feedback(node_id, is_positive=True)
    assert rep2 > rep1

    # 踩一脚，分数应该下降
    rep3 = ledger.apply_feedback(node_id, is_positive=False)
    assert rep3 < rep2

    # 确保没有越界
    assert 0.0 < rep3 < 1.0
