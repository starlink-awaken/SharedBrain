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
# Test Committee Hall ≡ Test
# 内涵 ≝ {Test, Committee, Hall}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestCommitteeHall)}
# 功能 ⊢ {Test_Committee, Committee_Hall, Hall_Init}
# =============================================================================

from organs.D_Governance.organs.committee_hall import RFC, CommitteeHall, RFCStatus


def test_committee_hall_initialization():
    """验证 CommitteeHall 初始化及核心角色。"""
    hall = CommitteeHall()
    assert hall is not None

    # 验证核心角色镜像是否存在
    role_names = hall.get_role_names()
    assert "@Builder" in role_names
    assert "@Devil" in role_names
    assert "@Sage" in role_names


def test_rfc_submission():
    """验证 RFC 提交协议。"""
    hall = CommitteeHall()

    rfc = RFC(
        title="Optimization of Distributed Cache",
        description="Switch from LRU to LFU for better hit rate in Swarm mode.",
        proposer="@Builder",
        domain="architecture",
        impact_level="medium",
    )

    rfc_id = hall.submit_rfc(rfc)
    assert rfc_id is not None

    stored_rfc = hall.get_rfc(rfc_id)
    assert stored_rfc.title == rfc.title
    assert stored_rfc.status == RFCStatus.DRAFT


def test_committee_deliberation_trigger():
    """验证审议流程的触发。"""
    hall = CommitteeHall()
    rfc = RFC(title="Test RFC", description="...", proposer="@Sage")
    rfc_id = hall.submit_rfc(rfc)

    # 启动审议
    hall.start_deliberation(rfc_id)

    stored_rfc = hall.get_rfc(rfc_id)
    assert stored_rfc.status == RFCStatus.DELIBERATING
