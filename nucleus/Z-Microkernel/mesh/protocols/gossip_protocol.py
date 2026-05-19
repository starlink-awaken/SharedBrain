from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Gossip Protocol ≡ Module
# 内涵 ≝ {Gossip, Protocol}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, GossipProtocol)}
# 功能 ⊢ {Gossip_Protocol, Init_Gossip, Validate_Protocol}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: nucleus
# status: active
# ---

import random
import threading
import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class MemberState:
    node_id: str
    status: str = "alive"  # alive, suspect, dead
    incarnation: int = 0
    metadata: dict = field(default_factory=dict)
    last_seen: float = field(default_factory=time.time)


class GossipProtocol:
    """SWIM-lite protocol for disseminating node state across federation.
    Uses in-process message passing (wire to real transport later)."""

    def __init__(self, node_id: str, suspicion_timeout: float = 5.0):
        self._node_id = node_id
        self._members: dict[str, MemberState] = {}
        self._suspicions: dict[str, float] = {}
        self._incarnation: int = 0
        self._updates: dict[str, Any] = {}  # dissemination buffer
        self._suspicion_timeout = suspicion_timeout
        self._lock = threading.Lock()
        self._running = False
        # Register self
        self._members[node_id] = MemberState(node_id=node_id, status="alive")

    @property
    def node_id(self) -> str:
        return self._node_id

    def join(self, seed_nodes: list[str]) -> int:
        """Join gossip group via seed nodes. Returns discovered peers count."""
        with self._lock:
            discovered = 0
            for seed in seed_nodes:
                if seed != self._node_id and seed not in self._members:
                    self._members[seed] = MemberState(node_id=seed, status="alive")
                    discovered += 1
            self._running = True
            return discovered

    def leave(self):
        """Gracefully leave the gossip group."""
        with self._lock:
            self._running = False
            if self._node_id in self._members:
                self._members[self._node_id].status = "dead"

    def ping(self, target_id: str) -> bool:
        """Direct ping a member. Returns True if alive."""
        with self._lock:
            member = self._members.get(target_id)
            if member is None or member.status == "dead":
                return False
            member.last_seen = time.time()
            return True

    def ping_req(self, target_id: str, via: list[str]) -> bool:
        """Indirect ping via intermediary nodes (SWIM protocol)."""
        for intermediary in via:
            if intermediary in self._members and self._members[intermediary].status == "alive":
                if self.ping(target_id):
                    return True
        return False

    def disseminate(self, key: str, value: Any) -> int:
        """Disseminate a key-value update to all alive members."""
        with self._lock:
            self._updates[key] = value
            notified = 0
            for mid, member in self._members.items():
                if mid != self._node_id and member.status == "alive":
                    member.metadata[key] = value
                    notified += 1
            return notified

    def get_members(self) -> dict[str, MemberState]:
        """Get current membership view."""
        with self._lock:
            return dict(self._members)

    def suspect(self, node_id: str):
        """Mark a node as suspected dead."""
        with self._lock:
            if node_id in self._members:
                self._members[node_id].status = "suspect"
                self._suspicions[node_id] = time.time()

    def confirm_dead(self, node_id: str):
        """Confirm a suspected node is dead after timeout."""
        with self._lock:
            if node_id in self._members:
                self._members[node_id].status = "dead"
                self._suspicions.pop(node_id, None)

    def refute_suspicion(self, node_id: str):
        """Refute suspicion — node proved alive."""
        with self._lock:
            if node_id in self._members and self._members[node_id].status == "suspect":
                self._members[node_id].status = "alive"
                self._members[node_id].last_seen = time.time()
                self._members[node_id].incarnation += 1
                self._suspicions.pop(node_id, None)

    def check_suspicion_timeouts(self):
        """Check if any suspected nodes should be confirmed dead."""
        now = time.time()
        with self._lock:
            expired = [
                nid for nid, t in self._suspicions.items() if now - t > self._suspicion_timeout
            ]
        for nid in expired:
            self.confirm_dead(nid)

    def select_random_peer(self) -> str | None:
        """Select a random alive peer for gossip round."""
        with self._lock:
            alive = [
                m
                for m in self._members
                if m != self._node_id and self._members[m].status == "alive"
            ]
            return random.choice(alive) if alive else None
