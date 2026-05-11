"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dht Federation ≡ Test
# 内涵 ≝ {Test, Dht, Federation}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDhtFederation)}
# 功能 ⊢ {Test_Dht, Dht_Federation, Federation_Init}
# =============================================================================

import asyncio
import os
import time

from organs.D_Gateway.organs.p2p_discovery import P2PDiscovery


async def test_dht_federation():
    print("🚀 Testing Global DHT Federation...")

    # 1. 启动种子节点 (Node A)
    # 40-char hex string (160-bit)
    node_a_id = "a" * 40
    node_a = P2PDiscovery(node_id=node_a_id, port=7421, broadcast_port=49153)
    node_a.start()
    print(f"  - Seed Node A ({node_a_id[:8]}) started on port 7421")

    try:
        # 2. 启动探测节点 (Node B)，设置 A 为引导节点
        os.environ["BOS_BOOTSTRAP_NODES"] = "127.0.0.1:49153"
        node_b_id = "b" * 40
        node_b = P2PDiscovery(node_id=node_b_id, port=7422, broadcast_port=49154)
        node_b.start()
        print(f"  - Peer Node B ({node_b_id[:8]}) started, probing A via DHT...")

        # 等待发现循环 (多给点时间)
        time.sleep(8)

        # 3. 检查 B 的路由表
        nodes = node_b.routing_table.all_nodes()
        print(f"  - Node B Routing Table Size: {len(nodes)}")

        found_a = any(n.node_id == node_a_id for n in nodes)
        if found_a:
            print("✅ SUCCESS: Node B discovered Seed A via DHT RPC!")
        else:
            print("❌ FAILURE: Node B could not find A.")

    finally:
        node_a.stop()
        node_b.stop()

if __name__ == "__main__":
    asyncio.run(test_dht_federation())
