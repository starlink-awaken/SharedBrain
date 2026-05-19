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
# Test Gossip Protocol ≡ Test
# 内涵 ≝ {Test, Gossip, Protocol}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGossipProtocol)}
# 功能 ⊢ {Test_Gossip, Gossip_Protocol, Protocol_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import time

from nucleus.Z_Microkernel.mesh.protocols.gossip_protocol import GossipProtocol, MemberState


class TestGossipJoin:
    def test_join_seed_nodes(self):
        gp = GossipProtocol("node-1")
        count = gp.join(["node-2", "node-3", "node-4"])
        assert count == 3
        members = gp.get_members()
        assert len(members) == 4  # self + 3 seeds

    def test_join_ignores_self(self):
        gp = GossipProtocol("node-1")
        count = gp.join(["node-1", "node-2"])
        assert count == 1

    def test_join_deduplicates(self):
        gp = GossipProtocol("node-1")
        gp.join(["node-2"])
        count = gp.join(["node-2", "node-3"])
        assert count == 1  # node-2 already known


class TestGossipPing:
    def test_ping_alive(self):
        gp = GossipProtocol("node-1")
        gp.join(["node-2"])
        assert gp.ping("node-2") is True

    def test_ping_dead(self):
        gp = GossipProtocol("node-1")
        assert gp.ping("nonexistent") is False

    def test_ping_updates_last_seen(self):
        gp = GossipProtocol("node-1")
        gp.join(["node-2"])
        before = gp.get_members()["node-2"].last_seen
        time.sleep(0.01)
        gp.ping("node-2")
        after = gp.get_members()["node-2"].last_seen
        assert after >= before


class TestGossipPingReq:
    def test_ping_req_via_alive(self):
        gp = GossipProtocol("node-1")
        gp.join(["node-2", "node-3"])
        assert gp.ping_req("node-3", via=["node-2"]) is True

    def test_ping_req_via_dead(self):
        gp = GossipProtocol("node-1")
        gp.join(["node-2", "node-3"])
        gp.confirm_dead("node-2")
        gp.confirm_dead("node-3")
        assert gp.ping_req("node-3", via=["node-2"]) is False


class TestGossipDisseminate:
    def test_disseminate_reaches_all(self):
        gp = GossipProtocol("node-1")
        gp.join(["node-2", "node-3"])
        count = gp.disseminate("config_version", "v2.0")
        assert count == 2
        assert gp.get_members()["node-2"].metadata["config_version"] == "v2.0"
        assert gp.get_members()["node-3"].metadata["config_version"] == "v2.0"

    def test_disseminate_skips_dead(self):
        gp = GossipProtocol("node-1")
        gp.join(["node-2", "node-3"])
        gp.confirm_dead("node-3")
        count = gp.disseminate("key", "val")
        assert count == 1


class TestGossipSuspicion:
    def test_suspect_then_confirm(self):
        gp = GossipProtocol("node-1", suspicion_timeout=0.01)
        gp.join(["node-2"])
        gp.suspect("node-2")
        assert gp.get_members()["node-2"].status == "suspect"
        time.sleep(0.02)
        gp.check_suspicion_timeouts()
        assert gp.get_members()["node-2"].status == "dead"

    def test_suspect_refuted(self):
        gp = GossipProtocol("node-1")
        gp.join(["node-2"])
        gp.suspect("node-2")
        gp.refute_suspicion("node-2")
        assert gp.get_members()["node-2"].status == "alive"

    def test_incarnation_increases_on_refute(self):
        gp = GossipProtocol("node-1")
        gp.join(["node-2"])
        old_inc = gp.get_members()["node-2"].incarnation
        gp.suspect("node-2")
        gp.refute_suspicion("node-2")
        assert gp.get_members()["node-2"].incarnation == old_inc + 1


class TestGossipLeave:
    def test_leave_marks_self_dead(self):
        gp = GossipProtocol("node-1")
        gp.join(["node-2"])
        gp.leave()
        assert gp.get_members()["node-1"].status == "dead"

    def test_select_random_peer(self):
        gp = GossipProtocol("node-1")
        gp.join(["node-2", "node-3"])
        peer = gp.select_random_peer()
        assert peer in ("node-2", "node-3")

    def test_select_random_peer_none(self):
        gp = GossipProtocol("node-1")
        assert gp.select_random_peer() is None


class TestMemberState:
    def test_defaults(self):
        ms = MemberState(node_id="test")
        assert ms.status == "alive"
        assert ms.incarnation == 0
        assert ms.metadata == {}
