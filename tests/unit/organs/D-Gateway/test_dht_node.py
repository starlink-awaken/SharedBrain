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
# Test Dht Node ≡ Test
# 内涵 ≝ {Test, Dht, Node}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestDhtNode)}
# 功能 ⊢ {Test_Dht, Dht_Node, Node_Init}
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
async def test_dht_rpc_ping():
    port1 = find_free_port()
    node1 = DHTNode("node1", "127.0.0.1", port1)

    # Start node1 in background
    task = asyncio.create_task(node1.start())
    await asyncio.sleep(0.1)  # Wait for server

    port2 = find_free_port()
    node2 = DHTNode("node2", "127.0.0.1", port2)

    res = await node2.call_rpc("127.0.0.1", port1, {"rpc": "PING"})
    assert res["status"] == "success"
    assert res["echo"] == "PONG"
    assert res["node_id"] == "node1"

    # Verify node1 added node2 to its routing table
    assert node1.routing_table.peer_count() == 1

    await node1.stop()
    task.cancel()


@pytest.mark.asyncio
async def test_dht_store_find_value():
    port1 = find_free_port()
    node1 = DHTNode("node1", "127.0.0.1", port1)
    task = asyncio.create_task(node1.start())
    await asyncio.sleep(0.1)

    port2 = find_free_port()
    node2 = DHTNode("node2", "127.0.0.1", port2)

    # Store value
    await node2.call_rpc("127.0.0.1", port1, {"rpc": "STORE", "key": "hello", "value": "world"})
    assert node1.data_store["hello"] == "world"

    # Find value
    res = await node2.call_rpc("127.0.0.1", port1, {"rpc": "FIND_VALUE", "key": "hello"})
    assert res["status"] == "success"
    assert res["value"] == "world"

    await node1.stop()
    task.cancel()


@pytest.mark.asyncio
async def test_dht_find_node():
    port1 = find_free_port()
    node1 = DHTNode("node1", "127.0.0.1", port1)
    task = asyncio.create_task(node1.start())
    await asyncio.sleep(0.1)

    # Add a peer to node1
    node1.routing_table.add_peer("peer_x", "1.2.3.4", 1234)

    node2 = DHTNode("node2", "127.0.0.1", find_free_port())
    res = await node2.call_rpc("127.0.0.1", port1, {"rpc": "FIND_NODE", "target_id": "peer_x"})

    assert res["status"] == "success"
    assert len(res["nodes"]) > 0
    assert res["nodes"][0]["peer_id"] == "peer_x"

    await node1.stop()
    task.cancel()
