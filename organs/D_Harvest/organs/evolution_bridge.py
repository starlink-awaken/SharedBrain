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
# Evolution Bridge ≡ Module
# 内涵 ≝ {Evolution, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, EvolutionBridge)}
# 功能 ⊢ {Evolution_Bridge, Init_Evolution, Validate_Bridge}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

import json
import sqlite3
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class HarvestFinding:
    finding_id: str
    source: str  # file path or URI
    fact_type: str  # "pattern", "dependency", "convention", "antipattern"
    subject: str
    predicate: str
    obj: str
    confidence: float = 0.8
    timestamp: float = field(default_factory=time.time)


@dataclass
class EvolutionProposal:
    proposal_id: str
    finding_id: str
    proposal_type: str  # "new_archetype", "modify_rule", "add_constraint"
    content: dict = field(default_factory=dict)
    priority: int = 5
    status: str = "pending"  # pending, approved, rejected, applied
    created_at: float = field(default_factory=time.time)


class HarvestEvolutionBridge:
    """Bridges knowledge harvest findings into evolution proposals.

    Flow: Harvest → Bridge → Proposal Pool → EvolutionLoop → System
    """

    CONFIDENCE_THRESHOLD = 0.6

    def __init__(self, db_path: Path | None = None) -> None:
        self._db_path = db_path or Path(".omc/store/evolution_proposals.db")
        self._conn: sqlite3.Connection | None = None
        self._findings: dict[str, HarvestFinding] = {}
        self._proposals: dict[str, EvolutionProposal] = {}
        self._proposal_counter = 0
        self._lock = threading.Lock()
        # FIX: 添加提案处理器，允许外部注册来处理新提案
        self._proposal_handlers: list[callable] = []

        # 初始化数据库并加载已有提案
        self._init_db()
        self._load_proposals()

    def _init_db(self) -> None:
        """初始化提案存储数据库"""
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self._db_path))
        conn.execute("""
            CREATE TABLE IF NOT EXISTS proposals (
                proposal_id TEXT PRIMARY KEY,
                finding_id TEXT NOT NULL,
                proposal_type TEXT NOT NULL,
                content TEXT NOT NULL,
                priority INTEGER DEFAULT 5,
                status TEXT DEFAULT 'pending',
                created_at REAL NOT NULL
            )
        """)
        conn.commit()
        self._conn = conn

    def _load_proposals(self) -> None:
        """从数据库加载已有提案"""
        if not self._conn:
            return
        cursor = self._conn.cursor()
        cursor.execute("SELECT proposal_id FROM proposals ORDER BY created_at DESC LIMIT 1")
        row = cursor.fetchone()
        if row:
            self._proposal_counter = int(row[0].split("-")[-1])

        cursor.execute("SELECT proposal_id, finding_id, proposal_type, content, priority, status, created_at FROM proposals WHERE status = 'pending'")
        for row in cursor.fetchall():
            pid, fid, ptype, content_json, priority, status, created_at = row
            self._proposals[pid] = EvolutionProposal(
                proposal_id=pid,
                finding_id=fid,
                proposal_type=ptype,
                content=json.loads(content_json),
                priority=priority,
                status=status,
                created_at=created_at,
            )

    def _save_proposal(self, proposal: EvolutionProposal) -> None:
        """保存提案到数据库"""
        if not self._conn:
            return
        self._conn.execute(
            """INSERT OR REPLACE INTO proposals
               (proposal_id, finding_id, proposal_type, content, priority, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                proposal.proposal_id,
                proposal.finding_id,
                proposal.proposal_type,
                json.dumps(proposal.content),
                proposal.priority,
                proposal.status,
                proposal.created_at,
            ),
        )
        self._conn.commit()

    def register_proposal_handler(self, handler: Callable[[EvolutionProposal], None]) -> None:
        """Register a handler to be called when new proposals are created.

        Args:
            handler: A callable that accepts EvolutionProposal as argument.
        """
        self._proposal_handlers.append(handler)

    def ingest_finding(self, finding: HarvestFinding) -> EvolutionProposal | None:
        """Ingest a harvest finding and optionally create an evolution proposal."""
        with self._lock:
            self._findings[finding.finding_id] = finding
            if finding.confidence < self.CONFIDENCE_THRESHOLD:
                return None
            return self._create_proposal_locked(finding)

    def _create_proposal_locked(self, finding: HarvestFinding) -> EvolutionProposal:
        self._proposal_counter += 1
        pid = f"prop-{self._proposal_counter}"
        ptype = self._infer_proposal_type(finding.fact_type)
        proposal = EvolutionProposal(
            proposal_id=pid,
            finding_id=finding.finding_id,
            proposal_type=ptype,
            content={
                "subject": finding.subject,
                "predicate": finding.predicate,
                "object": finding.obj,
                "source": finding.source,
                "confidence": finding.confidence,
            },
            priority=self._infer_priority(finding),
        )
        self._proposals[pid] = proposal

        # 持久化提案到数据库
        self._save_proposal(proposal)

        # 触发处理器，通知新提案
        for handler in self._proposal_handlers:
            try:
                handler(proposal)
            except (OSError, RuntimeError, ValueError, TypeError):
                pass  # 不阻塞提案创建

        return proposal

    def _infer_proposal_type(self, fact_type: str) -> str:
        mapping = {
            "pattern": "new_archetype",
            "dependency": "add_constraint",
            "convention": "modify_rule",
            "antipattern": "modify_rule",
        }
        return mapping.get(fact_type, "new_archetype")

    def _infer_priority(self, finding: HarvestFinding) -> int:
        if finding.fact_type == "antipattern":
            return 2  # High priority
        if finding.confidence > 0.9:
            return 3
        return 5

    def batch_ingest(self, findings: list[HarvestFinding]) -> list[EvolutionProposal]:
        proposals = []
        for f in findings:
            p = self.ingest_finding(f)
            if p:
                proposals.append(p)
        return proposals

    def approve_proposal(self, proposal_id: str) -> bool:
        with self._lock:
            p = self._proposals.get(proposal_id)
            if p is None or p.status != "pending":
                return False
            p.status = "approved"
            self._save_proposal(p)
            return True

    def reject_proposal(self, proposal_id: str) -> bool:
        with self._lock:
            p = self._proposals.get(proposal_id)
            if p is None or p.status != "pending":
                return False
            p.status = "rejected"
            self._save_proposal(p)
            return True

    def apply_proposal(self, proposal_id: str) -> bool:
        with self._lock:
            p = self._proposals.get(proposal_id)
            if p is None or p.status != "approved":
                return False
            p.status = "applied"
            self._save_proposal(p)
            return True

    def get_pending_proposals(self) -> list[EvolutionProposal]:
        with self._lock:
            return [p for p in self._proposals.values() if p.status == "pending"]

    def get_all_proposals(self) -> list[EvolutionProposal]:
        """Get all proposals regardless of status (for EvolutionLoop consumption)."""
        with self._lock:
            return list(self._proposals.values())

    def get_proposal(self, proposal_id: str) -> EvolutionProposal | None:
        with self._lock:
            return self._proposals.get(proposal_id)

    def summary(self) -> dict:
        with self._lock:
            statuses: dict[str, int] = {}
            for p in self._proposals.values():
                statuses[p.status] = statuses.get(p.status, 0) + 1
            return {
                "total_findings": len(self._findings),
                "total_proposals": len(self._proposals),
                "by_status": statuses,
            }
