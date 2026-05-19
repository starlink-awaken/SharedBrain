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
# Byzantine Detector ≡ Module
# 内涵 ≝ {Byzantine, Detector}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ByzantineDetector)}
# 功能 ⊢ {Byzantine_Detector, Init_Byzantine, Validate_Detector}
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


class TrustLevel(Enum):
    TRUSTED = "trusted"
    SUSPECT = "suspect"
    UNTRUSTED = "untrusted"
    BANNED = "banned"


@dataclass
class NodeReputation:
    node_id: str
    trust_level: TrustLevel = TrustLevel.TRUSTED
    score: float = 100.0
    violations: int = 0
    last_violation: float | None = None
    total_interactions: int = 0


@dataclass
class ViolationReport:
    reporter_id: str
    target_id: str
    violation_type: str  # "conflicting_vote", "stale_data", "timeout", "invalid_message"
    evidence: dict = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)


class ByzantineDetector:
    """Detects and mitigates Byzantine faults in distributed consensus."""

    SUSPECT_THRESHOLD = 70.0
    UNTRUST_THRESHOLD = 40.0
    BAN_THRESHOLD = 10.0
    VIOLATION_PENALTIES = {
        "conflicting_vote": 20.0,
        "stale_data": 5.0,
        "timeout": 3.0,
        "invalid_message": 15.0,
    }
    QUORUM_FRACTION = 2 / 3  # BFT requires 2f+1 of 3f+1

    def __init__(self):
        self._reputations: dict[str, NodeReputation] = {}
        self._violations: list[ViolationReport] = []
        self._lock = threading.Lock()

    def register_node(self, node_id: str) -> None:
        with self._lock:
            if node_id not in self._reputations:
                self._reputations[node_id] = NodeReputation(node_id=node_id)

    def report_violation(self, report: ViolationReport) -> TrustLevel:
        """Report a violation and update trust level. Returns new trust level."""
        with self._lock:
            self._violations.append(report)
            rep = self._reputations.get(report.target_id)
            if rep is None:
                rep = NodeReputation(node_id=report.target_id)
                self._reputations[report.target_id] = rep
            penalty = self.VIOLATION_PENALTIES.get(report.violation_type, 10.0)
            rep.score = max(0.0, rep.score - penalty)
            rep.violations += 1
            rep.last_violation = report.timestamp
            rep.trust_level = self._compute_trust(rep.score)
            return rep.trust_level

    def record_good_interaction(self, node_id: str, bonus: float = 1.0) -> None:
        with self._lock:
            rep = self._reputations.get(node_id)
            if rep and rep.trust_level != TrustLevel.BANNED:
                rep.score = min(100.0, rep.score + bonus)
                rep.total_interactions += 1
                rep.trust_level = self._compute_trust(rep.score)

    def _compute_trust(self, score: float) -> TrustLevel:
        if score <= self.BAN_THRESHOLD:
            return TrustLevel.BANNED
        if score <= self.UNTRUST_THRESHOLD:
            return TrustLevel.UNTRUSTED
        if score <= self.SUSPECT_THRESHOLD:
            return TrustLevel.SUSPECT
        return TrustLevel.TRUSTED

    def get_trust(self, node_id: str) -> TrustLevel:
        with self._lock:
            rep = self._reputations.get(node_id)
            return rep.trust_level if rep else TrustLevel.TRUSTED

    def get_reputation(self, node_id: str) -> NodeReputation | None:
        with self._lock:
            return self._reputations.get(node_id)

    def is_quorum_safe(self, voters: list[str]) -> bool:
        """Check if a set of voters forms a BFT-safe quorum."""
        with self._lock:
            trusted = sum(
                1
                for v in voters
                if self._reputations.get(v, NodeReputation(node_id=v)).trust_level
                in (TrustLevel.TRUSTED, TrustLevel.SUSPECT)
            )
            return trusted >= len(voters) * self.QUORUM_FRACTION

    def filter_trusted(self, node_ids: list[str]) -> list[str]:
        """Filter out untrusted and banned nodes."""
        with self._lock:
            return [
                nid
                for nid in node_ids
                if self._reputations.get(nid, NodeReputation(node_id=nid)).trust_level
                in (TrustLevel.TRUSTED, TrustLevel.SUSPECT)
            ]

    def get_violations(
        self, target_id: str | None = None, limit: int = 50
    ) -> list[ViolationReport]:
        with self._lock:
            violations = self._violations
            if target_id:
                violations = [v for v in violations if v.target_id == target_id]
            return violations[-limit:]

    def summary(self) -> dict:
        with self._lock:
            by_trust: dict[str, int] = {}
            for rep in self._reputations.values():
                t = rep.trust_level.value
                by_trust[t] = by_trust.get(t, 0) + 1
            return {
                "total_nodes": len(self._reputations),
                "total_violations": len(self._violations),
                "by_trust": by_trust,
            }
