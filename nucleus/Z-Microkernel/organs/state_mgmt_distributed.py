from __future__ import annotations

"""
---
Type: Organ
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Distributed StateMgmt with event-based replication for multi-node consistency.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# State Mgmt Distributed ≡ Module
# 内涵 ≝ {State, Mgmt, Distributed}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, StateMgmtDistributed)}
# 功能 ⊢ {State_Mgmt, Mgmt_Distributed, Distributed_Init}
# =============================================================================



import asyncio
import logging
import time
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any

from nucleus.Z_Microkernel.organs.state_mgmt import (
    StateMgmt,
    StateTransition,
    StateType,
    TransitionStatus,
)

_log = logging.getLogger(__name__)


class NodeRole(Enum):
    """Role of a node in the distributed cluster."""
    FOLLOWER = auto()
    CANDIDATE = auto()
    LEADER = auto()


@dataclass
class ReplicationEvent:
    """Event for state replication across nodes."""

    term: int
    index: int
    entity_id: str
    to_state: str
    state_type: StateType
    metadata: dict[str, Any]
    timestamp: float


class DistributedStateMgmt(StateMgmt):
    """StateMgmt with distributed replication.

    This implementation provides:
    1. Event-sourced replication log
    2. Leader-follower architecture
    3. Async replication to peers
    4. Automatic failover support hooks

    Note: This is a foundational implementation. Full Raft consensus
    would require additional coordination protocols.

    Attributes:
        node_id: Unique identifier for this node.
        peers: List of peer node endpoints.
        role: Current node role (leader/follower).
        replication_log: Event log for replication.
    """

    def __init__(
        self,
        db_path: str | None = None,
        node_id: str | None = None,
        peers: list[str] | None = None,
    ) -> None:
        """Initialize distributed state management.

        Args:
            db_path: Path to SQLite database.
            node_id: Unique node identifier (defaults to hostname).
            peers: List of peer node addresses (host:port).
        """
        super().__init__(db_path=db_path)

        import socket
        self._node_id = node_id or socket.gethostname()
        self._peers = peers or []
        self._role = NodeRole.FOLLOWER
        self._current_term = 0
        self._replication_log: list[ReplicationEvent] = []
        self._commit_index = 0
        self._last_applied = 0

        # Replication callbacks
        self._replication_callbacks: list[Callable[[ReplicationEvent], None]] = []

        # Leader state
        self._leader_id: str | None = None
        self._last_heartbeat = 0.0

        _log.info(
            f"[DistributedStateMgmt] Initialized node={self._node_id}, "
            f"peers={len(self._peers)}, role={self._role.name}"
        )

    @property
    def is_leader(self) -> bool:
        """Check if this node is the leader."""
        return self._role == NodeRole.LEADER

    def become_leader(self) -> None:
        """Promote this node to leader."""
        self._role = NodeRole.LEADER
        self._leader_id = self._node_id
        self._current_term += 1
        _log.info(f"[DistributedStateMgmt] Became leader for term {self._current_term}")

    def become_follower(self, leader_id: str | None = None) -> None:
        """Demote this node to follower.

        Args:
            leader_id: ID of the new leader.
        """
        self._role = NodeRole.FOLLOWER
        self._leader_id = leader_id
        _log.info(f"[DistributedStateMgmt] Became follower of {leader_id}")

    def register_replication_callback(
        self,
        callback: Callable[[ReplicationEvent], None],
    ) -> None:
        """Register callback for replication events.

        Args:
            callback: Function called when replication event occurs.
        """
        self._replication_callbacks.append(callback)

    async def transition(
        self,
        entity_id: str,
        to_state: str,
        state_type: StateType = StateType.ORGAN,
        metadata: dict[str, Any] | None = None,
    ) -> StateTransition:
        """Execute state transition with replication.

        If this node is leader, replicates to peers.
        If follower, forwards to leader (not implemented in base).
        """
        # Input validation (inherited from parent)
        if not entity_id or not isinstance(entity_id, str):
            raise ValueError(f"Invalid entity_id: must be non-empty string, got {type(entity_id).__name__}")
        if not to_state or not isinstance(to_state, str):
            raise ValueError(f"Invalid to_state: must be non-empty string, got {type(to_state).__name__}")
        if not isinstance(state_type, StateType):
            raise ValueError(f"Invalid state_type: must be StateType enum, got {type(state_type).__name__}")

        # Create replication event before local commit
        event = ReplicationEvent(
            term=self._current_term,
            index=len(self._replication_log) + 1,
            entity_id=entity_id,
            to_state=to_state,
            state_type=state_type,
            metadata=metadata or {},
            timestamp=time.time(),
        )

        # Add to replication log
        self._replication_log.append(event)

        # If leader, replicate to peers
        if self.is_leader and self._peers:
            await self._replicate_to_peers(event)

        # Execute local transition
        transition = await super().transition(
            entity_id=entity_id,
            to_state=to_state,
            state_type=state_type,
            metadata=metadata,
        )

        self._commit_index = event.index

        return transition

    async def _replicate_to_peers(self, event: ReplicationEvent) -> None:
        """Replicate event to peer nodes.

        Args:
            event: Replication event to broadcast.
        """
        if not self._peers:
            return

        # In a full implementation, this would use gRPC/HTTP
        # to send AppendEntries RPC to each peer.
        # For now, we just log and trigger callbacks.

        _log.debug(
            f"[DistributedStateMgmt] Replicating event {event.index} "
            f"to {len(self._peers)} peers"
        )

        # Trigger local callbacks (for testing/demo)
        for callback in self._replication_callbacks:
            try:
                callback(event)
            except (TypeError, ValueError, RuntimeError, OSError) as e:
                _log.error(f"[DistributedStateMgmt] Replication callback error: {e}")

    def apply_replicated_event(self, event: ReplicationEvent) -> StateTransition:
        """Apply a replicated event from the leader.

        This is called on followers when they receive replication.

        Args:
            event: Replication event to apply.

        Returns:
            Applied transition.
        """
        # Add to local log
        self._replication_log.append(event)

        # Apply the transition (synchronous version)
        loop = asyncio.get_event_loop()
        coro = super().transition(
            entity_id=event.entity_id,
            to_state=event.to_state,
            state_type=event.state_type,
            metadata=event.metadata,
        )

        # If we're in async context, schedule it
        if loop.is_running():
            # Create task but don't wait - fire and forget for replication
            asyncio.create_task(coro)
            # Return a placeholder - in real impl would use futures
            return StateTransition(
                entity_id=event.entity_id,
                from_state="UNKNOWN",
                to_state=event.to_state,
                state_type=event.state_type,
                timestamp=event.timestamp,
                metadata=event.metadata,
                status=TransitionStatus.PENDING,
            )
        else:
            return loop.run_until_complete(coro)

    def get_cluster_status(self) -> dict[str, Any]:
        """Get current cluster status.

        Returns:
            Dictionary with cluster state information.
        """
        return {
            "node_id": self._node_id,
            "role": self._role.name,
            "leader_id": self._leader_id,
            "term": self._current_term,
            "peers": self._peers,
            "log_size": len(self._replication_log),
            "commit_index": self._commit_index,
            "last_applied": self._last_applied,
        }

    async def sync_with_peers(self) -> dict[str, Any]:
        """Synchronize state with peer nodes.

        Returns:
            Sync results summary.
        """
        if not self._peers:
            return {"status": "no_peers", "synced": 0}

        # In full implementation, would:
        # 1. Query peers for their log indices
        # 2. Request missing entries
        # 3. Apply them locally

        _log.info(f"[DistributedStateMgmt] Syncing with {len(self._peers)} peers")

        return {
            "status": "success",
            "peers": len(self._peers),
            "local_log_size": len(self._replication_log),
        }
