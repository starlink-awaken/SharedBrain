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
# Test Omega Immunity Loop ≡ Test
# 内涵 ≝ {Test, Omega, Immunity, Loop}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOmegaImmunityLoop)}
# 功能 ⊢ {Test_Omega, Omega_Immunity, Immunity_Init}
# =============================================================================

from unittest.mock import AsyncMock, patch

import pytest

from organs.D_Genesis.organs.auto_healer import AutoHealer
from organs.D_Governance.organs.committee_hall import RFC, CommitteeHall


@pytest.mark.asyncio
async def test_omega_federated_healing_loop(tmp_path):
    """
    终极实验：验证全域联邦蜂群的主动自愈闭环。
    Node A (故障) -> Node B (审议/诊断) -> Swarm (免疫分发)
    """
    # 1. 模拟 Node A 产生的故障事实
    failure_pattern = "SyntaxError in core_router.py"
    target_file = tmp_path / "core_router.py"
    target_file.write_text("def route(): pass  # Broken indent mock")

    # 2. 模拟 Node B 的审议中枢
    hall = CommitteeHall()
    healer = AutoHealer()

    # 我们 Mock Router.call 来模拟跨节点通信
    with patch(
        "nucleus.Z_Microkernel.organs.uri_router.Router.call", new_callable=AsyncMock
    ) as mock_router:
        # 模拟联邦广播成功
        mock_router.return_value = {"status": "success"}

        # --- 步骤 A: Node B 接收到来自 Node A 的自愈请求 ---
        # 模拟调用 bos://gateway/swarm/heal
        {
            "source_node": "node-A",
            "failure_pattern": failure_pattern,
            "target_file": str(target_file),
        }

        # Node B 的 CommitteeHall 介入
        rfc = RFC(
            title=f"Repair: {failure_pattern}",
            description="Autonomous fix triggered by federation probe.",
            proposer="node-B:@Sage",
            domain="gateway",
            metadata={"target": str(target_file)},
        )
        rfc_id = hall.submit_rfc(rfc)
        hall.start_deliberation(rfc_id)

        # 模拟三角色快速达成共识
        hall.cast_vote(rfc_id, "@Builder", "approve", "Critical fix.")
        hall.cast_vote(rfc_id, "@Devil", "approve", "Verified safe.")
        hall.cast_vote(rfc_id, "@Sage", "approve", "Restoring connectivity.")

        assert hall.evaluate_rfc(rfc_id) is True

        # --- 步骤 B: 委员会通过后，启动 AutoHealer 生产级验证 ---
        # 模拟修复补丁生成 (Placeholder)
        fixed_code = "def route():\n    pass  # Corrected"

        # 运行异步自愈
        result = await healer.heal(failure_pattern, str(target_file), proposed_code=fixed_code)

        assert result["status"] == "success"
        assert "patch_applied" in result["action_taken"]

        # --- 步骤 C: 验证是否广播了“免疫事实” ---
        # 检查是否发起了对 bos://gateway/p2p/broadcast 的调用
        broadcast_calls = [
            c for c in mock_router.call_args_list if "gateway/p2p/broadcast" in str(c)
        ]
        assert len(broadcast_calls) > 0

        # 验证广播数据包含 healed_by 谓词
        fact = broadcast_calls[0].args[1]["facts"][0]
        assert fact["pred"] == "healed_by"
        assert fact["metadata"]["failure_pattern"] == failure_pattern
