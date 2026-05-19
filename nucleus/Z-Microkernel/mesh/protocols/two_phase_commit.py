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
# Two Phase Commit ≡ Module
# 内涵 ≝ {Two, Phase, Commit}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, TwoPhaseCommit)}
# 功能 ⊢ {Two_Phase, Phase_Commit, Commit_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: mesh
# status: active
# ---

import logging
import threading
import time
import uuid
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class Transaction:
    tx_id: str
    coordinator: str  # node_id of coordinator
    participants: list[str]  # node_ids
    operation: str
    data: dict
    phase: str = "init"  # init, preparing, prepared, committing, committed, aborting, aborted
    votes: dict = field(default_factory=dict)  # node_id → "yes"|"no"|"timeout"
    started_at: float = field(default_factory=time.time)
    timeout: float = 30.0
    log_entries: list[dict] = field(default_factory=list)


class TwoPhaseCommit:
    """Distributed 2PC protocol for cross-node transactions.

    Phase 1 (Prepare):
    - Coordinator sends PREPARE to all participants
    - Participants vote YES (can commit) or NO (must abort)
    - Wait for all votes or timeout

    Phase 2 (Commit/Abort):
    - If all YES → send COMMIT to all
    - If any NO or timeout → send ABORT to all

    Features:
    - Persistent transaction log for recovery
    - Timeout handling with automatic abort
    - Participant failure detection
    """

    DEFAULT_TIMEOUT = 30.0

    def __init__(self, node_id: str, config: dict | None = None) -> None:
        self.node_id = node_id
        self.config = config or {}
        self._lock = threading.Lock()
        self._transactions: dict[str, Transaction] = {}
        self._stats = {
            "transactions_started": 0,
            "transactions_committed": 0,
            "transactions_aborted": 0,
            "votes_yes": 0,
            "votes_no": 0,
            "timeouts": 0,
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _log_event(self, tx: Transaction, event: str, details: dict | None = None) -> None:
        entry = {
            "event": event,
            "phase": tx.phase,
            "timestamp": time.time(),
            **(details or {}),
        }
        tx.log_entries.append(entry)
        logger.debug("TX %s: %s (phase=%s)", tx.tx_id, event, tx.phase)

    def _is_timed_out(self, tx: Transaction) -> bool:
        return time.time() - tx.started_at > tx.timeout

    # ------------------------------------------------------------------
    # Coordinator operations
    # ------------------------------------------------------------------

    def begin(
        self,
        participants: list[str],
        operation: str,
        data: dict,
        timeout: float | None = None,
    ) -> Transaction:
        tx = Transaction(
            tx_id=str(uuid.uuid4()),
            coordinator=self.node_id,
            participants=list(participants),
            operation=operation,
            data=dict(data),
            timeout=timeout if timeout is not None else self.DEFAULT_TIMEOUT,
        )
        with self._lock:
            self._transactions[tx.tx_id] = tx
            self._stats["transactions_started"] += 1
        self._log_event(tx, "begin", {"participants": participants, "operation": operation})
        return tx

    def prepare(self, tx: Transaction) -> dict[str, str]:
        """Send prepare to all participants, collect votes.

        In this in-process simulation the votes must be cast externally via
        ``vote_yes`` / ``vote_no`` *before* calling ``prepare``, or
        participants that have not yet voted are treated as timeouts when the
        transaction has exceeded its deadline.
        """
        with self._lock:
            tx.phase = "preparing"
        self._log_event(tx, "prepare_sent")

        # Check for timeout on missing votes
        if self._is_timed_out(tx):
            with self._lock:
                for p in tx.participants:
                    if p not in tx.votes:
                        tx.votes[p] = "timeout"
                        self._stats["timeouts"] += 1

        with self._lock:
            tx.phase = "prepared"
            votes = dict(tx.votes)
        self._log_event(tx, "prepare_complete", {"votes": votes})
        return votes

    def commit(self, tx: Transaction) -> bool:
        with self._lock:
            # All participants must have voted yes
            for p in tx.participants:
                vote = tx.votes.get(p)
                if vote != "yes":
                    logger.warning(
                        "TX %s: cannot commit, participant %s voted %s", tx.tx_id, p, vote
                    )
                    return False
            tx.phase = "committing"
        self._log_event(tx, "commit_sent")

        with self._lock:
            tx.phase = "committed"
            self._stats["transactions_committed"] += 1
        self._log_event(tx, "committed")
        return True

    def abort(self, tx: Transaction) -> bool:
        with self._lock:
            if tx.phase in ("committed",):
                logger.warning("TX %s: cannot abort already committed transaction", tx.tx_id)
                return False
            tx.phase = "aborting"
        self._log_event(tx, "abort_sent")

        with self._lock:
            tx.phase = "aborted"
            self._stats["transactions_aborted"] += 1
        self._log_event(tx, "aborted")
        return True

    def execute(
        self,
        participants: list[str],
        operation: str,
        data: dict,
        timeout: float | None = None,
    ) -> Transaction:
        """Full 2PC cycle: begin → prepare → commit/abort."""
        tx = self.begin(participants, operation, data, timeout=timeout)
        votes = self.prepare(tx)

        all_yes = all(votes.get(p) == "yes" for p in tx.participants)
        if all_yes and tx.participants:
            self.commit(tx)
        else:
            self.abort(tx)
        return tx

    # ------------------------------------------------------------------
    # Participant operations
    # ------------------------------------------------------------------

    def vote_yes(self, tx_id: str, participant: str) -> bool:
        with self._lock:
            tx = self._transactions.get(tx_id)
            if tx is None:
                logger.warning("Vote YES for unknown tx %s", tx_id)
                return False
            if participant not in tx.participants:
                logger.warning("Participant %s not in tx %s", participant, tx_id)
                return False
            tx.votes[participant] = "yes"
            self._stats["votes_yes"] += 1
        self._log_event(tx, "vote_yes", {"participant": participant})
        return True

    def vote_no(self, tx_id: str, participant: str, reason: str = "") -> bool:
        with self._lock:
            tx = self._transactions.get(tx_id)
            if tx is None:
                logger.warning("Vote NO for unknown tx %s", tx_id)
                return False
            if participant not in tx.participants:
                logger.warning("Participant %s not in tx %s", participant, tx_id)
                return False
            tx.votes[participant] = "no"
            self._stats["votes_no"] += 1
        self._log_event(tx, "vote_no", {"participant": participant, "reason": reason})
        return True

    def receive_commit(self, tx_id: str) -> bool:
        with self._lock:
            tx = self._transactions.get(tx_id)
            if tx is None:
                return False
            tx.phase = "committed"
        self._log_event(tx, "commit_received")
        return True

    def receive_abort(self, tx_id: str) -> bool:
        with self._lock:
            tx = self._transactions.get(tx_id)
            if tx is None:
                return False
            tx.phase = "aborted"
        self._log_event(tx, "abort_received")
        return True

    # ------------------------------------------------------------------
    # Recovery
    # ------------------------------------------------------------------

    def recover(self) -> list[Transaction]:
        """Find transactions in uncertain state, attempt resolution."""
        uncertain: list[Transaction] = []
        with self._lock:
            for tx in self._transactions.values():
                if tx.phase in ("preparing", "prepared", "committing", "aborting"):
                    uncertain.append(tx)

        resolved: list[Transaction] = []
        for tx in uncertain:
            if self._is_timed_out(tx):
                self._log_event(tx, "recovery_timeout_abort")
                self.abort(tx)
                resolved.append(tx)
            elif tx.phase == "committing":
                # Retry commit
                all_yes = all(tx.votes.get(p) == "yes" for p in tx.participants)
                if all_yes:
                    self.commit(tx)
                else:
                    self.abort(tx)
                resolved.append(tx)
            elif tx.phase == "aborting":
                self.abort(tx)
                resolved.append(tx)

        if resolved:
            logger.info("Recovered %d transactions", len(resolved))
        return resolved

    def get_log(self, tx_id: str) -> list[dict]:
        with self._lock:
            tx = self._transactions.get(tx_id)
            if tx is None:
                return []
            return list(tx.log_entries)

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------

    def get_transaction(self, tx_id: str) -> Transaction | None:
        with self._lock:
            return self._transactions.get(tx_id)

    def list_transactions(self, phase: str | None = None) -> list[Transaction]:
        with self._lock:
            txs = list(self._transactions.values())
        if phase is not None:
            txs = [t for t in txs if t.phase == phase]
        return txs

    def get_stats(self) -> dict:
        with self._lock:
            return {
                **self._stats,
                "active_transactions": sum(
                    1
                    for t in self._transactions.values()
                    if t.phase not in ("committed", "aborted")
                ),
                "total_transactions": len(self._transactions),
            }
