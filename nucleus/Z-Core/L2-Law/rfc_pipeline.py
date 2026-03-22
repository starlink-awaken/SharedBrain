from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-LG01-01_meta_rules.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Rfc Pipeline ≡ Pipeline
# 内涵 ≝ {Rfc, Pipeline}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, RfcPipeline)}
# 功能 ⊢ {Rfc_Pipeline, Init_Rfc, Validate_Pipeline}
# =============================================================================

"""
---
Type: Module
Status: Active
Layer: Z-Core / L2-Law
Summary: RFC (Request For Change) execution pipeline — DRAFT→VOTING→ENFORCED/REJECTED→REVOKED
---
RFC Pipeline: governs all structural changes to SharedBrain B-OS.
State machine: DRAFT → VOTING → ENFORCED | REJECTED → REVOKED

Usage::

    pipe = RFCPipeline()
    rfc_id = pipe.propose(proposer_id="gene-stitcher", title="Add NLP capability",
                          body="Enable nlp.tokenize for all agents.")
    pipe.vote(rfc_id, agent_id="agent-1", agree=True)
    pipe.vote(rfc_id, agent_id="agent-2", agree=False)
    pipe.enforce(rfc_id)                # fails if no quorum
    trail = pipe.audit_trail(rfc_id)
"""

import json
import logging
import sqlite3
import threading
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

_log = logging.getLogger(__name__)


class RFCState(StrEnum):
    DRAFT = "DRAFT"
    VOTING = "VOTING"
    ENFORCED = "ENFORCED"
    REJECTED = "REJECTED"
    REVOKED = "REVOKED"


@dataclass
class RFC:
    rfc_id: str
    proposer_id: str
    title: str
    body: str
    state: RFCState = RFCState.DRAFT
    votes: dict[str, bool] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    quorum_threshold: float = 0.51  # majority needed to enforce

    def vote_summary(self) -> dict:
        yes = sum(1 for v in self.votes.values() if v)
        no = len(self.votes) - yes
        return {"yes": yes, "no": no, "total": len(self.votes)}

    def quorum_reached(self) -> bool:
        s = self.vote_summary()
        if s["total"] == 0:
            return False
        return s["yes"] / s["total"] >= self.quorum_threshold


class RFCPipelineError(Exception):
    pass


class RFCPipeline:
    """Thread-safe RFC lifecycle manager backed by SQLite."""

    def __init__(self, db_path: str | None = None) -> None:
        if db_path is None:
            db_path = str(PathResolver.resolve_db("core", "rfc_pipeline.db"))
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._db_path = db_path
        self._lock = threading.Lock()
        self._init_db()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def propose(
        self,
        proposer_id: str,
        title: str,
        body: str,
        quorum_threshold: float = 0.51,
    ) -> str:
        """Create a new RFC in DRAFT state. Returns rfc_id."""
        rfc_id = f"rfc-{uuid.uuid4().hex[:8]}"
        rfc = RFC(
            rfc_id=rfc_id,
            proposer_id=proposer_id,
            title=title,
            body=body,
            quorum_threshold=quorum_threshold,
        )
        with self._lock:
            self._save(rfc)
            self._audit(rfc_id, "PROPOSED", proposer_id, f"title={title}")
        _log.info("RFC %s proposed by %s: %s", rfc_id, proposer_id, title)
        return rfc_id

    def open_voting(self, rfc_id: str) -> None:
        """Transition RFC from DRAFT → VOTING."""
        with self._lock:
            rfc = self._load(rfc_id)
            self._require_state(rfc, RFCState.DRAFT)
            rfc.state = RFCState.VOTING
            rfc.updated_at = time.time()
            self._save(rfc)
            self._audit(rfc_id, "VOTING_OPENED", "system", "")

    def vote(self, rfc_id: str, agent_id: str, agree: bool) -> None:
        """Cast a vote. Opens voting automatically if still in DRAFT."""
        with self._lock:
            rfc = self._load(rfc_id)
            if rfc.state == RFCState.DRAFT:
                rfc.state = RFCState.VOTING
            self._require_state(rfc, RFCState.VOTING)
            if agent_id in rfc.votes:
                raise RFCPipelineError(f"Agent {agent_id} already voted on {rfc_id}")
            rfc.votes[agent_id] = agree
            rfc.updated_at = time.time()
            self._save(rfc)
            self._audit(rfc_id, "VOTED", agent_id, f"agree={agree}")
        _log.debug("Vote on %s by %s: %s", rfc_id, agent_id, agree)

    def enforce(self, rfc_id: str) -> None:
        """Transition VOTING → ENFORCED if quorum reached, else REJECTED."""
        with self._lock:
            rfc = self._load(rfc_id)
            self._require_state(rfc, RFCState.VOTING)
            if rfc.quorum_reached():
                rfc.state = RFCState.ENFORCED
                self._audit(rfc_id, "ENFORCED", "system", json.dumps(rfc.vote_summary()))
                _log.info("RFC %s ENFORCED", rfc_id)
            else:
                rfc.state = RFCState.REJECTED
                self._audit(rfc_id, "REJECTED", "system", json.dumps(rfc.vote_summary()))
                _log.info("RFC %s REJECTED (no quorum)", rfc_id)
            rfc.updated_at = time.time()
            self._save(rfc)

    def revoke(self, rfc_id: str, reason: str = "") -> None:
        """Revoke an ENFORCED RFC."""
        with self._lock:
            rfc = self._load(rfc_id)
            self._require_state(rfc, RFCState.ENFORCED)
            rfc.state = RFCState.REVOKED
            rfc.updated_at = time.time()
            self._save(rfc)
            self._audit(rfc_id, "REVOKED", "system", reason)
        _log.info("RFC %s REVOKED: %s", rfc_id, reason)

    def get(self, rfc_id: str) -> RFC:
        with self._lock:
            return self._load(rfc_id)

    def audit_trail(self, rfc_id: str) -> list[dict]:
        """Return ordered list of audit events for an RFC."""
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT ts, event, actor, detail FROM rfc_audit WHERE rfc_id=? ORDER BY ts",
                (rfc_id,),
            ).fetchall()
        return [{"ts": r[0], "event": r[1], "actor": r[2], "detail": r[3]} for r in rows]

    def check_constraints(self, envelope: dict) -> bool:
        """Hook for AgentDaemonBase: returns True if no ENFORCED RFC blocks this action.

        Currently a permissive pass-through; override to add constraint checking.
        """
        return True

    def list_rfcs(self, state: RFCState | None = None) -> list[RFC]:
        with self._lock, self._connect() as conn:
            if state:
                rows = conn.execute(
                    "SELECT rfc_json FROM rfcs WHERE state=?", (state.value,)
                ).fetchall()
            else:
                rows = conn.execute("SELECT rfc_json FROM rfcs").fetchall()
        return [self._deserialize(r[0]) for r in rows]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _require_state(self, rfc: RFC, expected: RFCState) -> None:
        if rfc.state != expected:
            raise RFCPipelineError(
                f"RFC {rfc.rfc_id} is in state {rfc.state.value}, expected {expected.value}"
            )

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self._db_path)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS rfcs "
                "(rfc_id TEXT PRIMARY KEY, state TEXT, rfc_json TEXT)"
            )
            conn.execute(
                "CREATE TABLE IF NOT EXISTS rfc_audit "
                "(id INTEGER PRIMARY KEY AUTOINCREMENT, rfc_id TEXT, "
                "ts REAL, event TEXT, actor TEXT, detail TEXT)"
            )

    def _save(self, rfc: RFC) -> None:
        data = json.dumps(
            {
                "rfc_id": rfc.rfc_id,
                "proposer_id": rfc.proposer_id,
                "title": rfc.title,
                "body": rfc.body,
                "state": rfc.state.value,
                "votes": rfc.votes,
                "created_at": rfc.created_at,
                "updated_at": rfc.updated_at,
                "quorum_threshold": rfc.quorum_threshold,
            }
        )
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO rfcs (rfc_id, state, rfc_json) VALUES (?,?,?)",
                (rfc.rfc_id, rfc.state.value, data),
            )

    def _load(self, rfc_id: str) -> RFC:
        with self._connect() as conn:
            row = conn.execute("SELECT rfc_json FROM rfcs WHERE rfc_id=?", (rfc_id,)).fetchone()
        if row is None:
            raise RFCPipelineError(f"RFC not found: {rfc_id}")
        return self._deserialize(row[0])

    def _deserialize(self, data: str) -> RFC:
        d = json.loads(data)
        return RFC(
            rfc_id=d["rfc_id"],
            proposer_id=d["proposer_id"],
            title=d["title"],
            body=d["body"],
            state=RFCState(d["state"]),
            votes=d["votes"],
            created_at=d["created_at"],
            updated_at=d["updated_at"],
            quorum_threshold=d.get("quorum_threshold", 0.51),
        )

    def _audit(self, rfc_id: str, event: str, actor: str, detail: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO rfc_audit (rfc_id, ts, event, actor, detail) VALUES (?,?,?,?,?)",
                (rfc_id, time.time(), event, actor, detail),
            )
