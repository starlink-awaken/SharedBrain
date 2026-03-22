from __future__ import annotations

"""
---
Type: test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Summary: >
  Unit tests for FederatedHealingCoordinator — consensus-based federated healing
  with quorum voting, patch lifecycle, timeout expiry, and broadcast handling.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_FederatedHealingBridge ≡ Test
# 内涵 ≝ {Test, FederatedHealing, Consensus}
# 外延 ≝ {e | e ∈ D-Gateway ∧ tests(e, FederatedHealingCoordinator)}
# 功能 ⊢ {Propose, Vote, Consensus, Apply, Broadcast, Timeout}
# =============================================================================

import importlib.util
import time
from importlib import import_module
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Bootstrap — ensure project root on sys.path
# ---------------------------------------------------------------------------
if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Gateway.organs.federated_healing_bridge import (
    FederatedHealingCoordinator,
    HealingConsensus,
    HealingEvent,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def coordinator() -> FederatedHealingCoordinator:
    """Return a fresh coordinator with low quorum for easy testing."""
    return FederatedHealingCoordinator(quorum_threshold=0.6, max_pending_patches=100)


@pytest.fixture()
def sample_event() -> HealingEvent:
    """Return a sample HealingEvent for test use."""
    return HealingEvent(
        node_id="node-aaa",
        patch_id="patch-001",
        failure_pattern="ImportError in module X",
        patch_diff="--- a/file.py\n+++ b/file.py\n@@ fix @@",
        validation_result={"passed": True, "tests_run": 5},
        source_node="node-aaa",
    )


# ===========================================================================
# Data model tests
# ===========================================================================


class TestHealingEventModel:
    """Tests for HealingEvent dataclass."""

    def test_healing_event_fields(self, sample_event: HealingEvent) -> None:
        """HealingEvent stores all required fields."""
        assert sample_event.node_id == "node-aaa"
        assert sample_event.patch_id == "patch-001"
        assert sample_event.failure_pattern == "ImportError in module X"
        assert sample_event.patch_diff.startswith("--- a/file.py")
        assert sample_event.validation_result == {"passed": True, "tests_run": 5}
        assert sample_event.source_node == "node-aaa"

    def test_healing_event_has_timestamp(self, sample_event: HealingEvent) -> None:
        """HealingEvent auto-generates a timestamp if not provided."""
        assert sample_event.timestamp > 0
        assert isinstance(sample_event.timestamp, float)

    def test_healing_event_to_dict(self, sample_event: HealingEvent) -> None:
        """HealingEvent serialises to a dictionary."""
        d = sample_event.to_dict()
        assert d["node_id"] == "node-aaa"
        assert d["patch_id"] == "patch-001"
        assert "timestamp" in d

    def test_healing_event_from_dict(self) -> None:
        """HealingEvent can be rebuilt from a dict."""
        data = {
            "node_id": "node-bbb",
            "patch_id": "patch-002",
            "failure_pattern": "OSError",
            "patch_diff": "diff",
            "validation_result": {"passed": False},
            "timestamp": 1234567890.0,
            "source_node": "node-bbb",
        }
        event = HealingEvent.from_dict(data)
        assert event.node_id == "node-bbb"
        assert event.patch_id == "patch-002"
        assert event.timestamp == 1234567890.0


class TestHealingConsensusModel:
    """Tests for HealingConsensus dataclass."""

    def test_consensus_defaults(self) -> None:
        """HealingConsensus starts with empty votes and not approved."""
        c = HealingConsensus(patch_id="p-1", quorum_size=3)
        assert c.patch_id == "p-1"
        assert c.votes == {}
        assert c.quorum_size == 3
        assert c.approved is False

    def test_consensus_has_created_at(self) -> None:
        """HealingConsensus auto-generates created_at timestamp."""
        c = HealingConsensus(patch_id="p-2", quorum_size=2)
        assert c.created_at > 0

    def test_consensus_to_dict(self) -> None:
        """HealingConsensus serialises to dict."""
        c = HealingConsensus(patch_id="p-3", quorum_size=2, votes={"n1": True})
        d = c.to_dict()
        assert d["patch_id"] == "p-3"
        assert d["votes"] == {"n1": True}


# ===========================================================================
# Propose healing
# ===========================================================================


class TestProposeHealing:
    """Tests for propose_healing workflow."""

    async def test_propose_creates_pending_consensus(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """propose_healing creates a pending consensus entry."""
        result = await coordinator.propose_healing(sample_event)
        assert result["status"] == "proposed"
        assert result["patch_id"] == "patch-001"

        consensus = await coordinator.check_consensus("patch-001")
        assert consensus.patch_id == "patch-001"
        assert consensus.approved is False

    async def test_propose_duplicate_patch_rejected(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """Proposing the same patch_id twice returns already_pending."""
        await coordinator.propose_healing(sample_event)
        result = await coordinator.propose_healing(sample_event)
        assert result["status"] == "already_pending"

    async def test_propose_respects_max_pending(
        self,
        sample_event: HealingEvent,
    ) -> None:
        """propose_healing rejects when max_pending_patches is reached."""
        coord = FederatedHealingCoordinator(max_pending_patches=2)
        e1 = HealingEvent(
            node_id="n",
            patch_id="p-1",
            failure_pattern="f",
            patch_diff="d",
            validation_result={},
            source_node="n",
        )
        e2 = HealingEvent(
            node_id="n",
            patch_id="p-2",
            failure_pattern="f",
            patch_diff="d",
            validation_result={},
            source_node="n",
        )
        e3 = HealingEvent(
            node_id="n",
            patch_id="p-3",
            failure_pattern="f",
            patch_diff="d",
            validation_result={},
            source_node="n",
        )
        await coord.propose_healing(e1)
        await coord.propose_healing(e2)
        result = await coord.propose_healing(e3)
        assert result["status"] == "rejected"


# ===========================================================================
# Vote on patch
# ===========================================================================


class TestVoteOnPatch:
    """Tests for vote_on_patch method."""

    async def test_vote_records_approval(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """Voting approved=True is recorded in consensus."""
        await coordinator.propose_healing(sample_event)
        result = await coordinator.vote_on_patch("patch-001", "node-bbb", approved=True)
        assert result["status"] == "vote_recorded"

        consensus = await coordinator.check_consensus("patch-001")
        assert consensus.votes["node-bbb"] is True

    async def test_vote_records_rejection(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """Voting approved=False is recorded in consensus."""
        await coordinator.propose_healing(sample_event)
        result = await coordinator.vote_on_patch("patch-001", "node-ccc", approved=False)
        assert result["status"] == "vote_recorded"

        consensus = await coordinator.check_consensus("patch-001")
        assert consensus.votes["node-ccc"] is False

    async def test_vote_on_unknown_patch_returns_error(
        self,
        coordinator: FederatedHealingCoordinator,
    ) -> None:
        """Voting on non-existent patch returns not_found."""
        result = await coordinator.vote_on_patch("no-such", "node-x", approved=True)
        assert result["status"] == "not_found"

    async def test_duplicate_vote_overwrites(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """A node voting again overwrites its previous vote."""
        await coordinator.propose_healing(sample_event)
        await coordinator.vote_on_patch("patch-001", "node-bbb", approved=True)
        await coordinator.vote_on_patch("patch-001", "node-bbb", approved=False)

        consensus = await coordinator.check_consensus("patch-001")
        assert consensus.votes["node-bbb"] is False


# ===========================================================================
# Consensus / Quorum
# ===========================================================================


class TestConsensus:
    """Tests for check_consensus quorum detection."""

    async def test_quorum_reached_approves(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """Consensus is approved when enough affirmative votes exist."""
        # Register 3 known nodes so quorum = ceil(0.6 * 3) = 2
        coordinator.register_known_node("node-aaa")
        coordinator.register_known_node("node-bbb")
        coordinator.register_known_node("node-ccc")

        await coordinator.propose_healing(sample_event)
        await coordinator.vote_on_patch("patch-001", "node-aaa", approved=True)
        await coordinator.vote_on_patch("patch-001", "node-bbb", approved=True)

        consensus = await coordinator.check_consensus("patch-001")
        assert consensus.approved is True

    async def test_quorum_not_reached_stays_pending(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """Consensus stays unapproved when too few votes."""
        coordinator.register_known_node("node-aaa")
        coordinator.register_known_node("node-bbb")
        coordinator.register_known_node("node-ccc")

        await coordinator.propose_healing(sample_event)
        await coordinator.vote_on_patch("patch-001", "node-aaa", approved=True)

        consensus = await coordinator.check_consensus("patch-001")
        assert consensus.approved is False

    async def test_quorum_with_rejections(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """Quorum counts only affirmative votes."""
        coordinator.register_known_node("node-aaa")
        coordinator.register_known_node("node-bbb")
        coordinator.register_known_node("node-ccc")

        await coordinator.propose_healing(sample_event)
        await coordinator.vote_on_patch("patch-001", "node-aaa", approved=True)
        await coordinator.vote_on_patch("patch-001", "node-bbb", approved=False)
        await coordinator.vote_on_patch("patch-001", "node-ccc", approved=False)

        consensus = await coordinator.check_consensus("patch-001")
        assert consensus.approved is False

    async def test_consensus_unknown_patch_returns_empty(
        self,
        coordinator: FederatedHealingCoordinator,
    ) -> None:
        """check_consensus on unknown patch_id returns not-found consensus."""
        consensus = await coordinator.check_consensus("ghost-patch")
        assert consensus.patch_id == "ghost-patch"
        assert consensus.approved is False
        assert consensus.quorum_size == 0


# ===========================================================================
# Apply approved patch
# ===========================================================================


class TestApplyApprovedPatch:
    """Tests for apply_approved_patch method."""

    async def test_apply_approved_succeeds(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """apply_approved_patch succeeds for a consensus-approved patch."""
        coordinator.register_known_node("node-aaa")
        coordinator.register_known_node("node-bbb")

        await coordinator.propose_healing(sample_event)
        await coordinator.vote_on_patch("patch-001", "node-aaa", approved=True)
        await coordinator.vote_on_patch("patch-001", "node-bbb", approved=True)

        # Force quorum evaluation
        await coordinator.check_consensus("patch-001")

        result = await coordinator.apply_approved_patch("patch-001")
        assert result["status"] == "applied"

    async def test_apply_unapproved_patch_rejected(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """apply_approved_patch rejects patches without consensus."""
        await coordinator.propose_healing(sample_event)
        result = await coordinator.apply_approved_patch("patch-001")
        assert result["status"] == "not_approved"

    async def test_apply_unknown_patch_returns_error(
        self,
        coordinator: FederatedHealingCoordinator,
    ) -> None:
        """apply_approved_patch on unknown patch returns not_found."""
        result = await coordinator.apply_approved_patch("nope")
        assert result["status"] == "not_found"


# ===========================================================================
# Receive broadcast
# ===========================================================================


class TestReceiveHealingBroadcast:
    """Tests for receive_healing_broadcast handler."""

    async def test_receive_valid_broadcast(
        self,
        coordinator: FederatedHealingCoordinator,
    ) -> None:
        """receive_healing_broadcast registers an incoming healing event."""
        event_data = {
            "node_id": "node-remote",
            "patch_id": "patch-remote-1",
            "failure_pattern": "TimeoutError",
            "patch_diff": "--- fix ---",
            "validation_result": {"passed": True},
            "timestamp": time.time(),
            "source_node": "node-remote",
        }
        result = await coordinator.receive_healing_broadcast(event_data)
        assert result["status"] in {"proposed", "received"}

    async def test_receive_broadcast_missing_fields(
        self,
        coordinator: FederatedHealingCoordinator,
    ) -> None:
        """receive_healing_broadcast rejects malformed data."""
        result = await coordinator.receive_healing_broadcast({"node_id": "x"})
        assert result["status"] == "error"


# ===========================================================================
# Pending patches and history
# ===========================================================================


class TestPendingAndHistory:
    """Tests for get_pending_patches and get_healing_history."""

    async def test_pending_patches_lists_pending(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """get_pending_patches returns all pending patch summaries."""
        await coordinator.propose_healing(sample_event)
        pending = await coordinator.get_pending_patches()
        assert len(pending) == 1
        assert pending[0]["patch_id"] == "patch-001"

    async def test_history_records_applied(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """get_healing_history includes applied patches."""
        coordinator.register_known_node("node-aaa")
        coordinator.register_known_node("node-bbb")

        await coordinator.propose_healing(sample_event)
        await coordinator.vote_on_patch("patch-001", "node-aaa", approved=True)
        await coordinator.vote_on_patch("patch-001", "node-bbb", approved=True)
        await coordinator.check_consensus("patch-001")
        await coordinator.apply_approved_patch("patch-001")

        history = await coordinator.get_healing_history(limit=10)
        assert len(history) >= 1
        assert any(h["patch_id"] == "patch-001" for h in history)

    async def test_history_respects_limit(
        self,
        coordinator: FederatedHealingCoordinator,
    ) -> None:
        """get_healing_history caps results at the requested limit."""
        for i in range(5):
            e = HealingEvent(
                node_id="n",
                patch_id=f"p-{i}",
                failure_pattern="f",
                patch_diff="d",
                validation_result={},
                source_node="n",
            )
            await coordinator.propose_healing(e)

        # Approve and apply all
        coordinator.register_known_node("n")
        for i in range(5):
            await coordinator.vote_on_patch(f"p-{i}", "n", approved=True)
            await coordinator.check_consensus(f"p-{i}")
            await coordinator.apply_approved_patch(f"p-{i}")

        history = await coordinator.get_healing_history(limit=3)
        assert len(history) <= 3


# ===========================================================================
# Timeout expiry
# ===========================================================================


class TestTimeoutExpiry:
    """Tests for expired patch cleanup."""

    async def test_expired_patches_removed(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """Patches older than timeout are purged from pending."""
        await coordinator.propose_healing(sample_event)

        # Artificially age the consensus entry
        consensus = coordinator._pending_consensus["patch-001"]
        consensus.created_at = time.time() - 400  # > 300s timeout

        coordinator.cleanup_expired_patches()

        pending = await coordinator.get_pending_patches()
        assert len(pending) == 0

    async def test_non_expired_patches_kept(
        self,
        coordinator: FederatedHealingCoordinator,
        sample_event: HealingEvent,
    ) -> None:
        """Recent patches survive cleanup."""
        await coordinator.propose_healing(sample_event)
        coordinator.cleanup_expired_patches()

        pending = await coordinator.get_pending_patches()
        assert len(pending) == 1


# ===========================================================================
# call() BOS-URI handler
# ===========================================================================


class TestCallDispatch:
    """Tests for the call() BOS-URI action dispatcher."""

    async def test_call_propose(
        self,
        coordinator: FederatedHealingCoordinator,
    ) -> None:
        """call('propose', ...) routes to propose_healing."""
        params = {
            "node_id": "n1",
            "patch_id": "cp-1",
            "failure_pattern": "err",
            "patch_diff": "diff",
            "validation_result": {},
            "source_node": "n1",
        }
        result = coordinator.call("propose", params)
        assert result["status"] == "proposed"

    async def test_call_vote(
        self,
        coordinator: FederatedHealingCoordinator,
    ) -> None:
        """call('vote', ...) routes to vote_on_patch."""
        params = {
            "node_id": "n1",
            "patch_id": "cv-1",
            "failure_pattern": "err",
            "patch_diff": "diff",
            "validation_result": {},
            "source_node": "n1",
        }
        coordinator.call("propose", params)
        result = coordinator.call(
            "vote",
            {
                "patch_id": "cv-1",
                "node_id": "voter-1",
                "approved": True,
            },
        )
        assert result["status"] == "vote_recorded"

    async def test_call_unknown_action(
        self,
        coordinator: FederatedHealingCoordinator,
    ) -> None:
        """call() with unknown action returns error."""
        result = coordinator.call("nonexistent_action", {})
        assert result["status"] == "error"
