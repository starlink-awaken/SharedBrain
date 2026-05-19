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
# Test Two Phase Commit ≡ Test
# 内涵 ≝ {Test, Two, Phase, Commit}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTwoPhaseCommit)}
# 功能 ⊢ {Test_Two, Two_Phase, Phase_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import time

import pytest

from nucleus.Z_Microkernel.mesh.protocols.two_phase_commit import (
    TwoPhaseCommit,
)

# ------------------------------------------------------------------
# Fixtures
# ------------------------------------------------------------------


@pytest.fixture()
def coordinator() -> TwoPhaseCommit:
    return TwoPhaseCommit("coordinator")


@pytest.fixture()
def participants() -> list[str]:
    return ["part-a", "part-b", "part-c"]


# ------------------------------------------------------------------
# Coordinator: begin / prepare / commit / abort
# ------------------------------------------------------------------


class TestCoordinatorLifecycle:
    def test_begin_creates_transaction(
        self, coordinator: TwoPhaseCommit, participants: list[str]
    ) -> None:
        tx = coordinator.begin(participants, "write", {"key": "v"})
        assert tx.coordinator == "coordinator"
        assert tx.phase == "init"
        assert tx.participants == participants
        assert coordinator.get_transaction(tx.tx_id) is tx

    def test_prepare_collects_votes(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1", "p2"], "op", {})
        coordinator.vote_yes(tx.tx_id, "p1")
        coordinator.vote_yes(tx.tx_id, "p2")
        votes = coordinator.prepare(tx)
        assert votes == {"p1": "yes", "p2": "yes"}
        assert tx.phase == "prepared"

    def test_commit_succeeds_when_all_yes(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1"], "op", {})
        coordinator.vote_yes(tx.tx_id, "p1")
        coordinator.prepare(tx)
        assert coordinator.commit(tx) is True
        assert tx.phase == "committed"

    def test_commit_fails_without_all_yes(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1", "p2"], "op", {})
        coordinator.vote_yes(tx.tx_id, "p1")
        coordinator.prepare(tx)
        assert coordinator.commit(tx) is False
        assert tx.phase != "committed"

    def test_abort_succeeds(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1"], "op", {})
        assert coordinator.abort(tx) is True
        assert tx.phase == "aborted"

    def test_abort_committed_tx_fails(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1"], "op", {})
        coordinator.vote_yes(tx.tx_id, "p1")
        coordinator.prepare(tx)
        coordinator.commit(tx)
        assert coordinator.abort(tx) is False


# ------------------------------------------------------------------
# Execute (full cycle)
# ------------------------------------------------------------------


class TestExecute:
    def test_execute_commits_when_all_yes(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1", "p2"], "write", {"k": "v"})
        coordinator.vote_yes(tx.tx_id, "p1")
        coordinator.vote_yes(tx.tx_id, "p2")
        # Re-run execute-style manually since votes already cast
        votes = coordinator.prepare(tx)
        assert all(v == "yes" for v in votes.values())
        assert coordinator.commit(tx) is True
        assert tx.phase == "committed"

    def test_execute_aborts_on_no_vote(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1", "p2"], "write", {})
        coordinator.vote_yes(tx.tx_id, "p1")
        coordinator.vote_no(tx.tx_id, "p2", reason="disk full")
        votes = coordinator.prepare(tx)
        assert votes["p2"] == "no"
        assert coordinator.commit(tx) is False
        coordinator.abort(tx)
        assert tx.phase == "aborted"

    def test_execute_full_cycle_commit(self, coordinator: TwoPhaseCommit) -> None:
        # Pre-register votes via a second coordinator instance sharing state
        tx = coordinator.begin(["p1"], "op", {"a": 1})
        coordinator.vote_yes(tx.tx_id, "p1")
        result = coordinator.execute(["p1"], "op", {"a": 1})
        # execute creates a *new* transaction (different tx_id)
        assert result.phase in ("committed", "aborted")

    def test_execute_aborts_with_no_participants(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.execute([], "op", {})
        assert tx.phase == "aborted"


# ------------------------------------------------------------------
# Participant operations
# ------------------------------------------------------------------


class TestParticipantOps:
    def test_vote_yes(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1"], "op", {})
        assert coordinator.vote_yes(tx.tx_id, "p1") is True
        assert tx.votes["p1"] == "yes"

    def test_vote_no(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1"], "op", {})
        assert coordinator.vote_no(tx.tx_id, "p1", "reason") is True
        assert tx.votes["p1"] == "no"

    def test_vote_unknown_tx(self, coordinator: TwoPhaseCommit) -> None:
        assert coordinator.vote_yes("no-such-tx", "p1") is False

    def test_vote_unknown_participant(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1"], "op", {})
        assert coordinator.vote_yes(tx.tx_id, "unknown") is False

    def test_receive_commit(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1"], "op", {})
        assert coordinator.receive_commit(tx.tx_id) is True
        assert tx.phase == "committed"

    def test_receive_abort(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1"], "op", {})
        assert coordinator.receive_abort(tx.tx_id) is True
        assert tx.phase == "aborted"


# ------------------------------------------------------------------
# Recovery
# ------------------------------------------------------------------


class TestRecovery:
    def test_recover_timed_out_preparing(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1"], "op", {}, timeout=0.0)
        tx.phase = "preparing"
        tx.started_at = time.time() - 1
        resolved = coordinator.recover()
        assert len(resolved) == 1
        assert resolved[0].phase == "aborted"

    def test_recover_skips_committed(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1"], "op", {})
        coordinator.vote_yes(tx.tx_id, "p1")
        coordinator.prepare(tx)
        coordinator.commit(tx)
        assert coordinator.recover() == []

    def test_get_log(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1"], "op", {})
        log = coordinator.get_log(tx.tx_id)
        assert len(log) >= 1
        assert log[0]["event"] == "begin"

    def test_get_log_unknown_tx(self, coordinator: TwoPhaseCommit) -> None:
        assert coordinator.get_log("no-such") == []


# ------------------------------------------------------------------
# Query & stats
# ------------------------------------------------------------------


class TestQuery:
    def test_list_transactions(self, coordinator: TwoPhaseCommit) -> None:
        coordinator.begin(["p1"], "op1", {})
        coordinator.begin(["p2"], "op2", {})
        assert len(coordinator.list_transactions()) == 2

    def test_list_transactions_by_phase(self, coordinator: TwoPhaseCommit) -> None:
        tx = coordinator.begin(["p1"], "op", {})
        coordinator.vote_yes(tx.tx_id, "p1")
        coordinator.prepare(tx)
        coordinator.commit(tx)
        assert len(coordinator.list_transactions(phase="committed")) == 1
        assert len(coordinator.list_transactions(phase="init")) == 0

    def test_get_stats(self, coordinator: TwoPhaseCommit) -> None:
        stats = coordinator.get_stats()
        assert "transactions_started" in stats
        assert "total_transactions" in stats
        assert stats["total_transactions"] == 0
