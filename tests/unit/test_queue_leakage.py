from __future__ import annotations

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
# Test Queue Leakage ≡ Test
# 内涵 ≝ {Test, Queue, Leakage}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestQueueLeakage)}
# 功能 ⊢ {Test_Queue, Queue_Leakage, Leakage_Init}
# =============================================================================


from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import PersistenceProvider


def test_queue_leakage_step_1(bos_sandbox):
    db_path = str(bos_sandbox / "test.db")
    PersistenceProvider.get_async_queue(db_path)
    assert len(PersistenceProvider._async_queues) > 0


def test_queue_leakage_step_2():
    # If isolation works, this should be 0
    assert len(PersistenceProvider._async_queues) == 0
