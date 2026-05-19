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
# Test Consensus Protocol ≡ Test
# 内涵 ≝ {Test, Consensus, Protocol}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestConsensusProtocol)}
# 功能 ⊢ {Test_Consensus, Consensus_Protocol, Protocol_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import time

from nucleus.Z_Microkernel.mesh.protocols.consensus_protocol import (
    ConsensusProtocol,
    LogEntry,
    NodeRole,
)


class TestElection:
    def test_single_node_wins_immediately(self):
        cp = ConsensusProtocol("node-1")
        assert cp.start_election() is True
        assert cp.role == NodeRole.LEADER

    def test_candidate_needs_majority(self):
        cp = ConsensusProtocol("node-1")
        cp.add_peers(["node-2", "node-3", "node-4"])
        assert cp.start_election() is False
        assert cp.role == NodeRole.CANDIDATE

    def test_wins_with_majority(self):
        cp = ConsensusProtocol("node-1")
        cp.add_peers(["node-2", "node-3"])
        cp.start_election()
        won = cp.receive_vote("node-2", cp.term, True)
        assert won is True
        assert cp.role == NodeRole.LEADER

    def test_rejected_vote_no_win(self):
        cp = ConsensusProtocol("node-1")
        cp.add_peers(["node-2", "node-3"])
        cp.start_election()
        won = cp.receive_vote("node-2", cp.term, False)
        assert won is False

    def test_stale_term_ignored(self):
        cp = ConsensusProtocol("node-1")
        cp.add_peers(["node-2"])
        cp.start_election()
        won = cp.receive_vote("node-2", cp.term - 1, True)
        assert won is False


class TestVoteRequest:
    def test_grant_vote(self):
        cp = ConsensusProtocol("node-2")
        term, granted = cp.request_vote("node-1", 1)
        assert granted is True

    def test_reject_stale_term(self):
        cp = ConsensusProtocol("node-2")
        cp.start_election()  # term becomes 1
        term, granted = cp.request_vote("node-1", 0)
        assert granted is False

    def test_only_one_vote_per_term(self):
        cp = ConsensusProtocol("node-2")
        cp.request_vote("node-1", 1)
        _, granted = cp.request_vote("node-3", 1)
        assert granted is False


class TestHeartbeat:
    def test_accept_heartbeat(self):
        cp = ConsensusProtocol("node-2")
        assert cp.receive_heartbeat("node-1", 1) is True
        assert cp.leader_id == "node-1"

    def test_reject_stale_heartbeat(self):
        cp = ConsensusProtocol("node-2")
        cp.receive_heartbeat("node-1", 5)
        assert cp.receive_heartbeat("node-3", 2) is False

    def test_step_down_on_higher_term(self):
        cp = ConsensusProtocol("node-1")
        cp.start_election()
        assert cp.role == NodeRole.LEADER
        cp.receive_heartbeat("node-2", cp.term + 1)
        assert cp.role == NodeRole.FOLLOWER


class TestLogReplication:
    def test_leader_appends(self):
        cp = ConsensusProtocol("node-1")
        cp.start_election()
        entry = cp.append_entry("schedule_task", {"task_id": "t1"})
        assert entry is not None
        assert entry.command == "schedule_task"

    def test_follower_cannot_append(self):
        cp = ConsensusProtocol("node-1")
        assert cp.append_entry("cmd") is None

    def test_commit_entry(self):
        cp = ConsensusProtocol("node-1")
        cp.start_election()
        cp.append_entry("cmd1")
        assert cp.commit_entry(0) is True
        assert len(cp.get_committed_entries()) == 1

    def test_commit_invalid_index(self):
        cp = ConsensusProtocol("node-1")
        assert cp.commit_entry(999) is False


class TestElectionTimeout:
    def test_timeout_detected(self):
        cp = ConsensusProtocol("node-1", election_timeout=0.01)
        time.sleep(0.02)
        assert cp.is_election_timeout() is True

    def test_no_timeout_recent(self):
        cp = ConsensusProtocol("node-1", election_timeout=10.0)
        assert cp.is_election_timeout() is False


class TestLogEntry:
    def test_defaults(self):
        le = LogEntry(term=1, index=0, command="test")
        assert le.data == {}
        assert le.committed is False
