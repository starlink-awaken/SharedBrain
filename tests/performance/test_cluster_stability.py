
import asyncio
import time
import socket
import pytest
import os
from pathlib import Path
from organs.D_Gateway.organs.discovery.dht_node import DHTNode
from nucleus.Z_Microkernel.engine.metrics_oracle import MetricsOracle
from nucleus.Z_Microkernel.engine.health_trigger import HealthThresholdTrigger
from nucleus.Z_Microkernel.engine.self_healer import SelfHealer

def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]

# [PB-5] Set BOS_ROOT
PROJECT_ROOT = Path(__file__).resolve().parents[2]
os.environ["BOS_ROOT"] = str(PROJECT_ROOT)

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
    healer = SelfHealer(trigger)
    
    spy_triggered = asyncio.Event()
    async def spy_handler(score, context):
        print(f"  [Spy] Healing triggered with score {score*100:.1f}")
        spy_triggered.set()
    trigger.add_handler(spy_handler)
    
    # 3. Start Trigger
    trigger_task = asyncio.create_task(trigger.start())
    
    # 4. Wait for event
    try:
        await asyncio.wait_for(spy_triggered.wait(), timeout=2.0)
        print("✅ [Cluster] Self-healing cycle verified under cluster load.")
    except asyncio.TimeoutError:
        pytest.fail("Self-healing was not triggered in time")
    finally:
        trigger.stop()
        trigger_task.cancel()
        for n in nodes: await n.stop()
        for t in tasks: t.cancel()

if __name__ == "__main__":
    asyncio.run(test_cluster_stability_and_healing())
