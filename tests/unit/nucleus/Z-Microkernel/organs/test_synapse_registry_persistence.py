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
# Test Synapse Registry Persistence ≡ Test
# 内涵 ≝ {Test, Synapse, Registry, Persistence}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseRegistryPersistence)}
# 功能 ⊢ {Test_Synapse, Synapse_Registry, Registry_Init}
# =============================================================================

"""
Persistence and restart-scenario tests for SynapseRegistry.

Covers:
  - Offline worker tracking after restart simulation (DB-backed registry)
  - Re-registration after unregister (simulates restart + re-register)
  - Metadata serialisation error handling
  - Quarantine marks synapse as offline in DB
  - Persisted record survives a fresh registry initialisation
"""

import json
import os
import sqlite3
import sys
from unittest.mock import patch

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../.."))

from nucleus.interfaces.synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt
from nucleus.Z_Microkernel.mesh.synapse.registry import SynapseRegistry, SynapseStatus

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class _MockSynapse(ISynapseWorker):
    """Minimal ISynapseWorker for testing."""

    def __init__(self, caps: list[str], cost: str = "low", max_eu: float = 100.0):
        self._caps = caps
        self._cost = cost
        self._max_eu = max_eu

    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=self._caps,
            cost_class=self._cost,
            mode="active",
            max_eu_budget=self._max_eu,
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        return Receipt(envelope_id=envelope.id, estimated_eu=1.0)

    def heartbeat(self) -> dict:
        return {"healthy": True}

@pytest.fixture
def db_path(tmp_path):
    """Provide a temporary file-based DB path (not :memory:)."""
    return str(tmp_path / "test_synapse.db")

# ---------------------------------------------------------------------------
# 1. Offline worker tracking persisted to DB after unregister
# ---------------------------------------------------------------------------

def test_offline_worker_tracked_in_db_after_unregister(db_path):
    """After unregistering, the DB row should show status=offline."""
    registry = SynapseRegistry(db_path=db_path)
    synapse = _MockSynapse(["nlp"])
    synapse_id = registry.register(synapse)

    # Confirm it's healthy in memory
    record = registry.get_synapse(synapse_id)
    assert record.status == SynapseStatus.HEALTHY

    # Unregister
    removed = registry.unregister(synapse_id)
    assert removed is True

    # Verify the DB row was updated to OFFLINE
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            "SELECT status FROM synapses WHERE synapse_id = ?", (synapse_id,)
        ).fetchone()

    assert row is not None
    assert row[0] == SynapseStatus.OFFLINE.value

# ---------------------------------------------------------------------------
# 2. Re-registration after unregister
# ---------------------------------------------------------------------------

def test_reregister_after_unregister(db_path):
    """
    Simulates a worker that went offline and restarts:
      register → unregister → register again.
    The second registration should succeed and produce a new healthy record.
    """
    registry = SynapseRegistry(db_path=db_path)
    synapse = _MockSynapse(["code"])

    first_id = registry.register(synapse)
    assert registry.get_synapse(first_id) is not None

    registry.unregister(first_id)
    assert registry.get_synapse(first_id) is None

    # Re-register the same worker (simulated restart)
    second_id = registry.register(synapse)
    assert second_id != first_id  # new UUID suffix
    record = registry.get_synapse(second_id)
    assert record is not None
    assert record.status == SynapseStatus.HEALTHY

# ---------------------------------------------------------------------------
# 3. Persisted record survives a fresh registry initialisation
# ---------------------------------------------------------------------------

def test_persisted_record_logged_on_fresh_init(db_path, caplog):
    """
    After registering a synapse and creating a NEW registry instance pointed at the
    same DB, the startup _load_from_db should log the persisted (non-offline) record.
    """
    import logging

    # First registry — register a synapse
    r1 = SynapseRegistry(db_path=db_path)
    synapse = _MockSynapse(["vision"])
    synapse_id = r1.register(synapse)

    # Confirm it's persisted as healthy
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            "SELECT status FROM synapses WHERE synapse_id = ?", (synapse_id,)
        ).fetchone()
    assert row[0] == SynapseStatus.HEALTHY.value

    # Second registry — should log the persisted record at startup
    with caplog.at_level(logging.INFO, logger="nucleus.Z_Microkernel.mesh.synapse.registry"):
        SynapseRegistry(db_path=db_path)

    # The startup log message contains "needs re-registration"
    assert any("needs re-registration" in record.message for record in caplog.records), (
        f"Expected re-registration log. Got: {[r.message for r in caplog.records]}"
    )

# ---------------------------------------------------------------------------
# 4. Quarantine marks synapse OFFLINE in DB
# ---------------------------------------------------------------------------

def test_quarantine_persists_offline_status_to_db(db_path):
    """Quarantining a synapse should update the DB row to offline."""
    registry = SynapseRegistry(db_path=db_path)
    synapse = _MockSynapse(["security"])
    synapse_id = registry.register(synapse)

    result = registry.quarantine_synapse(synapse_id)
    assert result is True

    # Check DB
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            "SELECT status, metadata FROM synapses WHERE synapse_id = ?", (synapse_id,)
        ).fetchone()

    assert row is not None
    assert row[0] == SynapseStatus.OFFLINE.value

    # Metadata should include quarantined=True
    metadata = json.loads(row[1]) if row[1] else {}
    assert metadata.get("quarantined") is True

# ---------------------------------------------------------------------------
# 5. Metadata serialisation error handling (_persist_record)
# ---------------------------------------------------------------------------

def test_persist_record_handles_db_error_gracefully(db_path):
    """
    If the underlying DB write fails, _persist_record should log an error but
    NOT raise — the registry should remain operational in memory.
    """
    registry = SynapseRegistry(db_path=db_path)
    synapse = _MockSynapse(["tools"])

    # Patch sqlite3.connect to raise on commit
    original_connect = sqlite3.connect

    call_count = [0]

    def flaky_connect(path, **kwargs):
        call_count[0] += 1
        if call_count[0] > 3:  # Allow schema + load; fail on persist
            raise sqlite3.OperationalError("simulated disk full")
        return original_connect(path, **kwargs)

    with patch("nucleus.Z_Microkernel.mesh.synapse.registry.sqlite3.connect", side_effect=flaky_connect):
        # Should not raise even though DB is failing
        try:
            registry.register(synapse)
            # Record may or may not be in memory depending on where exception hits
            # The important thing is no unhandled exception propagated
        except Exception:  # noqa: BLE001
            pytest.fail("SynapseRegistry.register raised an unexpected exception on DB error")
