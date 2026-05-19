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
# Test Session Stress ≡ Test
# 内涵 ≝ {Test, Session, Stress}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSessionStress)}
# 功能 ⊢ {Test_Session, Session_Stress, Stress_Init}
# =============================================================================

import asyncio
import time

import pytest

from nucleus.Z_Microkernel.infrastructure.session.session_manager import SessionManager


@pytest.mark.asyncio
async def test_session_manager_stress():
    """
    Stress test SessionManager to find bottlenecks.
    """
    sm = SessionManager(storage_path="data/db/core/test_sessions_stress.db")

    # 1. Stress Test: Multiple concurrent creations
    start_time = time.time()
    n = 100
    tasks = []
    for i in range(n):
        soul_data = {"identity": {"role_id": f"role_{i}"}, "traits": {"power": i}}
        tasks.append(asyncio.to_thread(sm.create_session, soul_data))

    session_ids = await asyncio.gather(*tasks)
    duration = (time.time() - start_time) * 1000
    avg_duration = duration / n
    print(
        f"\n[SessionStress] Created {n} sessions in {duration:.2f} ms (Avg: {avg_duration:.2f} ms/session)"
    )

    # 2. Stress Test: Multiple concurrent retrievals
    start_time = time.time()
    tasks = []
    for sid in session_ids:
        tasks.append(asyncio.to_thread(sm.get_current_role, sid))

    _ = await asyncio.gather(*tasks)
    duration = (time.time() - start_time) * 1000
    avg_duration = duration / n
    print(
        f"[SessionStress] Retrieved {n} sessions in {duration:.2f} ms (Avg: {avg_duration:.2f} ms/session)"
    )

    # 3. Stress Test: Multiple updates
    start_time = time.time()
    tasks = []
    for i, sid in enumerate(session_ids):
        tasks.append(asyncio.to_thread(sm.update_session_trait, sid, "power", i * 2))

    await asyncio.gather(*tasks)
    duration = (time.time() - start_time) * 1000
    avg_duration = duration / n
    print(
        f"[SessionStress] Updated {n} sessions in {duration:.2f} ms (Avg: {avg_duration:.2f} ms/session)"
    )


if __name__ == "__main__":
    asyncio.run(test_session_manager_stress())
