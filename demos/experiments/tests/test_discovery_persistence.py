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
# Test Discovery Persistence ≡ Test
# 内涵 ≝ {Test, Discovery, Persistence}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDiscoveryPersistence)}
# 功能 ⊢ {Test_Discovery, Discovery_Persistence, Persistence_Init}
# =============================================================================

import os

from organs.D_Gateway.organs.dht_routing_table import DHTNode, DHTRoutingTable


def test_discovery_persistence():
    print("🚀 Testing Discovery Persistence (Cross-Process Simulation)...")

    db_file = "data/db/organs/gateway/discovery_test.db"
    if os.path.exists(db_file): os.remove(db_file)

    # 1. 模拟进程 A：发现了一个新节点
    rt_a = DHTRoutingTable(local_node_id="aaaa" * 10, db_path=db_file)
    new_node = DHTNode(node_id="cccc" * 10, host="1.2.3.4", port=7420)
    rt_a.add_node(new_node)
    print(f"  - Process A added node: {new_node.node_id[:8]}")

    # 2. 模拟进程 B：即使它没直接发现节点，也应该从 DB 看到
    rt_b = DHTRoutingTable(local_node_id="bbbb" * 10, db_path=db_file)
    nodes_b = rt_b.all_nodes()

    print(f"  - Process B sees {len(nodes_b)} nodes in DB")

    if len(nodes_b) == 1 and nodes_b[0].node_id == new_node.node_id:
        print("✅ SUCCESS: Process B successfully synced Node info via Persistent DB!")
    else:
        print("❌ FAILURE: Persistence sync failed.")

    if os.path.exists(db_file): os.remove(db_file)

if __name__ == "__main__":
    test_discovery_persistence()
