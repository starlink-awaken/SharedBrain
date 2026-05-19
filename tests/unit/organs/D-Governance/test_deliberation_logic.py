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
# Test Deliberation Logic ≡ Test
# 内涵 ≝ {Test, Deliberation, Logic}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestDeliberationLogic)}
# 功能 ⊢ {Test_Deliberation, Deliberation_Logic, Logic_Init}
# =============================================================================

from organs.D_Governance.organs.committee_hall import RFC, CommitteeHall, DecisionMode, RFCStatus


def test_cast_vote_and_audit_log():
    """验证投票机制与审计日志。"""
    hall = CommitteeHall()
    rfc = RFC(title="Test Vote", description="...", proposer="@Builder")
    rfc_id = hall.submit_rfc(rfc)
    hall.start_deliberation(rfc_id)

    # 角色投票
    hall.cast_vote(rfc_id, "@Builder", "approve", "Technically sound.")
    hall.cast_vote(rfc_id, "@Devil", "reject", "Too risky for current epoch.")

    stored_rfc = hall.get_rfc(rfc_id)
    assert stored_rfc.votes["@Builder"] == "approve"
    assert stored_rfc.perspectives["@Devil"] == "Too risky for current epoch."

    # 检查审计日志
    logs = hall.get_audit_logs(rfc_id)
    assert len(logs) >= 2
    assert "Technically sound." in str(logs)


def test_evaluate_rfc_consensus_mode():
    """验证共识模式（全员通过）。"""
    hall = CommitteeHall()
    rfc = RFC(title="Consensus RFC", description="...", proposer="@Sage")
    rfc_id = hall.submit_rfc(rfc)
    hall.start_deliberation(rfc_id)

    hall.cast_vote(rfc_id, "@Builder", "approve", "OK")
    hall.cast_vote(rfc_id, "@Devil", "approve", "OK")
    hall.cast_vote(rfc_id, "@Sage", "approve", "OK")

    # 执行评估
    result = hall.evaluate_rfc(rfc_id, mode=DecisionMode.CONSENSUS)
    assert result is True
    assert hall.get_rfc(rfc_id).status == RFCStatus.APPROVED


def test_evaluate_rfc_consensus_failure():
    """验证共识失败（一票否决）。"""
    hall = CommitteeHall()
    rfc = RFC(title="Failing RFC", description="...", proposer="@Builder")
    rfc_id = hall.submit_rfc(rfc)
    hall.start_deliberation(rfc_id)

    hall.cast_vote(rfc_id, "@Builder", "approve", "OK")
    hall.cast_vote(rfc_id, "@Devil", "reject", "NO")  # Veto
    hall.cast_vote(rfc_id, "@Sage", "approve", "OK")

    result = hall.evaluate_rfc(rfc_id, mode=DecisionMode.CONSENSUS)
    assert result is False
    assert hall.get_rfc(rfc_id).status == RFCStatus.REJECTED
