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
# Test Stimulated Sync ≡ Test
# 内涵 ≝ {Test, Stimulated, Sync}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestStimulatedSync)}
# 功能 ⊢ {Test_Stimulated, Stimulated_Sync, Sync_Init}
# =============================================================================

import asyncio
import socket

import pytest

from organs.D_Gateway.organs.p2p_discovery import P2PDiscovery, set_p2p
from organs.D_Memory.organs.fact_graph import FactGraph


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("", 0))
        return sock.getsockname()[1]


@pytest.mark.asyncio
@pytest.mark.xfail(reason="P2P broadcast hangs without real peers — needs network integration env", strict=False)
async def test_stimulated_sync_flow():
    """
    Test that add_fact triggers a broadcast.
    """
    # 1. Setup local P2P and Register Route
    from nucleus.Z_Microkernel.organs.uri_router import get_router

    router = get_router()
    p2p = P2PDiscovery(
        node_id="stim-sync-test",
        port=_find_free_port(),
        broadcast_port=_find_free_port(),
    )
    set_p2p(p2p)
    # Explicitly register because auto-discovery might not have happened in test env
    router.register("gateway", "p2p/broadcast", p2p.broadcast_facts)
    await p2p.start_async()
    await asyncio.sleep(0.2)

    # 2. Add a spy to dht.broadcast_facts
    original_broadcast = p2p.dht.broadcast_facts
    broadcast_called = asyncio.Event()

    async def mocked_broadcast(facts):
        print(f"\n[Spy] broadcast_facts called with {len(facts)} facts")
        broadcast_called.set()
        await original_broadcast(facts)

    p2p.dht.broadcast_facts = mocked_broadcast

    # 3. Trigger add_fact in a thread to avoid blocking the event loop
    loop = asyncio.get_running_loop()
    fg = FactGraph(db_path="data/db/organs/memory/test_sync.db", loop=loop)
    await loop.run_in_executor(None, fg.add_fact, "sync_test", "status", "active")

    # 4. Wait for broadcast (async task)
    try:
        await asyncio.wait_for(broadcast_called.wait(), timeout=2.0)
        print("✅ Stimulated Sync verified!")
    except TimeoutError:
        pytest.fail("Broadcast was not triggered by add_fact")
    finally:
        p2p.stop()
