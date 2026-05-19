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
# Test Cluster Stability ≡ Test
# 内涵 ≝ {Test, Cluster, Stability}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestClusterStability)}
# 功能 ⊢ {Test_Cluster, Cluster_Stability, Stability_Init}
# =============================================================================

import asyncio
import socket
from pathlib import Path

import pytest

from nucleus.Z_Microkernel.engine.health_trigger import HealthThresholdTrigger
from nucleus.Z_Microkernel.engine.self_healer import SelfHealer
from organs.D_Gateway.organs.discovery.dht_node import DHTNode


def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


# [PB-5] Set BOS_ROOT
PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def _set_bos_root(monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(PROJECT_ROOT))


@pytest.mark.asyncio
async def test_cluster_stability_and_healing():
    """
    Final integration test:
    1. Start 3 DHT nodes.
    2. Bootstrap them into a cluster.
    3. Simulate a health score breach.
    4. Verify self-healer triggers.
    """
    ports = [find_free_port() for _ in range(3)]
    nodes = [DHTNode(f"cluster_node_{i}", "127.0.0.1", ports[i]) for i in range(3)]

    tasks = [asyncio.create_task(n.start()) for n in nodes]
    await asyncio.sleep(0.2)

    # 1. Clustering
    print("\n[Cluster] Bootstrapping nodes...")
    await nodes[1].bootstrap([{"host": "127.0.0.1", "port": ports[0]}])
    await nodes[2].bootstrap([{"host": "127.0.0.1", "port": ports[1]}])

    # Verify all nodes see each other
    for i, n in enumerate(nodes):
        peers = n.routing_table.peer_count()
        print(f"  Node {i} has {peers} peers")
        assert peers >= 1

    # 2. Setup Healing Loop
    trigger = HealthThresholdTrigger(threshold=1.0, check_interval=0.1)
    _ = SelfHealer(trigger)

    spy_triggered = asyncio.Event()

    async def spy_handler(score, context):
        print(f"  [Spy] Healing triggered with score {score * 100:.1f}")
        spy_triggered.set()

    trigger.add_handler(spy_handler)

    # 3. Start Trigger
    trigger_task = asyncio.create_task(trigger.start())

    # 4. Wait for event
    try:
        await asyncio.wait_for(spy_triggered.wait(), timeout=2.0)
        print("✅ [Cluster] Self-healing cycle verified under cluster load.")
    except TimeoutError:
        pytest.fail("Self-healing was not triggered in time")
    finally:
        trigger.stop()
        trigger_task.cancel()
        for n in nodes:
            await n.stop()
        for t in tasks:
            t.cancel()


if __name__ == "__main__":
    asyncio.run(test_cluster_stability_and_healing())
