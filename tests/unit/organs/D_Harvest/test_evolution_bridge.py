# ---
# domain: D-Harvest
# layer: test
# status: active
# ---
from __future__ import annotations

from organs.D_Harvest.organs.evolution_bridge import (
    EvolutionProposal,
    HarvestEvolutionBridge,
    HarvestFinding,
)


def _finding(
    fid: str = "f1", confidence: float = 0.8, fact_type: str = "pattern"
) -> HarvestFinding:
    return HarvestFinding(
        finding_id=fid,
        source="test.py",
        fact_type=fact_type,
        subject="Singleton",
        predicate="is_a",
        obj="DesignPattern",
        confidence=confidence,
    )


class TestIngest:
    def test_ingest_creates_proposal(self):
        bridge = HarvestEvolutionBridge()
        proposal = bridge.ingest_finding(_finding())
        assert proposal is not None
        assert proposal.status == "pending"

    def test_low_confidence_no_proposal(self):
        bridge = HarvestEvolutionBridge()
        proposal = bridge.ingest_finding(_finding(confidence=0.3))
        assert proposal is None

    def test_finding_stored(self):
        bridge = HarvestEvolutionBridge()
        bridge.ingest_finding(_finding("f1"))
        assert bridge.summary()["total_findings"] == 1


class TestProposalTypes:
    def test_pattern_becomes_archetype(self):
        bridge = HarvestEvolutionBridge()
        p = bridge.ingest_finding(_finding(fact_type="pattern"))
        assert p.proposal_type == "new_archetype"

    def test_antipattern_becomes_rule(self):
        bridge = HarvestEvolutionBridge()
        p = bridge.ingest_finding(_finding(fact_type="antipattern"))
        assert p.proposal_type == "modify_rule"

    def test_dependency_becomes_constraint(self):
        bridge = HarvestEvolutionBridge()
        p = bridge.ingest_finding(_finding(fact_type="dependency"))
        assert p.proposal_type == "add_constraint"


class TestPriority:
    def test_antipattern_high_priority(self):
        bridge = HarvestEvolutionBridge()
        p = bridge.ingest_finding(_finding(fact_type="antipattern"))
        assert p.priority <= 3

    def test_high_confidence_higher_priority(self):
        bridge = HarvestEvolutionBridge()
        p = bridge.ingest_finding(_finding(confidence=0.95))
        assert p.priority <= 3


class TestLifecycle:
    def test_approve_and_apply(self):
        bridge = HarvestEvolutionBridge()
        p = bridge.ingest_finding(_finding())
        assert bridge.approve_proposal(p.proposal_id) is True
        assert bridge.apply_proposal(p.proposal_id) is True
        assert bridge.get_proposal(p.proposal_id).status == "applied"

    def test_reject(self):
        bridge = HarvestEvolutionBridge()
        p = bridge.ingest_finding(_finding())
        assert bridge.reject_proposal(p.proposal_id) is True
        assert bridge.get_proposal(p.proposal_id).status == "rejected"

    def test_cannot_apply_without_approve(self):
        bridge = HarvestEvolutionBridge()
        p = bridge.ingest_finding(_finding())
        assert bridge.apply_proposal(p.proposal_id) is False

    def test_cannot_approve_twice(self):
        bridge = HarvestEvolutionBridge()
        p = bridge.ingest_finding(_finding())
        bridge.approve_proposal(p.proposal_id)
        assert bridge.approve_proposal(p.proposal_id) is False


class TestBatch:
    def test_batch_ingest(self):
        bridge = HarvestEvolutionBridge()
        findings = [_finding(f"f{i}") for i in range(5)]
        proposals = bridge.batch_ingest(findings)
        assert len(proposals) == 5

    def test_batch_filters_low_confidence(self):
        bridge = HarvestEvolutionBridge()
        findings = [_finding("f1", confidence=0.9), _finding("f2", confidence=0.1)]
        proposals = bridge.batch_ingest(findings)
        assert len(proposals) == 1


class TestSummary:
    def test_summary(self):
        bridge = HarvestEvolutionBridge()
        bridge.ingest_finding(_finding("f1"))
        bridge.ingest_finding(_finding("f2"))
        s = bridge.summary()
        assert s["total_findings"] == 2
        assert s["total_proposals"] == 2
        assert s["by_status"]["pending"] == 2


class TestDataclasses:
    def test_finding_defaults(self):
        f = HarvestFinding(
            finding_id="x", source="s", fact_type="t", subject="s", predicate="p", obj="o"
        )
        assert f.confidence == 0.8

    def test_proposal_defaults(self):
        p = EvolutionProposal(proposal_id="x", finding_id="f", proposal_type="t")
        assert p.status == "pending"
        assert p.priority == 5
