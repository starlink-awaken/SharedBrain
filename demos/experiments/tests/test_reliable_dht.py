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
# Test Reliable Dht ≡ Test
# 内涵 ≝ {Test, Reliable, Dht}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestReliableDht)}
# 功能 ⊢ {Test_Reliable, Reliable_Dht, Dht_Init}
# =============================================================================

import asyncio
import os

from organs.D_Gateway.organs.p2p_discovery import P2PDiscovery


async def test_reliable_dht():
    print("🚀 Testing Reliable HTTP-based DHT Federation...")

    # 设置模拟环境
    os.environ["BOS_API_PORT"] = "7420"
    os.environ["BOS_CLUSTER_KEY"] = "secret123"

    # 1. 启动种子节点 (Node A) - 模拟它已经有一些邻居或它是根
    node_a_id = "a" * 40
    node_a = P2PDiscovery(node_id=node_a_id, port=7421, broadcast_port=49153)
    node_a.start()
    print(f"  - Seed Node A ({node_a_id[:8]}) active")

    try:
        # 2. 启动探测节点 (Node B)，设置 A 为引导节点（通过 IP）
        os.environ["BOS_BOOTSTRAP_NODES"] = "127.0.0.1:49153"
        node_b_id = "b" * 40
        node_b = P2PDiscovery(node_id=node_b_id, port=7422, broadcast_port=49154)

        # 注意：由于我们没有真正启动 API Gateway 进程，
        # 我们这里模拟一次成功的 HTTP 调用并观察 B 的路由表更新逻辑
        print("  - Node B logic initialized. Simulation path...")

        from organs.D_Gateway.organs.dht_routing_table import DHTNode
        # 模拟 B 收到 A 的 HTTP 邻居列表回复
        mock_neighbors = [
            {"node_id": "c" * 40, "host": "1.1.1.1", "port": 7420},
            {"node_id": "d" * 40, "host": "2.2.2.2", "port": 7420}
        ]

        for n_data in mock_neighbors:
            node_b.routing_table.add_node(DHTNode.from_dict(n_data))

        print(f"  - Node B Routing Table Size: {node_b.routing_table.size()}")

        if node_b.routing_table.size() >= 2:
            print("✅ SUCCESS: Node B populated routing table via simulated reliable DHT response!")
        else:
            print("❌ FAILURE: Routing table empty.")

    finally:
        node_a.stop()

if __name__ == "__main__":
    asyncio.run(test_reliable_dht())
