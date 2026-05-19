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
# Consensus Protocol ≡ Module
# 内涵 ≝ {Consensus, Protocol}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ConsensusProtocol)}
# 功能 ⊢ {Consensus_Protocol, Init_Consensus, Validate_Protocol}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: nucleus
# status: active
# ---

import threading
import time
from dataclasses import dataclass, field
from enum import Enum


class NodeRole(Enum):
    FOLLOWER = "follower"
    CANDIDATE = "candidate"
    LEADER = "leader"


@dataclass
class LogEntry:
    term: int
    index: int
    command: str
    data: dict = field(default_factory=dict)
    committed: bool = False


class ConsensusProtocol:
    """Raft-lite consensus for distributed task scheduling agreement."""

    def __init__(self, node_id: str, election_timeout: float = 2.0):
        self._node_id = node_id
        self._role = NodeRole.FOLLOWER
        self._term = 0
        self._voted_for: str | None = None
        self._log: list[LogEntry] = []
        self._commit_index = -1
        self._leader_id: str | None = None
        self._peers: list[str] = []
        self._votes_received: set[str] = set()
        self._election_timeout = election_timeout
        self._last_heartbeat = time.time()
        self._lock = threading.Lock()

    @property
    def node_id(self) -> str:
        return self._node_id

    @property
    def role(self) -> NodeRole:
        return self._role

    @property
    def term(self) -> int:
        return self._term

    @property
    def leader_id(self) -> str | None:
        return self._leader_id

    def add_peers(self, peers: list[str]) -> None:
        with self._lock:
            for p in peers:
                if p != self._node_id and p not in self._peers:
                    self._peers.append(p)

    def start_election(self) -> bool:
        """Start a leader election. Returns True if won immediately (single node)."""
        with self._lock:
            self._term += 1
            self._role = NodeRole.CANDIDATE
            self._voted_for = self._node_id
            self._votes_received = {self._node_id}
            self._leader_id = None
            # Single node cluster = instant win
            if len(self._peers) == 0:
                self._role = NodeRole.LEADER
                self._leader_id = self._node_id
                return True
            return self._check_majority()

    def receive_vote(self, voter_id: str, term: int, granted: bool) -> bool:
        """Process a vote response. Returns True if won election."""
        with self._lock:
            if term < self._term:
                return False
            if term > self._term:
                self._step_down(term)
                return False
            if self._role != NodeRole.CANDIDATE:
                return False
            if granted:
                self._votes_received.add(voter_id)
            return self._check_majority()

    def request_vote(self, candidate_id: str, candidate_term: int) -> tuple[int, bool]:
        """Handle vote request from a candidate. Returns (term, granted)."""
        with self._lock:
            if candidate_term < self._term:
                return self._term, False
            if candidate_term > self._term:
                self._step_down(candidate_term)
            if self._voted_for is None or self._voted_for == candidate_id:
                self._voted_for = candidate_id
                self._last_heartbeat = time.time()
                return self._term, True
            return self._term, False

    def receive_heartbeat(self, leader_id: str, term: int) -> bool:
        """Handle heartbeat from leader. Returns True if accepted."""
        with self._lock:
            if term < self._term:
                return False
            if term >= self._term:
                self._step_down(term)
            self._leader_id = leader_id
            self._last_heartbeat = time.time()
            return True

    def append_entry(self, command: str, data: dict | None = None) -> LogEntry | None:
        """Leader appends a new log entry. Returns None if not leader."""
        with self._lock:
            if self._role != NodeRole.LEADER:
                return None
            entry = LogEntry(
                term=self._term,
                index=len(self._log),
                command=command,
                data=data or {},
            )
            self._log.append(entry)
            return entry

    def commit_entry(self, index: int) -> bool:
        """Commit a log entry (after replication to majority)."""
        with self._lock:
            if index < 0 or index >= len(self._log):
                return False
            self._log[index].committed = True
            self._commit_index = max(self._commit_index, index)
            return True

    def get_log(self) -> list[LogEntry]:
        with self._lock:
            return list(self._log)

    def get_committed_entries(self) -> list[LogEntry]:
        with self._lock:
            return [e for e in self._log if e.committed]

    def is_election_timeout(self) -> bool:
        return time.time() - self._last_heartbeat > self._election_timeout

    def _check_majority(self) -> bool:
        total = len(self._peers) + 1
        needed = total // 2 + 1
        if len(self._votes_received) >= needed:
            self._role = NodeRole.LEADER
            self._leader_id = self._node_id
            return True
        return False

    def _step_down(self, new_term: int) -> None:
        self._term = new_term
        self._role = NodeRole.FOLLOWER
        self._voted_for = None
        self._votes_received = set()
