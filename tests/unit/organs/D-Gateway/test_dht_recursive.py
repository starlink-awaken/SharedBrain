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
# Test Dht Recursive ≡ Test
# 内涵 ≝ {Test, Dht, Recursive}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestDhtRecursive)}
# 功能 ⊢ {Test_Dht, Dht_Recursive, Recursive_Init}
# =============================================================================

import asyncio
import socket

import pytest

from organs.D_Gateway.organs.discovery.dht_node import DHTNode


def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


@pytest.mark.asyncio
async def test_dht_recursive_discovery():
    """
    Test a chain of nodes: node1 -> node2 -> node3.
    node3 should be able to find node1 by bootstrapping from node2.
    """
    p1, p2, p3 = find_free_port(), find_free_port(), find_free_port()

    n1 = DHTNode("node1", "127.0.0.1", p1)
    n2 = DHTNode("node2", "127.0.0.1", p2)
    n3 = DHTNode("node3", "127.0.0.1", p3)

    t1 = asyncio.create_task(n1.start())
    t2 = asyncio.create_task(n2.start())
    t3 = asyncio.create_task(n3.start())
    await asyncio.sleep(0.1)

    # 1. n2 joins n1
    await n2.bootstrap([{"host": "127.0.0.1", "port": p1}])
    assert n2.routing_table.peer_count() == 1

    # 2. n3 joins n2
    await n3.bootstrap([{"host": "127.0.0.1", "port": p2}])

    # 3. Verify n3 discovered n1 recursively
    assert n3.routing_table.peer_count() >= 2
    all_peers = [p["peer_id"] for p in n3.routing_table.get_all_peers()]
    assert "node1" in all_peers
    assert "node2" in all_peers
    print(f"\n[DHT] Recursive discovery success! n3 peers: {all_peers}")

    await n1.stop()
    t1.cancel()
    await n2.stop()
    t2.cancel()
    await n3.stop()
    t3.cancel()
