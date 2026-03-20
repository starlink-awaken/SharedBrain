# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---
from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field


@dataclass
class HarvestFinding:
    finding_id: str
    source: str        # file path or URI
    fact_type: str     # "pattern", "dependency", "convention", "antipattern"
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
    """Bridges knowledge harvest findings into evolution proposals."""

    CONFIDENCE_THRESHOLD = 0.6

    def __init__(self):
        self._findings: dict[str, HarvestFinding] = {}
        self._proposals: dict[str, EvolutionProposal] = {}
        self._proposal_counter = 0
        self._lock = threading.Lock()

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
            return True

    def reject_proposal(self, proposal_id: str) -> bool:
        with self._lock:
            p = self._proposals.get(proposal_id)
            if p is None or p.status != "pending":
                return False
            p.status = "rejected"
            return True

    def apply_proposal(self, proposal_id: str) -> bool:
        with self._lock:
            p = self._proposals.get(proposal_id)
            if p is None or p.status != "approved":
                return False
            p.status = "applied"
            return True

    def get_pending_proposals(self) -> list[EvolutionProposal]:
        with self._lock:
            return [p for p in self._proposals.values() if p.status == "pending"]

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
