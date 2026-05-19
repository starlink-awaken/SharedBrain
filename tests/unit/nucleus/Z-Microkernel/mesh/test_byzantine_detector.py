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
# Test Byzantine Detector ≡ Test
# 内涵 ≝ {Test, Byzantine, Detector}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestByzantineDetector)}
# 功能 ⊢ {Test_Byzantine, Byzantine_Detector, Detector_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

from nucleus.Z_Microkernel.mesh.protocols.byzantine_detector import (
    ByzantineDetector,
    NodeReputation,
    TrustLevel,
    ViolationReport,
)


class TestRegisterAndTrust:
    def test_register_node(self):
        bd = ByzantineDetector()
        bd.register_node("n1")
        assert bd.get_trust("n1") == TrustLevel.TRUSTED

    def test_unknown_node_trusted(self):
        bd = ByzantineDetector()
        assert bd.get_trust("unknown") == TrustLevel.TRUSTED


class TestViolations:
    def test_violation_reduces_score(self):
        bd = ByzantineDetector()
        bd.register_node("n1")
        bd.report_violation(
            ViolationReport(reporter_id="n2", target_id="n1", violation_type="conflicting_vote")
        )
        rep = bd.get_reputation("n1")
        assert rep.score < 100.0
        assert rep.violations == 1

    def test_multiple_violations_degrade_trust(self):
        bd = ByzantineDetector()
        bd.register_node("n1")
        for _ in range(4):
            bd.report_violation(
                ViolationReport(reporter_id="n2", target_id="n1", violation_type="conflicting_vote")
            )
        assert bd.get_trust("n1") in (TrustLevel.UNTRUSTED, TrustLevel.BANNED)

    def test_ban_at_zero(self):
        bd = ByzantineDetector()
        bd.register_node("n1")
        for _ in range(10):
            bd.report_violation(
                ViolationReport(reporter_id="n2", target_id="n1", violation_type="conflicting_vote")
            )
        assert bd.get_trust("n1") == TrustLevel.BANNED

    def test_minor_violation_suspect(self):
        bd = ByzantineDetector()
        bd.register_node("n1")
        for _ in range(10):
            bd.report_violation(
                ViolationReport(reporter_id="n2", target_id="n1", violation_type="timeout")
            )
        assert bd.get_trust("n1") == TrustLevel.SUSPECT


class TestGoodInteraction:
    def test_score_recovery(self):
        bd = ByzantineDetector()
        bd.register_node("n1")
        bd.report_violation(
            ViolationReport(reporter_id="n2", target_id="n1", violation_type="timeout")
        )
        before = bd.get_reputation("n1").score
        bd.record_good_interaction("n1", bonus=5.0)
        assert bd.get_reputation("n1").score > before

    def test_score_capped_at_100(self):
        bd = ByzantineDetector()
        bd.register_node("n1")
        bd.record_good_interaction("n1", bonus=50.0)
        assert bd.get_reputation("n1").score == 100.0


class TestQuorum:
    def test_all_trusted_quorum(self):
        bd = ByzantineDetector()
        for i in range(4):
            bd.register_node(f"n{i}")
        assert bd.is_quorum_safe([f"n{i}" for i in range(4)]) is True

    def test_too_many_untrusted(self):
        bd = ByzantineDetector()
        for i in range(3):
            bd.register_node(f"n{i}")
            for _ in range(10):
                bd.report_violation(
                    ViolationReport(
                        reporter_id="x", target_id=f"n{i}", violation_type="conflicting_vote"
                    )
                )
        bd.register_node("n3")
        assert bd.is_quorum_safe(["n0", "n1", "n2", "n3"]) is False


class TestFilter:
    def test_filter_trusted(self):
        bd = ByzantineDetector()
        bd.register_node("n1")
        bd.register_node("n2")
        for _ in range(10):
            bd.report_violation(
                ViolationReport(reporter_id="x", target_id="n2", violation_type="conflicting_vote")
            )
        trusted = bd.filter_trusted(["n1", "n2"])
        assert "n1" in trusted
        assert "n2" not in trusted


class TestHistory:
    def test_get_violations(self):
        bd = ByzantineDetector()
        bd.report_violation(
            ViolationReport(reporter_id="a", target_id="b", violation_type="timeout")
        )
        bd.report_violation(
            ViolationReport(reporter_id="a", target_id="c", violation_type="timeout")
        )
        assert len(bd.get_violations(target_id="b")) == 1
        assert len(bd.get_violations()) == 2


class TestSummary:
    def test_summary(self):
        bd = ByzantineDetector()
        bd.register_node("n1")
        bd.register_node("n2")
        s = bd.summary()
        assert s["total_nodes"] == 2
        assert s["by_trust"]["trusted"] == 2


class TestDataclasses:
    def test_node_reputation_defaults(self):
        nr = NodeReputation(node_id="x")
        assert nr.score == 100.0
        assert nr.violations == 0

    def test_violation_report_defaults(self):
        vr = ViolationReport(reporter_id="a", target_id="b", violation_type="timeout")
        assert vr.evidence == {}
        assert vr.timestamp > 0
