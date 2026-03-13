"""
---
Type: Test
Status: ACTIVE
Version: 0.1.0
Owner: '@Copilot'
Layer: Z-Microkernel
Summary: Extra reliability tests for SynapseRegistry — concurrency, heartbeat,
         quarantine lifecycle, capability lookup, persistence, and duplicate registration
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

import sqlite3
import threading
import time

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Synapse Registry Extra ≡ Test
# 内涵 ≝ {Test, Synapse, Registry, Extra}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseRegistryExtra)}
# 功能 ⊢ {Test_Synapse, Synapse_Registry, Registry_Init}
# =============================================================================
from contextlib import closing

import pytest

from nucleus.interfaces.synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt
from nucleus.Z_Microkernel.mesh.synapse.registry import (
    SynapseRegistry,
    SynapseStatus,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class _MockWorker(ISynapseWorker):
    """Minimal ISynapseWorker stub."""

    def __init__(
        self,
        caps: list[str],
        cost: str = "low",
        max_eu: float = 100.0,
        mode: str = "active",
    ) -> None:
        self._caps = caps
        self._cost = cost
        self._max_eu = max_eu
        self._mode = mode

    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=self._caps,
            cost_class=self._cost,
            mode=self._mode,
            max_eu_budget=self._max_eu,
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        return Receipt(envelope_id=envelope.id, estimated_eu=1.0)

    def heartbeat(self) -> dict:
        return {"healthy": True}


@pytest.fixture
def registry():
    """In-memory registry (fast, no temp file needed for non-persistence tests)."""
    return SynapseRegistry(db_path=":memory:")


@pytest.fixture
def file_registry(tmp_path):
    """File-backed registry for persistence tests."""
    db = str(tmp_path / "synapse.db")
    return SynapseRegistry(db_path=db), db


# ---------------------------------------------------------------------------
# 1. Concurrent registration of 10 workers → no corruption
# ---------------------------------------------------------------------------


def test_concurrent_registration_no_corruption(registry: SynapseRegistry) -> None:
    """10 threads each registering a unique worker must all succeed without corruption."""
    results: list[str] = []
    errors: list[Exception] = []
    lock = threading.Lock()

    def register_worker(n: int) -> None:
        try:
            worker = _MockWorker([f"cap_{n}"], cost="low")
            sid = registry.register(worker)
            with lock:
                results.append(sid)
        except Exception as exc:  # noqa: BLE001
            with lock:
                errors.append(exc)

    threads = [threading.Thread(target=register_worker, args=(i,)) for i in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=10)

    assert not errors, f"Registration errors: {errors}"
    assert len(results) == 10, f"Expected 10 registered IDs, got {len(results)}"
    # All IDs must be unique
    assert len(set(results)) == 10, "Duplicate synapse IDs detected"


# ---------------------------------------------------------------------------
# 2. Health-check heartbeat updates last_seen timestamp
# ---------------------------------------------------------------------------


def test_heartbeat_updates_last_seen(registry: SynapseRegistry) -> None:
    """update_heartbeat() must bump last_heartbeat to a value >= registered_at."""
    worker = _MockWorker(["nlp"])
    sid = registry.register(worker)

    record_before = registry.get_synapse(sid)
    old_hb = record_before.last_heartbeat

    # Ensure measurable time delta
    time.sleep(0.05)

    result = registry.update_heartbeat(sid)
    assert result is True

    record_after = registry.get_synapse(sid)
    assert record_after.last_heartbeat > old_hb, (
        "last_heartbeat must increase after update_heartbeat()"
    )


# ---------------------------------------------------------------------------
# 3. Quarantine: quarantined worker is excluded from discover()
# ---------------------------------------------------------------------------


def test_quarantine_excludes_worker_from_discovery(registry: SynapseRegistry) -> None:
    """A quarantined worker must not appear in discover() results."""
    good = _MockWorker(["search"])
    bad = _MockWorker(["search"])
    good_id = registry.register(good)
    bad_id = registry.register(bad)

    # Both visible before quarantine
    found = registry.discover(required_capabilities=["search"])
    ids_found = {r.synapse_id for r in found}
    assert good_id in ids_found
    assert bad_id in ids_found

    # Quarantine one
    quarantined = registry.quarantine_synapse(bad_id)
    assert quarantined is True

    found_after = registry.discover(required_capabilities=["search"])
    ids_after = {r.synapse_id for r in found_after}
    assert good_id in ids_after
    assert bad_id not in ids_after, "Quarantined worker must be excluded from discovery"


# ---------------------------------------------------------------------------
# 4. Unquarantine: worker returns to active pool via update_heartbeat
# ---------------------------------------------------------------------------


def test_unquarantine_via_heartbeat_returns_worker_to_active_pool(
    registry: SynapseRegistry,
) -> None:
    """After quarantine, calling update_heartbeat() restores HEALTHY status."""
    worker = _MockWorker(["vision"])
    sid = registry.register(worker)

    registry.quarantine_synapse(sid)
    record = registry.get_synapse(sid)
    assert record.status == SynapseStatus.OFFLINE

    # Simulate re-activation via heartbeat
    restored = registry.update_heartbeat(sid)
    assert restored is True

    record_after = registry.get_synapse(sid)
    assert record_after.status == SynapseStatus.HEALTHY, (
        "Worker must be HEALTHY again after update_heartbeat() from OFFLINE state"
    )


# ---------------------------------------------------------------------------
# 5. Capability-based lookup returns only workers with matching caps
# ---------------------------------------------------------------------------


def test_capability_lookup_filters_correctly(registry: SynapseRegistry) -> None:
    """discover(required_capabilities=['code']) must exclude workers lacking 'code'."""
    code_worker = _MockWorker(["llm", "code"])
    llm_only = _MockWorker(["llm"])
    vision_worker = _MockWorker(["vision"])

    code_id = registry.register(code_worker)
    llm_id = registry.register(llm_only)
    vis_id = registry.register(vision_worker)

    results = registry.discover(required_capabilities=["code"])
    result_ids = {r.synapse_id for r in results}

    assert code_id in result_ids, "Worker with 'code' capability must be returned"
    assert llm_id not in result_ids, "Worker without 'code' must not appear"
    assert vis_id not in result_ids, "Vision worker must not appear in code search"


# ---------------------------------------------------------------------------
# 6. SQLite persistence: register → close → reopen → worker still present
# ---------------------------------------------------------------------------


def test_sqlite_persistence_survives_restart(tmp_path) -> None:
    """A registered synapse must still appear in a freshly opened registry on same DB."""
    db_path = str(tmp_path / "persist_test.db")

    # Phase 1: register
    r1 = SynapseRegistry(db_path=db_path)
    worker = _MockWorker(["persistence"])
    sid = r1.register(worker)

    # Confirm it's healthy in DB
    with closing(sqlite3.connect(db_path)) as conn:
        row = conn.execute(
            "SELECT status FROM synapses WHERE synapse_id = ?", (sid,)
        ).fetchone()
    assert row is not None, "Row must exist in DB immediately after register()"
    assert row[0] == SynapseStatus.HEALTHY.value

    # Phase 2: "restart" — open fresh registry against same DB file
    r2 = SynapseRegistry(db_path=db_path)
    # The row should be loaded (as OFFLINE — needs_reregistration) from DB
    offline_workers = r2.get_offline_workers()
    offline_ids = [w.synapse_id for w in offline_workers]
    assert sid in offline_ids, (
        f"Synapse {sid} must be found as an offline worker after restart. "
        f"Offline IDs: {offline_ids}"
    )


# ---------------------------------------------------------------------------
# 7. Duplicate worker_id registration updates existing record
# ---------------------------------------------------------------------------


def test_duplicate_worker_id_updates_existing_record(registry: SynapseRegistry) -> None:
    """Re-registering with the same worker_id must update the record, not duplicate it."""
    worker_a = _MockWorker(["nlp"], cost="low")
    worker_b = _MockWorker(["nlp", "code"], cost="medium")

    fixed_id = "worker-fixed-id-001"
    sid_a = registry.register(worker_a, worker_id=fixed_id)
    assert sid_a == fixed_id

    # Count entries before
    count_before = len(registry.list_synapses())

    # Re-register with same ID but different AgentCard
    sid_b = registry.register(worker_b, worker_id=fixed_id)
    assert sid_b == fixed_id, "Re-registering with same ID must return the same ID"

    count_after = len(registry.list_synapses())
    # Should not grow (upsert / replace, not append)
    assert count_after == count_before, (
        f"Re-registering duplicate worker_id must not add a new row "
        f"(before={count_before}, after={count_after})"
    )

    # Verify the record reflects the new AgentCard
    record = registry.get_synapse(fixed_id)
    assert record is not None
    assert "code" in record.agent_card.capabilities, (
        "Capabilities must reflect the latest registration"
    )
