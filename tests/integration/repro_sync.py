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
# Repro Sync ≡ Module
# 内涵 ≝ {Repro, Sync}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, ReproSync)}
# 功能 ⊢ {Repro_Sync, Init_Repro, Validate_Sync}
# =============================================================================

import asyncio
import logging
import os
from pathlib import Path
from unittest.mock import patch

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.integration.bootstrap import ensure_project_root_on_sys_path

PROJECT_ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[2])

broadcast_called = None


async def side_effect(uri, params):
    print(f"  [DHT] P2PDiscovery.broadcast_facts called via GLOBAL patch! URI={uri}")
    if broadcast_called:
        broadcast_called.set()


async def run_test():
    global broadcast_called
    os.environ["BOS_ROOT"] = str(PROJECT_ROOT)
    logging.basicConfig(level=logging.INFO)
    print("--- [Standalone] Stimulated Sync Test ---")

    from nucleus.Z_Microkernel.organs.uri_router import get_router
    from organs.D_Gateway.organs.p2p_discovery import P2PDiscovery, get_p2p, set_p2p
    from organs.D_Memory.organs.fact_graph import FactGraph

    # 1. Setup Mock
    broadcast_called = asyncio.Event()
    patcher = patch.object(P2PDiscovery, "broadcast_facts", side_effect)
    patcher.start()

    # 2. Setup System
    router = get_router()
    p2p = get_p2p()
    set_p2p(p2p)
    # The registration might still fail if it's hitting a different Router class/singleton
    router.register("gateway", "p2p/broadcast", p2p.broadcast_facts)
    p2p.start()

    loop = asyncio.get_running_loop()
    fg = FactGraph(db_path="data/db/organs/memory/test_sync_repro.db", loop=loop)

    # 3. Action
    print("  Triggering add_fact...")
    await loop.run_in_executor(None, fg.add_fact, "standalone_test", "type", "repro")

    # 4. Wait
    try:
        # [PB-5] Wait a bit longer and more explicitly
        for _ in range(10):
            await asyncio.sleep(0.2)
            if broadcast_called.is_set():
                break

        await asyncio.wait_for(broadcast_called.wait(), timeout=1.0)
        print("✅ SUCCESS: Stimulated Sync verified.")
    except TimeoutError:
        print("❌ FAILURE: Broadcast not triggered.")
        raise SystemExit(1) from None
    finally:
        p2p.stop()
        patcher.stop()


if __name__ == "__main__":
    asyncio.run(run_test())
