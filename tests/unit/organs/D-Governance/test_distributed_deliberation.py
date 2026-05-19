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
# Test Distributed Deliberation ≡ Test
# 内涵 ≝ {Test, Distributed, Deliberation}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestDistributedDeliberation)}
# 功能 ⊢ {Test_Distributed, Distributed_Deliberation, Deliberation_Init}
# =============================================================================

from unittest.mock import AsyncMock, patch

import pytest

from organs.D_Governance.organs.committee_hall import RFC, CommitteeHall


@pytest.mark.asyncio
async def test_committee_request_remote_deliberation():
    """验证委员会是否能发起远程审议请求。"""
    hall = CommitteeHall()
    rfc = RFC(title="Distributed Consensus Upgrade", description="...", proposer="@Sage")
    rfc_id = hall.submit_rfc(rfc)

    # Mock Router.call 以截获跨节点调用
    with patch(
        "nucleus.Z_Microkernel.organs.uri_router.Router.call", new_callable=AsyncMock
    ) as mock_call:
        mock_call.return_value = {"status": "success"}

        # 发起远程审议
        await hall.request_remote_deliberation(rfc_id)

        # 验证是否调用了联邦路由
        # 预期：调用 bos://gateway/p2p/broadcast 将 RFC 发送给所有节点参与审议
        assert any("gateway/p2p/broadcast" in str(call) for call in mock_call.call_args_list)

        # 验证审计日志记录了该动作
        logs = hall.get_audit_logs(rfc_id)
        assert any("REMOTE_DELIBERATION_REQUESTED" in log["type"] for log in logs)
