"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Summary: Integration tests for Phase 2 (P2P) and Phase 3 (AMM).
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Delta Core P2p Amm ≡ Test
# 内涵 ≝ {Test, Delta, Core, P2p, Amm}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDeltaCoreP2pAmm)}
# 功能 ⊢ {Test_Delta, Delta_Core, Core_Init}
# =============================================================================


import pytest

from nucleus.Z_Microkernel.engine.load_oracle import LoadOracle
from nucleus.Z_Microkernel.infrastructure.p2p.kademlia import KademliaRoutingTable, KNode
from nucleus.Z_Microkernel.infrastructure.p2p.transport import P2PTransport
from organs.D_Economy.organs.amm_controller import DynamicPricingEngine


class TestDistributedCore:
    def test_kademlia_routing(self):
        rt = KademliaRoutingTable("local_node")
        node1 = KNode("peer1", "127.0.0.1", 7422)
        rt.add_node(node1)
        nearest = rt.find_nearest_nodes("peer1_target", count=1)
        assert len(nearest) == 1
        assert nearest[0].node_id == "peer1"

    def test_amm_pricing_logic(self):
        price = DynamicPricingEngine.get_current_unit_price()
        # 负载 0.0 时单价为 1.0，负载 1.0 时单价为 3.0 (Base=1, Alpha=2)
        assert 1.0 <= price <= 3.0

        report = DynamicPricingEngine.get_market_report()
        assert "current_price" in report
        assert report["currency"] == "Nectar"

    @pytest.mark.asyncio
    async def test_p2p_transport_bind(self):
        transport = P2PTransport(port=7425)  # 使用非标准端口避免冲突
        await transport.start()
        # 简单验证 bind 成功
        assert transport._transport is not None
        await transport.stop()

    def test_load_oracle_sensing(self):
        load = LoadOracle.get_current_load()
        assert 0.0 <= load <= 1.0
        report = LoadOracle.get_load_report()
        assert "cpu_percent" in report
