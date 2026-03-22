from __future__ import annotations

from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import PersistenceProvider


def test_queue_leakage_step_1(bos_sandbox):
    db_path = str(bos_sandbox / "test.db")
    PersistenceProvider.get_async_queue(db_path)
    assert len(PersistenceProvider._async_queues) > 0


def test_queue_leakage_step_2():
    # If isolation works, this should be 0
    assert len(PersistenceProvider._async_queues) == 0
