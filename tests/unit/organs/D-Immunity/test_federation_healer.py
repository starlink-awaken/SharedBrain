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
# Test Federation Healer ≡ Test
# 内涵 ≝ {Test, Federation, Healer}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestFederationHealer)}
# 功能 ⊢ {Test_Federation, Federation_Healer, Healer_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
"""Tests for FederationHealer — real SQLite, real FederationTransport, no mocks."""


import threading
import time
from pathlib import Path

import pytest

from nucleus.Z_Microkernel.mesh.protocols.federation_transport import (
    FederationTransport,
    NodeEndpoint,
)
from organs.D_Immunity.organs.federation_healer import (
    BroadcastResult,
    FailureRecord,
    FederationHealer,
    HealingPatch,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def healer(tmp_path: Path) -> FederationHealer:
    h = FederationHealer(node_id="node-A", db_path=tmp_path / "immunity.db")
    yield h
    h.close()


@pytest.fixture()
def transport_pair() -> tuple[FederationTransport, FederationTransport]:
    """Two FederationTransport instances registered as peers."""
    t1 = FederationTransport(node_id="node-A", host="localhost", port=7001)
    t2 = FederationTransport(node_id="node-B", host="localhost", port=7002)
    t1.register_node(NodeEndpoint(node_id="node-B", host="localhost", port=7002))
    t2.register_node(NodeEndpoint(node_id="node-A", host="localhost", port=7001))
    return t1, t2


# ---------------------------------------------------------------------------
# detect_failure
# ---------------------------------------------------------------------------


class TestDetectFailure:
    def test_detect_failure_creates_record(self, healer: FederationHealer) -> None:
        rec = healer.detect_failure("scheduler", "crash", "segfault in worker")
        assert isinstance(rec, FailureRecord)
        assert rec.component == "scheduler"
        assert rec.error_type == "crash"
        assert rec.details == "segfault in worker"
        assert rec.node_id == "node-A"
        assert rec.healed is False

    def test_detect_known_failure_auto_heals(self, healer: FederationHealer) -> None:
        # First occurrence — generate patch to teach the registry.
        rec1 = healer.detect_failure("scheduler", "crash", "oom kill")
        healer.generate_patch(rec1)

        # Second occurrence — same component+error_type → auto-heal.
        rec2 = healer.detect_failure("scheduler", "crash", "oom kill again")
        assert rec2.healed is True


# ---------------------------------------------------------------------------
# generate_patch
# ---------------------------------------------------------------------------


class TestGeneratePatch:
    def test_generate_patch_config_type(self, healer: FederationHealer) -> None:
        rec = healer.detect_failure("router", "config_error", "bad key")
        patch = healer.generate_patch(rec)
        assert isinstance(patch, HealingPatch)
        assert patch.patch_type == "config"
        assert patch.action["action"] == "update_config"

    def test_generate_patch_quarantine_type(self, healer: FederationHealer) -> None:
        rec = healer.detect_failure("worker", "crash", "repeated segfault")
        patch = healer.generate_patch(rec)
        assert patch.patch_type == "quarantine"
        assert patch.action["action"] == "quarantine_component"
        assert "duration_s" in patch.action

    def test_generate_patch_parameter_type(self, healer: FederationHealer) -> None:
        rec = healer.detect_failure("limiter", "threshold_exceeded", "rate too high")
        patch = healer.generate_patch(rec)
        assert patch.patch_type == "parameter"
        assert patch.action["action"] == "adjust_threshold"
        assert "old" in patch.action and "new" in patch.action

    def test_generate_patch_restart_type(self, healer: FederationHealer) -> None:
        rec = healer.detect_failure("db", "hang", "connection pool exhausted")
        patch = healer.generate_patch(rec)
        assert patch.patch_type == "restart"
        assert patch.action["action"] == "restart_component"


# ---------------------------------------------------------------------------
# broadcast_patch
# ---------------------------------------------------------------------------


class TestBroadcastPatch:
    def test_broadcast_patch_sends_to_peers(
        self,
        healer: FederationHealer,
        transport_pair: tuple[FederationTransport, FederationTransport],
    ) -> None:
        t1, _t2 = transport_pair
        rec = healer.detect_failure("api", "config_error", "missing env")
        patch = healer.generate_patch(rec)

        result = healer.broadcast_patch(patch, t1)
        assert isinstance(result, BroadcastResult)
        assert result.peers_sent == 1
        assert result.peers_failed == 0
        assert result.errors == []

    def test_broadcast_patch_handles_peer_failure(
        self,
        healer: FederationHealer,
    ) -> None:
        transport = FederationTransport(node_id="node-A")
        # Register a peer then mark it failed so send drops the message.
        transport.register_node(
            NodeEndpoint(node_id="node-C", host="localhost", port=9999),
        )
        node_c = transport.get_node("node-C")
        assert node_c is not None
        node_c.status = "failed"

        rec = healer.detect_failure("api", "restart_needed", "oom")
        patch = healer.generate_patch(rec)
        result = healer.broadcast_patch(patch, transport)
        # send() silently drops to failed nodes; counted as sent at transport level
        # but the peer won't actually get it.
        assert result.peers_sent + result.peers_failed == 1


# ---------------------------------------------------------------------------
# receive_patch
# ---------------------------------------------------------------------------


class TestReceivePatch:
    def test_receive_patch_stores_immune_fact(
        self,
        tmp_path: Path,
    ) -> None:
        healer_b = FederationHealer(node_id="node-B", db_path=tmp_path / "b.db")
        message = {
            "type": "healing_patch",
            "source_node": "node-A",
            "patch": {
                "id": "p-1",
                "failure_id": "f-1",
                "node_id": "node-A",
                "patch_type": "config",
                "action": {"action": "update_config", "key": "router.auto_healed", "value": "true"},
                "created_at": time.time(),
            },
        }
        result = healer_b.receive_patch(message)
        assert result.success is True
        facts = healer_b.get_immune_registry()
        assert len(facts) == 1
        assert facts[0].source_node == "node-A"
        healer_b.close()

    def test_receive_patch_applies_locally(self, tmp_path: Path) -> None:
        healer_b = FederationHealer(node_id="node-B", db_path=tmp_path / "b.db")
        message = {
            "type": "healing_patch",
            "source_node": "node-A",
            "patch": {
                "id": "p-2",
                "failure_id": "f-2",
                "node_id": "node-A",
                "patch_type": "quarantine",
                "action": {
                    "action": "quarantine_component",
                    "component": "worker",
                    "duration_s": 60,
                },
                "created_at": time.time(),
            },
        }
        result = healer_b.receive_patch(message)
        assert result.success is True
        assert "quarantined" in result.action_taken
        healer_b.close()

    def test_receive_patch_deduplicates(self, tmp_path: Path) -> None:
        healer_b = FederationHealer(node_id="node-B", db_path=tmp_path / "b.db")
        base_msg = {
            "type": "healing_patch",
            "source_node": "node-A",
            "patch": {
                "id": "p-dup-1",
                "failure_id": "f-dup",
                "node_id": "node-A",
                "patch_type": "restart",
                "action": {"action": "restart_component", "component": "svc"},
                "created_at": time.time(),
            },
        }
        healer_b.receive_patch(base_msg)
        # Same pattern, different patch id — fact should be deduplicated.
        dup_msg = {**base_msg, "patch": {**base_msg["patch"], "id": "p-dup-2"}}
        healer_b.receive_patch(dup_msg)
        facts = healer_b.get_immune_registry()
        assert len(facts) == 1  # deduplicated by failure_pattern
        healer_b.close()


# ---------------------------------------------------------------------------
# immune registry
# ---------------------------------------------------------------------------


class TestImmuneRegistry:
    def test_immune_registry_includes_local_and_remote(
        self,
        tmp_path: Path,
    ) -> None:
        healer = FederationHealer(node_id="node-A", db_path=tmp_path / "a.db")
        # Local fact via generate_patch.
        rec = healer.detect_failure("svc", "config_error", "bad value")
        healer.generate_patch(rec)

        # Remote fact via receive_patch.
        healer.receive_patch(
            {
                "type": "healing_patch",
                "source_node": "node-B",
                "patch": {
                    "id": "rp-1",
                    "failure_id": "rf-1",
                    "node_id": "node-B",
                    "patch_type": "restart",
                    "action": {"action": "restart_component", "component": "other"},
                    "created_at": time.time(),
                },
            }
        )

        facts = healer.get_immune_registry()
        sources = {f.source_node for f in facts}
        assert "node-A" in sources
        assert "node-B" in sources
        healer.close()


# ---------------------------------------------------------------------------
# apply_patch_locally
# ---------------------------------------------------------------------------


class TestApplyPatchLocally:
    def test_apply_patch_locally_config(self, healer: FederationHealer) -> None:
        patch = HealingPatch(
            id="lp-1",
            failure_id="lf-1",
            node_id="node-A",
            patch_type="config",
            action={"action": "update_config", "key": "x.y", "value": "z"},
        )
        result = healer.apply_patch_locally(patch)
        assert result.success is True
        assert "updated config" in result.action_taken

    def test_apply_patch_locally_quarantine(self, healer: FederationHealer) -> None:
        patch = HealingPatch(
            id="lp-2",
            failure_id="lf-2",
            node_id="node-A",
            patch_type="quarantine",
            action={
                "action": "quarantine_component",
                "component": "worker",
                "duration_s": 120,
            },
        )
        result = healer.apply_patch_locally(patch)
        assert result.success is True
        assert "quarantined" in result.action_taken
        assert "120" in result.action_taken


# ---------------------------------------------------------------------------
# Full-cycle integration
# ---------------------------------------------------------------------------


class TestFullCycle:
    def test_full_cycle_detect_heal_broadcast_receive(
        self,
        tmp_path: Path,
    ) -> None:
        healer_a = FederationHealer(node_id="node-A", db_path=tmp_path / "a.db")
        healer_b = FederationHealer(node_id="node-B", db_path=tmp_path / "b.db")
        t_a = FederationTransport(node_id="node-A")
        t_b = FederationTransport(node_id="node-B")
        t_a.register_node(NodeEndpoint(node_id="node-B", host="localhost", port=7002))
        t_b.register_node(NodeEndpoint(node_id="node-A", host="localhost", port=7001))

        # Node-A detects + heals.
        rec = healer_a.detect_failure("gateway", "crash", "null pointer")
        patch = healer_a.generate_patch(rec)

        # Broadcast via transport.
        br = healer_a.broadcast_patch(patch, t_a)
        assert br.peers_sent == 1

        # Simulate network delivery.
        delivered = t_a.deliver_to(t_b)
        assert delivered == 1

        msg = t_b.receive()
        assert msg is not None
        result = healer_b.receive_patch(msg.payload)
        assert result.success is True

        # Node-B now has the immune fact.
        facts_b = healer_b.get_immune_registry()
        assert len(facts_b) >= 1

        healer_a.close()
        healer_b.close()


# ---------------------------------------------------------------------------
# Concurrency
# ---------------------------------------------------------------------------


class TestConcurrency:
    def test_concurrent_detect_and_heal(self, tmp_path: Path) -> None:
        healer = FederationHealer(node_id="node-A", db_path=tmp_path / "c.db")
        errors: list[Exception] = []

        def worker(idx: int) -> None:
            try:
                rec = healer.detect_failure(
                    f"comp-{idx}",
                    "config_error",
                    f"detail-{idx}",
                )
                healer.generate_patch(rec)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert errors == [], f"Concurrent errors: {errors}"
        facts = healer.get_immune_registry()
        assert len(facts) == 10
        healer.close()


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------


class TestPersistence:
    def test_failure_record_persistence(self, tmp_path: Path) -> None:
        db = tmp_path / "persist.db"
        h1 = FederationHealer(node_id="node-A", db_path=db)
        rec = h1.detect_failure("svc", "timeout", "slow response")
        h1.generate_patch(rec)
        h1.close()

        # Re-open and verify the failure record survived.
        h2 = FederationHealer(node_id="node-A", db_path=db)
        with h2._lock:
            row = h2._conn.execute(
                "SELECT * FROM failure_records WHERE id = ?",
                (rec.id,),
            ).fetchone()
        assert row is not None
        assert row["component"] == "svc"
        h2.close()

    def test_immune_fact_persistence_across_instances(
        self,
        tmp_path: Path,
    ) -> None:
        db = tmp_path / "persist2.db"
        h1 = FederationHealer(node_id="node-A", db_path=db)
        rec = h1.detect_failure("api", "crash", "panic")
        h1.generate_patch(rec)
        h1.close()

        h2 = FederationHealer(node_id="node-A", db_path=db)
        facts = h2.get_immune_registry()
        assert len(facts) >= 1
        assert any(f.source_node == "node-A" for f in facts)
        h2.close()
