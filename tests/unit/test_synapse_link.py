from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: L0
Summary: "Unit tests for NodeIdentityManager, SynapseLink, federation config, and CLI."
Authority: tests/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Synapse Link ≡ Test
# 内涵 ≝ {Test, Synapse, Link}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseLink)}
# 功能 ⊢ {Test_Synapse, Synapse_Link, Link_Init}
# =============================================================================



from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

import yaml

# ---------------------------------------------------------------------------
# Ensure project root is on the path so imports work without installation
# ---------------------------------------------------------------------------

_REPO_ROOT = Path(__file__).resolve().parents[2]

from organs.D_Gateway.organs.node_identity import NodeIdentity, NodeIdentityManager  # noqa: E402
from organs.D_Gateway.organs.synapse_link import NodeStatus, RemoteNode, SynapseLink  # noqa: E402

# ===========================================================================
# T01 – T05  NodeIdentityManager
# ===========================================================================


class TestNodeIdentityManager:
    """Tests for NodeIdentityManager."""

    def _manager(self, tmp_path: Path) -> NodeIdentityManager:
        return NodeIdentityManager(identity_path=str(tmp_path / "node_identity.json"))

    # T01: load_or_create creates the file when it doesn't exist
    def test_load_or_create_creates_file(self, tmp_path: Path) -> None:
        mgr = self._manager(tmp_path)
        identity = mgr.load_or_create()
        assert (tmp_path / "node_identity.json").exists()
        assert identity.node_id != ""

    # T02: load_or_create is idempotent (same node_id on second call)
    def test_load_or_create_idempotent(self, tmp_path: Path) -> None:
        mgr = self._manager(tmp_path)
        first = mgr.load_or_create()

        # Second manager reading the same file
        mgr2 = NodeIdentityManager(identity_path=str(tmp_path / "node_identity.json"))
        second = mgr2.load_or_create()
        assert first.node_id == second.node_id

    # T03: NodeIdentity dataclass fields are populated
    def test_node_identity_fields_populated(self, tmp_path: Path) -> None:
        mgr = self._manager(tmp_path)
        identity = mgr.load_or_create()
        assert identity.node_id
        assert identity.public_key
        assert identity.created_at
        assert identity.display_name

    # T04: node_id is a valid UUIDv4 format
    def test_node_id_is_uuid_format(self, tmp_path: Path) -> None:
        import uuid

        mgr = self._manager(tmp_path)
        identity = mgr.load_or_create()
        # Should not raise
        parsed = uuid.UUID(identity.node_id, version=4)
        assert str(parsed) == identity.node_id

    # T05: public_key is valid base64
    def test_public_key_is_base64(self, tmp_path: Path) -> None:
        import base64

        mgr = self._manager(tmp_path)
        identity = mgr.load_or_create()
        decoded = base64.b64decode(identity.public_key)
        assert len(decoded) == 32  # 32 raw bytes for Ed25519 or fallback

    # T06: get() returns None before load_or_create
    def test_get_returns_none_before_load(self, tmp_path: Path) -> None:
        mgr = self._manager(tmp_path)
        assert mgr.get() is None

    # T07: get() returns identity after load_or_create
    def test_get_returns_identity_after_load(self, tmp_path: Path) -> None:
        mgr = self._manager(tmp_path)
        identity = mgr.load_or_create()
        assert mgr.get() is identity

    # T08: corrupt identity file triggers regeneration
    def test_corrupt_identity_file_regenerates(self, tmp_path: Path) -> None:
        id_file = tmp_path / "node_identity.json"
        id_file.write_text("{not valid json", encoding="utf-8")
        mgr = NodeIdentityManager(identity_path=str(id_file))
        identity = mgr.load_or_create()
        assert identity.node_id  # regenerated successfully


# ===========================================================================
# T09 – T13  RemoteNode defaults
# ===========================================================================


class TestRemoteNode:
    """Tests for RemoteNode dataclass defaults."""

    def _make_node(self) -> RemoteNode:
        return RemoteNode(
            node_id="test-node-id",
            host="192.168.1.10",
            port=7433,
            public_key="dGVzdHB1YmtleQ==",
        )

    # T09: status defaults to UNKNOWN
    def test_default_status_is_unknown(self) -> None:
        node = self._make_node()
        assert node.status == NodeStatus.UNKNOWN

    # T10: last_seen defaults to None
    def test_default_last_seen_is_none(self) -> None:
        node = self._make_node()
        assert node.last_seen is None

    # T11: last_heartbeat_ms defaults to 0.0
    def test_default_last_heartbeat_ms_is_zero(self) -> None:
        node = self._make_node()
        assert node.last_heartbeat_ms == 0.0

    # T12: endpoint property returns correct URL
    def test_endpoint_property(self) -> None:
        node = self._make_node()
        assert node.endpoint == "http://192.168.1.10:7433"


# ===========================================================================
# T13 – T17  SynapseLink peer registry
# ===========================================================================


class TestSynapseLink:
    """Tests for SynapseLink peer-registry operations."""

    def _identity(self) -> NodeIdentity:
        return NodeIdentity(
            node_id="local-node-id",
            public_key="dGVzdA==",
            created_at=datetime.now(UTC).isoformat(),
            display_name="test-node",
        )

    def _remote(self, node_id: str = "remote-1") -> RemoteNode:
        return RemoteNode(
            node_id=node_id,
            host="10.0.0.1",
            port=7433,
            public_key="cmVtb3Rla2V5",
        )

    # T13: add_node then get_node returns the node
    def test_add_and_get_node(self) -> None:
        link = SynapseLink(self._identity())
        node = self._remote()
        link.add_node(node)
        assert link.get_node("remote-1") is node

    # T14: remove_node removes the node
    def test_remove_node(self) -> None:
        link = SynapseLink(self._identity())
        link.add_node(self._remote())
        link.remove_node("remote-1")
        assert link.get_node("remote-1") is None

    # T15: list_nodes returns all registered nodes
    def test_list_nodes_count(self) -> None:
        link = SynapseLink(self._identity())
        link.add_node(self._remote("n1"))
        link.add_node(self._remote("n2"))
        link.add_node(self._remote("n3"))
        assert len(link.list_nodes()) == 3

    # T16: list_online returns only ONLINE nodes
    def test_list_online_filters_correctly(self) -> None:
        link = SynapseLink(self._identity())
        n1 = self._remote("n1")
        n1.status = NodeStatus.ONLINE
        n2 = self._remote("n2")
        n2.status = NodeStatus.OFFLINE
        n3 = self._remote("n3")
        n3.status = NodeStatus.UNKNOWN
        link.add_node(n1)
        link.add_node(n2)
        link.add_node(n3)
        online = link.list_online()
        assert len(online) == 1
        assert online[0].node_id == "n1"

    # T17: get_node returns None for unknown node_id
    def test_get_node_unknown_returns_none(self) -> None:
        link = SynapseLink(self._identity())
        assert link.get_node("does-not-exist") is None


# ===========================================================================
# T18 – T19  handle_hello
# ===========================================================================


class TestHandleHello:
    """Tests for SynapseLink.handle_hello."""

    def _link(self) -> SynapseLink:
        identity = NodeIdentity(
            node_id="local-id",
            public_key="bG9jYWxrZXk=",
            created_at=datetime.now(UTC).isoformat(),
            display_name="local-node",
        )
        return SynapseLink(identity)

    # T18: handle_hello returns dict with node_id and public_key
    def test_handle_hello_returns_identity(self) -> None:
        link = self._link()
        result = link.handle_hello({"node_id": "peer-1", "public_key": "cGVlcmtleQ=="})
        assert result["node_id"] == "local-id"
        assert result["public_key"] == "bG9jYWxrZXk="
        assert "display_name" in result

    # T19: handle_hello auto-registers the caller
    def test_handle_hello_registers_caller(self) -> None:
        link = self._link()
        link.handle_hello({"node_id": "peer-1", "public_key": "cGVlcmtleQ=="})
        assert link.get_node("peer-1") is not None
        assert link.get_node("peer-1").status == NodeStatus.ONLINE


# ===========================================================================
# T20 – T21  Heartbeat failure tracking
# ===========================================================================


class TestHeartbeatFailures:
    """Tests for SynapseLink heartbeat failure counting and OFFLINE transition."""

    def _link(self) -> SynapseLink:
        identity = NodeIdentity(
            node_id="hb-local",
            public_key="aGJsb2NhbA==",
            created_at=datetime.now(UTC).isoformat(),
            display_name="hb-node",
        )
        return SynapseLink(identity, offline_threshold=3)

    def _remote(self) -> RemoteNode:
        n = RemoteNode(node_id="hb-remote", host="10.1.1.1", port=7433, public_key="aGJyZW1vdGU=")
        n.status = NodeStatus.ONLINE
        return n

    # T20: after 3 heartbeat failures the node is marked OFFLINE
    def test_three_failures_mark_offline(self) -> None:
        link = self._link()
        node = self._remote()
        link.add_node(node)

        async def _run() -> None:
            for _ in range(3):
                # _http_post will raise since there's no real server
                with patch.object(link, "_http_post", side_effect=ConnectionError("refused")):
                    await link.heartbeat(node)

        asyncio.run(_run())
        assert node.status == NodeStatus.OFFLINE

    # T21: fewer than 3 failures leave node as DEGRADED, not OFFLINE
    def test_two_failures_leave_degraded(self) -> None:
        link = self._link()
        node = self._remote()
        link.add_node(node)

        async def _run() -> None:
            for _ in range(2):
                with patch.object(link, "_http_post", side_effect=ConnectionError("refused")):
                    await link.heartbeat(node)

        asyncio.run(_run())
        assert node.status == NodeStatus.DEGRADED
        assert node._failure_count == 2


# ===========================================================================
# T22  federation.yaml config loading
# ===========================================================================


class TestFederationConfig:
    """Tests for federation.yaml structure."""

    # T22: federation.yaml parses correctly and contains expected keys
    def test_federation_yaml_parses(self) -> None:
        fed_path = _REPO_ROOT / "config" / "federation.yaml"
        assert fed_path.exists(), "config/federation.yaml must exist"
        with fed_path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f)
        assert "federation" in data
        fed = data["federation"]
        assert "enabled" in fed
        assert "peers" in fed
        assert "heartbeat_interval_seconds" in fed
        assert "offline_threshold_failures" in fed

    # T23: federation.yaml peers list is empty by default
    def test_peers_empty_by_default(self) -> None:
        fed_path = _REPO_ROOT / "config" / "federation.yaml"
        with fed_path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f)
        peers = data["federation"].get("peers") or []
        assert peers == []


# ===========================================================================
# T24  CLI parser registration
# ===========================================================================


class TestFederationCLI:
    """Tests for register_federation_parser."""

    # T24: register_federation_parser registers 'federation' command
    def test_register_federation_parser(self) -> None:
        import argparse

        from bin.bos_cli.federation import register_federation_parser  # type: ignore[import]

        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_federation_parser(subparsers)

        # Parse 'federation status' — should not raise
        args = parser.parse_args(["federation", "status"])
        assert args.command == "federation"
        assert args.federation_cmd == "status"

    # T25: register_federation_parser registers 'federation ping' with target
    def test_register_federation_ping_subcommand(self) -> None:
        import argparse

        from bin.bos_cli.federation import register_federation_parser  # type: ignore[import]

        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_federation_parser(subparsers)

        args = parser.parse_args(["federation", "ping", "10.0.0.1:7433"])
        assert args.federation_cmd == "ping"
        assert args.target == "10.0.0.1:7433"

    def test_register_federation_approval_submit_subcommand(self) -> None:
        import argparse

        from bin.bos_cli.federation import register_federation_parser  # type: ignore[import]

        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_federation_parser(subparsers)

        args = parser.parse_args(
            [
                "federation",
                "approval-submit",
                "proposal-hive-1",
                "--approver",
                "ops@bos",
                "--reason",
                "approved",
            ]
        )
        assert args.federation_cmd == "approval-submit"
        assert args.proposal_id == "proposal-hive-1"
        assert args.approver == "ops@bos"
        assert args.reason == "approved"
        assert args.decision == "approve"

    def test_register_federation_approval_pending_subcommand(self) -> None:
        import argparse

        from bin.bos_cli.federation import register_federation_parser  # type: ignore[import]

        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_federation_parser(subparsers)

        args = parser.parse_args(["federation", "approval-pending", "--limit", "5"])
        assert args.federation_cmd == "approval-pending"
        assert args.limit == 5

    def test_register_federation_approval_show_subcommand(self) -> None:
        import argparse

        from bin.bos_cli.federation import register_federation_parser  # type: ignore[import]

        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_federation_parser(subparsers)

        args = parser.parse_args(["federation", "approval-show", "proposal-hive-1"])
        assert args.federation_cmd == "approval-show"
        assert args.proposal_id == "proposal-hive-1"

    def test_handle_federation_approval_submit_prints_result(
        self,
        monkeypatch,
        capsys,
    ) -> None:
        from bin.bos_cli import approval as approval_cli  # type: ignore[import]
        from bin.bos_cli import federation as fed  # type: ignore[import]

        captured: dict[str, str] = {}

        def _fake_submit_approval(
            proposal_id: str,
            *,
            approver: str,
            reason: str,
            decision: str = "approve",
        ) -> dict:
            captured["proposal_id"] = proposal_id
            captured["approver"] = approver
            captured["reason"] = reason
            captured["decision"] = decision
            return {
                "status": "approved",
                "proposal_id": proposal_id,
                "decision_id": "decision-1",
                "result": {"status": "success"},
            }

        monkeypatch.setattr(approval_cli, "submit_approval", _fake_submit_approval)

        class _Args:
            proposal_id = "proposal-hive-1"
            approver = "ops@bos"
            reason = "approved"
            decision = "approve"
            json = False

        fed.handle_federation_approval_submit(_Args())

        output = capsys.readouterr().out
        assert captured == {
            "proposal_id": "proposal-hive-1",
            "approver": "ops@bos",
            "reason": "approved",
            "decision": "approve",
        }
        assert "proposal-hive-1" in output
        assert "decision-1" in output
        assert "Proposal proposal-hive-1 approved" in output

    def test_handle_federation_approval_submit_json_preserves_result(
        self,
        monkeypatch,
        capsys,
    ) -> None:
        from bin.bos_cli import approval as approval_cli  # type: ignore[import]
        from bin.bos_cli import federation as fed  # type: ignore[import]

        def _fake_submit_approval(
            proposal_id: str,
            *,
            approver: str,
            reason: str,
            decision: str = "approve",
        ) -> dict:
            assert proposal_id == "proposal-hive-1"
            assert approver == "ops@bos"
            assert reason == "approved"
            assert decision == "approve"
            return {
                "status": "approved",
                "proposal_id": proposal_id,
                "decision_id": "decision-1",
                "result": {"status": "success"},
            }

        monkeypatch.setattr(approval_cli, "submit_approval", _fake_submit_approval)

        class _Args:
            proposal_id = "proposal-hive-1"
            approver = "ops@bos"
            reason = "approved"
            decision = "approve"
            json = True

        fed.handle_federation_approval_submit(_Args())

        payload = json.loads(capsys.readouterr().out)
        assert payload["proposal_id"] == "proposal-hive-1"
        assert payload["decision_id"] == "decision-1"
        assert payload["result"]["status"] == "success"

    def test_handle_federation_approval_submit_reports_nested_approval_required_metadata(
        self,
        monkeypatch,
        capsys,
    ) -> None:
        from bin.bos_cli import approval as approval_cli  # type: ignore[import]
        from bin.bos_cli import federation as fed  # type: ignore[import]

        def _fake_submit_approval(
            proposal_id: str,
            *,
            approver: str,
            reason: str,
            decision: str = "approve",
        ) -> dict:
            assert proposal_id == "proposal-hive-1"
            assert approver == "ops@bos"
            assert reason == "approved"
            assert decision == "approve"
            return {
                "status": "approval_required",
                "proposal_id": "proposal-memory-2",
                "summary": "Approval required for restore on cluster-scope legacy continuity",
                "requested_by": "memory:legacy-continuity",
                "approval_type": "legacy_continuity",
                "governance_scope": "cluster",
                "blast_radius": "cluster",
                "required_fields": ["approval_receipt"],
            }

        monkeypatch.setattr(approval_cli, "submit_approval", _fake_submit_approval)

        class _Args:
            proposal_id = "proposal-hive-1"
            approver = "ops@bos"
            reason = "approved"
            decision = "approve"
            json = False

        try:
            fed.handle_federation_approval_submit(_Args())
        except SystemExit as exc:
            assert exc.code == 1
        else:
            raise AssertionError("Expected handle_federation_approval_submit to exit")

        captured = capsys.readouterr()
        output = captured.out + captured.err
        assert "additional approval" in output
        assert "proposal-memory-2" in output
        assert "Approval required for restore on cluster-scope legacy continuity" in output
        assert "Approval type: legacy_continuity" in output
        assert "Scope: cluster" in output
        assert "Blast radius: cluster" in output
        assert "Required fields: approval_receipt" in output

    def test_handle_federation_approval_submit_prints_denial_context(
        self,
        monkeypatch,
        capsys,
    ) -> None:
        from bin.bos_cli import approval as approval_cli  # type: ignore[import]
        from bin.bos_cli import federation as fed  # type: ignore[import]

        def _fake_submit_approval(
            proposal_id: str,
            *,
            approver: str,
            reason: str,
            decision: str = "approve",
        ) -> dict:
            assert proposal_id == "proposal-hive-1"
            assert approver == "ops@bos"
            assert reason == "denied"
            assert decision == "deny"
            return {
                "status": "denied",
                "proposal_id": proposal_id,
                "decision_id": "decision-2",
                "approver": approver,
                "reason": "Insufficient stakeholder consensus",
            }

        monkeypatch.setattr(approval_cli, "submit_approval", _fake_submit_approval)

        class _Args:
            proposal_id = "proposal-hive-1"
            approver = "ops@bos"
            reason = "denied"
            decision = "deny"
            json = False

        fed.handle_federation_approval_submit(_Args())

        output = capsys.readouterr().out
        assert "Proposal proposal-hive-1 denied" in output
        assert "Decision ID: decision-2" in output
        assert "Denied by: ops@bos" in output
        assert "Reason: Insufficient stakeholder consensus" in output

    def test_handle_federation_approval_pending_prints_results(
        self,
        monkeypatch,
        capsys,
    ) -> None:
        from bin.bos_cli import approval as approval_cli  # type: ignore[import]
        from bin.bos_cli import federation as fed  # type: ignore[import]

        def _fake_list_pending_approvals(*, limit: int = 20) -> dict:
            assert limit == 5
            return {
                "status": "success",
                "count": 1,
                "approvals": [
                    {
                        "proposal_id": "proposal-hive-1",
                        "summary": "Approval required for bos://hive/federate/init_round (cluster)",
                        "uri": "bos://hive/federate/init_round",
                        "requested_by": "governance:hive-federation",
                        "approval_type": "governance",
                        "governance_scope": "cluster",
                        "required_fields": ["consent_acknowledged", "approval_receipt"],
                        "ownership": {
                            "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                        },
                    }
                ],
            }

        monkeypatch.setattr(approval_cli, "list_pending_approvals", _fake_list_pending_approvals)

        class _Args:
            limit = 5
            json = False

        fed.handle_federation_approval_pending(_Args())

        output = capsys.readouterr().out
        assert "proposal-hive-1" in output
        assert "bos://hive/federate/init_round" in output
        assert "Approval type: governance" in output
        assert "Scope: cluster" in output
        assert "Required fields: consent_acknowledged, approval_receipt" in output
        assert "Decision owner: organs/D-Governance/organs/voting/approval_router.py" in output

    def test_handle_federation_approval_pending_json_preserves_metadata(
        self,
        monkeypatch,
        capsys,
    ) -> None:
        from bin.bos_cli import approval as approval_cli  # type: ignore[import]
        from bin.bos_cli import federation as fed  # type: ignore[import]

        def _fake_list_pending_approvals(*, limit: int = 20) -> dict:
            assert limit == 5
            return {
                "status": "success",
                "count": 1,
                "approvals": [
                    {
                        "proposal_id": "proposal-memory-1",
                        "work_id": "gate:bos://memory/archive",
                        "created_at": "2026-03-30T00:00:00+00:00",
                        "summary": "Approval required for archive creation on cluster-scope legacy continuity",
                        "uri": "bos://memory/archive",
                        "requested_by": "memory:legacy-continuity",
                        "approval_type": "legacy_continuity",
                        "governance_scope": "cluster",
                        "blast_radius": "cluster",
                        "required_fields": ["approval_receipt"],
                        "ownership": {
                            "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                            "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                            "ingress_surface": "organs/D-Memory/organs/uri_registrar.py",
                        },
                    }
                ],
            }

        monkeypatch.setattr(approval_cli, "list_pending_approvals", _fake_list_pending_approvals)

        class _Args:
            limit = 5
            json = True

        fed.handle_federation_approval_pending(_Args())

        payload = json.loads(capsys.readouterr().out)
        assert payload["approvals"][0]["proposal_id"] == "proposal-memory-1"
        assert payload["approvals"][0]["work_id"] == "gate:bos://memory/archive"
        assert payload["approvals"][0]["created_at"] == "2026-03-30T00:00:00+00:00"
        assert payload["approvals"][0]["blast_radius"] == "cluster"
        assert (
            payload["approvals"][0]["ownership"]["ingress_surface"]
            == "organs/D-Memory/organs/uri_registrar.py"
        )

    def test_handle_federation_approval_show_prints_result(
        self,
        monkeypatch,
        capsys,
    ) -> None:
        from bin.bos_cli import approval as approval_cli  # type: ignore[import]
        from bin.bos_cli import federation as fed  # type: ignore[import]

        def _fake_get_pending_approval(proposal_id: str) -> dict:
            assert proposal_id == "proposal-memory-1"
            return {
                "status": "success",
                "proposal": {
                    "proposal_id": "proposal-memory-1",
                    "work_id": "gate:bos://memory/archive",
                    "created_at": "2026-03-30T00:00:00+00:00",
                    "summary": "Approval required for archive creation on cluster-scope legacy continuity",
                    "uri": "bos://memory/archive",
                    "requested_by": "memory:legacy-continuity",
                    "approval_type": "legacy_continuity",
                    "governance_scope": "cluster",
                    "blast_radius": "cluster",
                    "required_fields": ["approval_receipt"],
                    "ownership": {
                        "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                        "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                        "ingress_surface": "organs/D-Memory/organs/uri_registrar.py",
                    },
                },
            }

        monkeypatch.setattr(approval_cli, "get_pending_approval", _fake_get_pending_approval)

        class _Args:
            proposal_id = "proposal-memory-1"
            json = False

        fed.handle_federation_approval_show(_Args())

        output = capsys.readouterr().out
        assert "proposal-memory-1" in output
        assert "Work ID: gate:bos://memory/archive" in output
        assert "Created at: 2026-03-30T00:00:00+00:00" in output
        assert "memory:legacy-continuity" in output
        assert "Approval type: legacy_continuity" in output
        assert "Scope: cluster" in output
        assert "Blast radius: cluster" in output
        assert "Required fields: approval_receipt" in output
        assert "Truth owner: organs/D-Governance/organs/voting/approval_router.py" in output

    def test_handle_federation_approval_show_json_preserves_metadata(
        self,
        monkeypatch,
        capsys,
    ) -> None:
        from bin.bos_cli import approval as approval_cli  # type: ignore[import]
        from bin.bos_cli import federation as fed  # type: ignore[import]

        def _fake_get_pending_approval(proposal_id: str) -> dict:
            assert proposal_id == "proposal-hive-1"
            return {
                "status": "success",
                "proposal": {
                    "proposal_id": "proposal-hive-1",
                    "work_id": "gate:bos://hive/federate/init_round",
                    "created_at": "2026-03-30T00:00:00+00:00",
                    "summary": "Approval required for bos://hive/federate/init_round (cluster)",
                    "uri": "bos://hive/federate/init_round",
                    "requested_by": "governance:hive-federation",
                    "approval_type": "governance",
                    "governance_scope": "cluster",
                    "required_fields": ["consent_acknowledged", "approval_receipt"],
                    "ownership": {
                        "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                        "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                        "ingress_surface": "organs/D-Governance/organs/governance/routes/hive.py",
                    },
                },
            }

        monkeypatch.setattr(approval_cli, "get_pending_approval", _fake_get_pending_approval)

        class _Args:
            proposal_id = "proposal-hive-1"
            json = True

        fed.handle_federation_approval_show(_Args())

        payload = json.loads(capsys.readouterr().out)
        assert payload["proposal"]["proposal_id"] == "proposal-hive-1"
        assert payload["proposal"]["work_id"] == "gate:bos://hive/federate/init_round"
        assert payload["proposal"]["created_at"] == "2026-03-30T00:00:00+00:00"
        assert payload["proposal"]["ownership"]["truth_owner"].endswith("voting/approval_router.py")

    def test_handle_federation_approval_pending_empty_is_generic(
        self,
        monkeypatch,
        capsys,
    ) -> None:
        from bin.bos_cli import approval as approval_cli  # type: ignore[import]
        from bin.bos_cli import federation as fed  # type: ignore[import]

        def _fake_list_pending_approvals(*, limit: int = 20) -> dict:
            assert limit == 5
            return {"status": "success", "count": 0, "approvals": []}

        monkeypatch.setattr(approval_cli, "list_pending_approvals", _fake_list_pending_approvals)

        class _Args:
            limit = 5
            json = False

        fed.handle_federation_approval_pending(_Args())

        output = capsys.readouterr().out
        assert "No pending approvals." in output
