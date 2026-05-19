from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: AGENTS.md
Layer: L3
Summary: >
  FederatedHealingCoordinator — Consensus-based federated healing bridge.
  Coordinates cross-node healing patches via quorum voting, timeout-based
  lifecycle management, and structured broadcast handling.
Constraint: 'Layer ≤ L3 (D-Gateway); no reverse imports from nucleus'
---
"""


import asyncio
import logging
import math
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# FederatedHealingBridge ≡ Organ
# 内涵 ≝ {Consensus, Quorum, FederatedHealing}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, FederatedHealingCoordinator)}
# 功能 ⊢ {Propose, Vote, Consensus, Apply, Broadcast, Timeout}
# =============================================================================

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------

_REQUIRED_EVENT_FIELDS = frozenset(
    {
        "node_id",
        "patch_id",
        "failure_pattern",
        "patch_diff",
        "validation_result",
        "source_node",
    }
)


@dataclass
class HealingEvent:
    """A healing patch event proposed by a federation node."""

    node_id: str
    patch_id: str
    failure_pattern: str
    patch_diff: str
    validation_result: dict[str, Any]
    source_node: str
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        return {
            "node_id": self.node_id,
            "patch_id": self.patch_id,
            "failure_pattern": self.failure_pattern,
            "patch_diff": self.patch_diff,
            "validation_result": self.validation_result,
            "source_node": self.source_node,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> HealingEvent:
        """Construct a HealingEvent from a dictionary."""
        return cls(
            node_id=data["node_id"],
            patch_id=data["patch_id"],
            failure_pattern=data["failure_pattern"],
            patch_diff=data["patch_diff"],
            validation_result=data.get("validation_result", {}),
            source_node=data.get("source_node", data["node_id"]),
            timestamp=data.get("timestamp", time.time()),
        )


@dataclass
class HealingConsensus:
    """Tracks votes and quorum state for a proposed healing patch."""

    patch_id: str
    quorum_size: int
    votes: dict[str, bool] = field(default_factory=dict)
    approved: bool = False
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dictionary."""
        return {
            "patch_id": self.patch_id,
            "quorum_size": self.quorum_size,
            "votes": dict(self.votes),
            "approved": self.approved,
            "created_at": self.created_at,
        }


# ---------------------------------------------------------------------------
# FederatedHealingCoordinator
# ---------------------------------------------------------------------------


class FederatedHealingCoordinator(BaseMembrane):
    """Consensus-based federated healing bridge.

    Coordinates cross-node healing patches through a quorum voting protocol:
      1. A node *proposes* a healing patch with a diff and validation result.
      2. Other nodes *vote* on whether to approve the patch.
      3. When affirmative votes ≥ ``ceil(quorum_threshold × known_nodes)``
         the patch is considered *approved*.
      4. Approved patches may be *applied* locally by any participating node.

    Pending patches expire after ``patch_timeout_s`` seconds (default 300).
    """

    def __init__(
        self,
        quorum_threshold: float = 0.6,
        max_pending_patches: int = 100,
        patch_timeout_s: float = 300.0,
    ) -> None:
        super().__init__(
            metadata_path="organs/D-Gateway/organs/federated_healing_bridge.py",
        )
        self._quorum_threshold = quorum_threshold
        self._max_pending = max_pending_patches
        self._patch_timeout_s = patch_timeout_s

        # --- in-memory state ---
        self._pending_consensus: dict[str, HealingConsensus] = {}
        self._pending_events: dict[str, HealingEvent] = {}
        self._known_nodes: set[str] = set()
        self._healing_history: deque[dict[str, Any]] = deque(maxlen=500)

        _log.info(
            "FederatedHealingCoordinator initialised (quorum=%.1f%%, max_pending=%d, timeout=%ds)",
            quorum_threshold * 100,
            max_pending_patches,
            int(patch_timeout_s),
        )

    # ------------------------------------------------------------------
    # Node registry helpers
    # ------------------------------------------------------------------

    def register_known_node(self, node_id: str) -> None:
        """Register a federation peer so it counts toward quorum size."""
        self._known_nodes.add(node_id)

    def unregister_known_node(self, node_id: str) -> None:
        """Remove a federation peer."""
        self._known_nodes.discard(node_id)

    # ------------------------------------------------------------------
    # Quorum helpers
    # ------------------------------------------------------------------

    def _compute_quorum_size(self) -> int:
        """Return the number of affirmative votes required for approval."""
        n = len(self._known_nodes)
        if n == 0:
            return 1  # Degenerate case — at least one vote
        return max(1, math.ceil(self._quorum_threshold * n))

    # ------------------------------------------------------------------
    # Core async API
    # ------------------------------------------------------------------

    async def propose_healing(self, event: HealingEvent) -> dict[str, Any]:
        """Propose a healing patch to the federation for consensus voting.

        Returns ``{"status": "proposed", "patch_id": ...}`` on success.
        """
        patch_id = event.patch_id

        if patch_id in self._pending_consensus:
            _log.debug("Patch %s already pending — skipping duplicate proposal", patch_id)
            return {"status": "already_pending", "patch_id": patch_id}

        if len(self._pending_consensus) >= self._max_pending:
            _log.warning(
                "Max pending patches (%d) reached — rejecting %s",
                self._max_pending,
                patch_id,
            )
            return {"status": "rejected", "reason": "max_pending_reached", "patch_id": patch_id}

        quorum = self._compute_quorum_size()
        consensus = HealingConsensus(patch_id=patch_id, quorum_size=quorum)

        self._pending_consensus[patch_id] = consensus
        self._pending_events[patch_id] = event

        _log.info(
            "Healing patch %s proposed by %s (quorum=%d)",
            patch_id,
            event.source_node,
            quorum,
        )
        return {"status": "proposed", "patch_id": patch_id, "quorum_size": quorum}

    async def vote_on_patch(
        self,
        patch_id: str,
        node_id: str,
        *,
        approved: bool,
    ) -> dict[str, Any]:
        """Cast a vote on a pending healing patch.

        Returns ``{"status": "vote_recorded"}`` on success.
        """
        consensus = self._pending_consensus.get(patch_id)
        if consensus is None:
            return {"status": "not_found", "patch_id": patch_id}

        consensus.votes[node_id] = approved
        _log.info(
            "Vote on %s by %s: %s (%d/%d votes)",
            patch_id,
            node_id,
            "APPROVE" if approved else "REJECT",
            len(consensus.votes),
            consensus.quorum_size,
        )
        return {"status": "vote_recorded", "patch_id": patch_id, "node_id": node_id}

    async def check_consensus(self, patch_id: str) -> HealingConsensus:
        """Check whether quorum has been reached for a patch.

        Returns the (possibly updated) ``HealingConsensus`` object.
        If the patch_id is unknown, returns a sentinel with ``quorum_size=0``.
        """
        consensus = self._pending_consensus.get(patch_id)
        if consensus is None:
            return HealingConsensus(patch_id=patch_id, quorum_size=0)

        # Recalculate quorum (nodes may have joined/left)
        consensus.quorum_size = self._compute_quorum_size()

        affirmative = sum(1 for v in consensus.votes.values() if v)
        if affirmative >= consensus.quorum_size:
            consensus.approved = True
            _log.info(
                "Patch %s APPROVED (%d/%d affirmative)",
                patch_id,
                affirmative,
                consensus.quorum_size,
            )
        else:
            consensus.approved = False

        return consensus

    async def apply_approved_patch(self, patch_id: str) -> dict[str, Any]:
        """Apply a patch that has reached consensus approval.

        Returns ``{"status": "applied"}`` on success.
        """
        consensus = self._pending_consensus.get(patch_id)
        if consensus is None:
            return {"status": "not_found", "patch_id": patch_id}

        if not consensus.approved:
            return {"status": "not_approved", "patch_id": patch_id}

        event = self._pending_events.get(patch_id)
        if event is None:
            return {"status": "error", "message": "event_data_missing"}

        # Record in history
        history_entry = {
            "patch_id": patch_id,
            "action": "applied",
            "source_node": event.source_node,
            "failure_pattern": event.failure_pattern,
            "votes": dict(consensus.votes),
            "timestamp": time.time(),
        }
        self._healing_history.append(history_entry)

        # Remove from pending
        self._pending_consensus.pop(patch_id, None)
        self._pending_events.pop(patch_id, None)

        _log.info("Patch %s applied locally (source=%s)", patch_id, event.source_node)
        return {"status": "applied", "patch_id": patch_id}

    async def receive_healing_broadcast(
        self,
        event_data: dict[str, Any],
    ) -> dict[str, Any]:
        """Handle an incoming healing broadcast from the federation.

        Validates required fields and proposes the event for local consensus.
        """
        missing = _REQUIRED_EVENT_FIELDS - set(event_data.keys())
        if missing:
            _log.warning("Broadcast rejected — missing fields: %s", missing)
            return {"status": "error", "missing_fields": sorted(missing)}

        try:
            event = HealingEvent.from_dict(event_data)
        except (KeyError, TypeError, ValueError) as exc:
            _log.warning("Broadcast parse error: %s", exc)
            return {"status": "error", "message": str(exc)}

        result = await self.propose_healing(event)
        if result["status"] == "proposed":
            return {"status": "proposed", "patch_id": event.patch_id}
        return result

    async def get_pending_patches(self) -> list[dict[str, Any]]:
        """Return summaries of all pending (unapplied) patches."""
        self.cleanup_expired_patches()
        results: list[dict[str, Any]] = []
        for pid, consensus in self._pending_consensus.items():
            event = self._pending_events.get(pid)
            results.append(
                {
                    "patch_id": pid,
                    "approved": consensus.approved,
                    "votes": len(consensus.votes),
                    "quorum_size": consensus.quorum_size,
                    "source_node": event.source_node if event else "unknown",
                    "age_s": round(time.time() - consensus.created_at, 1),
                }
            )
        return results

    async def get_healing_history(self, limit: int = 50) -> list[dict[str, Any]]:
        """Return the most recent healing history entries."""
        items = list(self._healing_history)
        return items[-limit:]

    # ------------------------------------------------------------------
    # Timeout / cleanup
    # ------------------------------------------------------------------

    def cleanup_expired_patches(self) -> int:
        """Remove pending patches that have exceeded the timeout window.

        Returns the number of patches removed.
        """
        now = time.time()
        expired: list[str] = [
            pid
            for pid, c in self._pending_consensus.items()
            if (now - c.created_at) > self._patch_timeout_s
        ]
        for pid in expired:
            _log.info("Patch %s expired (timeout=%ds)", pid, int(self._patch_timeout_s))
            self._healing_history.append(
                {
                    "patch_id": pid,
                    "action": "expired",
                    "timestamp": now,
                }
            )
            self._pending_consensus.pop(pid, None)
            self._pending_events.pop(pid, None)
        return len(expired)

    # ------------------------------------------------------------------
    # BOS-URI call() dispatcher  (sync _handle_* pattern per BaseMembrane)
    # ------------------------------------------------------------------

    @staticmethod
    def _run_coro(coro: object) -> object:
        """Run a coroutine from a sync context, handling nested loops."""
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop is not None and loop.is_running():
            # Inside an already-running loop (e.g. pytest-asyncio):
            # create a task so the coroutine executes on the current loop.
            import concurrent.futures

            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                return pool.submit(asyncio.run, coro).result(timeout=10)

        return asyncio.run(coro)

    def _handle_propose(self, params: dict[str, Any]) -> dict[str, Any]:
        event = HealingEvent.from_dict(params)
        return self._run_coro(self.propose_healing(event))

    def _handle_vote(self, params: dict[str, Any]) -> dict[str, Any]:
        return self._run_coro(
            self.vote_on_patch(
                patch_id=params["patch_id"],
                node_id=params["node_id"],
                approved=params.get("approved", False),
            )
        )

    def _handle_check_consensus(self, params: dict[str, Any]) -> dict[str, Any]:
        c = self._run_coro(self.check_consensus(params["patch_id"]))
        return c.to_dict()

    def _handle_apply(self, params: dict[str, Any]) -> dict[str, Any]:
        return self._run_coro(self.apply_approved_patch(params["patch_id"]))

    def _handle_receive_broadcast(self, params: dict[str, Any]) -> dict[str, Any]:
        return self._run_coro(self.receive_healing_broadcast(params))

    def _handle_pending(self, params: dict[str, Any]) -> dict[str, Any]:
        patches = self._run_coro(self.get_pending_patches())
        return {"status": "ok", "patches": patches}

    def _handle_history(self, params: dict[str, Any]) -> dict[str, Any]:
        limit = params.get("limit", 50)
        entries = self._run_coro(self.get_healing_history(limit=limit))
        return {"status": "ok", "history": entries}
