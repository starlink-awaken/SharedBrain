from __future__ import annotations

"""
---
Type: test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: tests/AGENTS.md
Layer: L0
Summary: 'Unit tests for Workstream J: cross-node routing, BOS-URI extension, HoloMemory sync, FederationLedger.'
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_Federation_Router ≡ TestSuite
# 内涵 ≝ {Test, Federation, Router}
# 外延 ≝ {e | e ∈ Tests ∧ validates(e, FederationRouter)}
# 功能 ⊢ {Test_BOS_URI, Test_Router, Test_Memory_Sync, Test_Ledger}
# =============================================================================
import sqlite3
import time
from unittest.mock import AsyncMock, MagicMock

import pytest

# ---------------------------------------------------------------------------
# Subject imports
# ---------------------------------------------------------------------------
from nucleus.Z_Spore.interfaces.bos_uri import ParsedBOSURI, parse_bos_uri
from organs.D_Economy.organs.federation_ledger import FederationLedger
from organs.D_Gateway.organs.federation_router import (
    FederationRouter,
    RemoteNode,
    RoutingDecision,
)
from organs.D_Gateway.organs.memory_sync import MemoryEntry, MemorySyncManager

# ===========================================================================
# J1 — ParsedBOSURI / parse_bos_uri
# ===========================================================================


class TestParsedBOSURIDataclass:
    """ParsedBOSURI is a plain dataclass with the right fields."""

    def test_fields_present(self):
        uri = ParsedBOSURI(
            node_id=None,
            domain="execution",
            resource="tasks",
            action="submit",
            params={},
            raw="bos://execution/tasks/submit",
        )
        assert uri.node_id is None
        assert uri.domain == "execution"
        assert uri.resource == "tasks"
        assert uri.action == "submit"
        assert uri.params == {}

    def test_node_id_can_be_set(self):
        uri = ParsedBOSURI(
            node_id="node-abc-123",
            domain="memory",
            resource="store",
            action="get",
            params={"key": "foo"},
            raw="bos://node-abc-123/memory/store/get?key=foo",
        )
        assert uri.node_id == "node-abc-123"
        assert uri.params["key"] == "foo"


class TestParseBosUri:
    """parse_bos_uri() handles all URI shapes correctly."""

    def test_local_two_segment(self):
        """bos://domain/resource → node_id=None, action='default'."""
        result = parse_bos_uri("bos://execution/tasks")
        assert result.node_id is None
        assert result.domain == "execution"
        assert result.resource == "tasks"
        assert result.action == "default"

    def test_local_three_segment(self):
        """bos://domain/resource/action (no node-id heuristic match)."""
        result = parse_bos_uri("bos://economy/ledger/consume")
        assert result.node_id is None
        assert result.domain == "economy"
        assert result.resource == "ledger"
        assert result.action == "consume"

    def test_remote_four_segment(self):
        """bos://node-id/domain/resource/action → node_id set."""
        result = parse_bos_uri("bos://node-abc-def/execution/tasks/submit")
        assert result.node_id == "node-abc-def"
        assert result.domain == "execution"
        assert result.resource == "tasks"
        assert result.action == "submit"

    def test_remote_with_uuid_node_id(self):
        """UUID-style node_id detected via hyphen count."""
        nid = "550e8400-e29b-41d4-a716-446655440000"
        result = parse_bos_uri(f"bos://{nid}/memory/store")
        assert result.node_id == nid
        assert result.domain == "memory"

    def test_params_parsed(self):
        """Query params are extracted into dict."""
        result = parse_bos_uri("bos://execution/tasks/submit?priority=high&timeout=30")
        assert result.params["priority"] == "high"
        assert result.params["timeout"] == "30"

    def test_remote_uri_with_params(self):
        """Remote URI with query params."""
        result = parse_bos_uri("bos://node-x-y-z/economy/ledger/transfer?amount=10")
        assert result.node_id == "node-x-y-z"
        assert result.params["amount"] == "10"

    def test_invalid_scheme_raises(self):
        with pytest.raises(ValueError, match="bos://"):
            parse_bos_uri("http://bad/scheme")

    def test_too_few_segments_raises(self):
        with pytest.raises(ValueError):
            parse_bos_uri("bos://only-one")

    def test_raw_preserved(self):
        raw = "bos://execution/tasks/submit"
        result = parse_bos_uri(raw)
        assert result.raw == raw


# ===========================================================================
# J2 — FederationRouter.route() + execute_remote()
# ===========================================================================


@pytest.fixture()
def router():
    return FederationRouter()


@pytest.fixture()
def router_with_node(router):
    router.register_node("node-remote-1", "http://peer:8080", capabilities=["execution"])
    return router


class TestFederationRouterRouting:
    """FederationRouter.route() returns correct RoutingDecision."""

    def test_local_when_node_id_none(self, router):
        uri = parse_bos_uri("bos://execution/tasks/submit")
        decision = router.route(uri)
        assert decision.local is True
        assert decision.target_node is None
        assert decision.reason == "local_preferred"

    def test_remote_when_node_id_known_and_online(self, router_with_node):
        uri = parse_bos_uri("bos://node-remote-1/execution/tasks/submit")
        decision = router_with_node.route(uri)
        assert decision.local is False
        assert decision.target_node is not None
        assert decision.target_node.node_id == "node-remote-1"
        assert decision.reason == "remote_capable"

    def test_local_fallback_when_node_unknown(self, router):
        uri = parse_bos_uri("bos://node-unknown-xyz/execution/tasks/submit")
        decision = router.route(uri)
        assert decision.local is True
        assert decision.reason == "local_fallback"

    def test_local_fallback_when_circuit_breaker_open(self, router_with_node):
        """Force circuit breaker OPEN → route falls back to local."""
        cb = router_with_node._breakers["node-remote-1"]
        # Trip the breaker manually
        for _ in range(cb.FAILURE_THRESHOLD):
            cb.record_failure()
        uri = parse_bos_uri("bos://node-remote-1/execution/tasks/submit")
        decision = router_with_node.route(uri)
        assert decision.local is True
        assert decision.reason == "local_fallback"

    def test_routing_decision_fields_populated(self, router_with_node):
        uri = parse_bos_uri("bos://node-remote-1/economy/ledger/consume")
        decision = router_with_node.route(uri)
        assert isinstance(decision, RoutingDecision)
        assert isinstance(decision.estimated_latency_ms, float)
        assert decision.reason in ("local_preferred", "remote_capable", "local_fallback")

    def test_remote_node_fields(self, router_with_node):
        uri = parse_bos_uri("bos://node-remote-1/execution/tasks/submit")
        decision = router_with_node.route(uri)
        rn = decision.target_node
        assert rn is not None
        assert rn.endpoint == "http://peer:8080"
        assert rn.online is True


@pytest.mark.asyncio
class TestExecuteRemote:
    """FederationRouter.execute_remote() forwards correctly."""

    async def test_execute_remote_success(self, router):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"status": "ok", "result": 42}
        mock_http = AsyncMock()
        mock_http.post.return_value = mock_resp
        router._http = mock_http

        node = RemoteNode(node_id="n1", endpoint="http://host:9000")
        uri = parse_bos_uri("bos://n1/execution/tasks/submit")
        result = await router.execute_remote(node, uri, {"task": "hello"})

        assert result["status"] == "ok"
        mock_http.post.assert_awaited_once()
        called_url = mock_http.post.call_args[0][0]
        assert "/synapse/execute" in called_url

    async def test_execute_remote_retries_on_failure(self, router):
        """Single failure → retries once; second attempt succeeds."""
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"status": "ok"}
        mock_http = AsyncMock()
        mock_http.post.side_effect = [OSError("connection refused"), mock_resp]
        router._http = mock_http

        node = RemoteNode(node_id="n2", endpoint="http://host:9001")
        uri = parse_bos_uri("bos://n2/execution/tasks/submit")
        result = await router.execute_remote(node, uri, {})
        assert result["status"] == "ok"
        assert mock_http.post.await_count == 2  # noqa: PLR2004

    async def test_execute_remote_both_attempts_fail(self, router):
        mock_http = AsyncMock()
        mock_http.post.side_effect = OSError("connection refused")
        router._http = mock_http

        node = RemoteNode(node_id="n3", endpoint="http://dead:9999")
        uri = parse_bos_uri("bos://n3/execution/tasks/submit")
        result = await router.execute_remote(node, uri, {})
        assert result["status"] == "error"
        assert "n3" in result.get("node_id", "")


# ===========================================================================
# J3 — MemorySyncManager
# ===========================================================================


@pytest.fixture()
def sync_manager(tmp_path):
    return MemorySyncManager(local_node_id="local-node", storage_path=str(tmp_path / "holo"))


class TestMemorySyncManager:
    """MemorySyncManager incremental sync with last-write-wins."""

    def test_empty_initially(self, sync_manager):
        entries = sync_manager.get_local_entries()
        assert entries == []

    def test_put_and_get(self, sync_manager):
        sync_manager.put("key1", "value1")
        entry = sync_manager.get("key1")
        assert entry is not None
        assert entry.value == "value1"
        assert entry.node_id == "local-node"

    def test_get_local_entries_after_put(self, sync_manager):
        sync_manager.put("a", 1)
        sync_manager.put("b", 2)
        entries = sync_manager.get_local_entries()
        assert len(entries) == 2  # noqa: PLR2004

    def test_merge_remote_entries_count(self, sync_manager):
        remote = [
            {"key": "remote1", "value": "rv1", "node_id": "remote-node", "timestamp": time.time()},
            {"key": "remote2", "value": "rv2", "node_id": "remote-node", "timestamp": time.time()},
        ]
        count = sync_manager.merge_remote_entries(remote)
        assert count == 2  # noqa: PLR2004

    def test_lww_newer_remote_wins(self, sync_manager):
        """Newer remote entry replaces older local entry."""
        old_ts = time.time() - 100
        new_ts = time.time()
        # Seed local with old timestamp
        entry = MemoryEntry(key="k", value="old", node_id="local-node", timestamp=old_ts)
        sync_manager._store["k"] = entry

        remote = [{"key": "k", "value": "new", "node_id": "remote", "timestamp": new_ts}]
        count = sync_manager.merge_remote_entries(remote)
        assert count == 1
        assert sync_manager.get("k").value == "new"

    def test_lww_older_remote_does_not_overwrite(self, sync_manager):
        """Older remote entry is discarded — local wins."""
        now = time.time()
        entry = MemoryEntry(key="k", value="local", node_id="local-node", timestamp=now)
        sync_manager._store["k"] = entry

        remote = [{"key": "k", "value": "stale", "node_id": "remote", "timestamp": now - 200}]
        count = sync_manager.merge_remote_entries(remote)
        assert count == 0
        assert sync_manager.get("k").value == "local"

    def test_get_sync_state_structure(self, sync_manager):
        state = sync_manager.get_sync_state()
        assert "last_sync" in state
        assert "total_entries" in state
        assert "nodes_synced" in state

    def test_to_sync_payload(self, sync_manager):
        sync_manager.put("p1", 100)
        payload = sync_manager.to_sync_payload()
        assert len(payload) == 1
        assert payload[0]["key"] == "p1"
        assert payload[0]["value"] == 100


# ===========================================================================
# J4 — FederationLedger
# ===========================================================================


@pytest.fixture()
def ledger(tmp_path):
    db = str(tmp_path / "federation.db")
    instance = FederationLedger(db_path=db)
    try:
        yield instance
    finally:
        instance.close()


class TestFederationLedger:
    """FederationLedger EU transfer accounting."""

    def test_record_and_retrieve_transfer(self, ledger):
        t = FederationLedger.make_transfer("nodeA", "nodeB", 10.0, "task-1")
        ledger.record_transfer(t)
        transfers = ledger.get_transfers()
        assert len(transfers) == 1
        assert transfers[0].eu_amount == pytest.approx(10.0)

    def test_get_balance_net_positive(self, ledger):
        """nodeB receives 10 EU, net balance = +10."""
        ledger.record_transfer(FederationLedger.make_transfer("nodeA", "nodeB", 10.0, "t1"))
        assert ledger.get_balance("nodeB") == pytest.approx(10.0)
        assert ledger.get_balance("nodeA") == pytest.approx(-10.0)

    def test_get_balance_multiple_transfers(self, ledger):
        ledger.record_transfer(FederationLedger.make_transfer("A", "B", 5.0, "t1"))
        ledger.record_transfer(FederationLedger.make_transfer("B", "A", 3.0, "t2"))
        # B net = +5 - 3 = +2
        assert ledger.get_balance("B") == pytest.approx(2.0)

    def test_get_transfers_filtered_by_node(self, ledger):
        ledger.record_transfer(FederationLedger.make_transfer("A", "B", 5.0, "t1"))
        ledger.record_transfer(FederationLedger.make_transfer("C", "D", 7.0, "t2"))
        transfers = ledger.get_transfers(node_id="A")
        assert len(transfers) == 1
        assert transfers[0].from_node_id == "A"

    def test_get_balance_unknown_node_is_zero(self, ledger):
        assert ledger.get_balance("nonexistent") == pytest.approx(0.0)

    def test_duplicate_transfer_id_raises(self, ledger):
        t = FederationLedger.make_transfer("A", "B", 1.0, "dup", transfer_id="dup-id")
        ledger.record_transfer(t)
        with pytest.raises(sqlite3.IntegrityError):
            ledger.record_transfer(t)

    def test_get_transfers_all_no_filter(self, ledger):
        ledger.record_transfer(FederationLedger.make_transfer("A", "B", 1.0, "t1"))
        ledger.record_transfer(FederationLedger.make_transfer("C", "D", 2.0, "t2"))
        all_t = ledger.get_transfers()
        assert len(all_t) == 2  # noqa: PLR2004
