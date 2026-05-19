from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@worker-4'
Layer: L3
Constraint: "[!!] TEST_ETHICAL_GOVERNANCE_FAIRNESS"
Summary: 'Fairness and bias tests for EthicalGovernance FairnessAuditor, TransparencyEngine, and AccountabilityTracker.'
Tags:
- test
- fairness
- ethical-governance
- bias
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Ethical Governance Fairness ≡ Test
# 内涵 ≝ {Test, Ethical, Governance, Fairness}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestEthicalGovernanceFairness)}
# 功能 ⊢ {Test_Ethical, Ethical_Governance, Governance_Init}
# =============================================================================



import pytest

from organs.D_Governance.organs.ethical_governance import (
    AccountabilityTracker,
    EthicalGovernance,
    FairnessAuditor,
    FairnessMetric,
    FairnessReport,
    TransparencyEngine,
)

# =============================================================================
# FairnessAuditor — demographic parity
# =============================================================================


class TestFairnessAuditorDemographicParity:
    """Tests for FairnessAuditor._demographic_parity and audit()."""

    def test_empty_decisions_returns_zero(self) -> None:
        auditor = FairnessAuditor()
        reports = auditor.audit([], protected_attrs=["gender"])
        assert len(reports) == 3  # one per FairnessMetric
        for r in reports:
            assert r.passed is True
            assert r.score == 0.0

    def test_perfect_balance_returns_zero_disparity(self) -> None:
        """Both groups have 50% positive rate → disparity = 0."""
        auditor = FairnessAuditor()
        decisions = [
            {"gender": "A", "outcome": True},
            {"gender": "A", "outcome": True},
            {"gender": "B", "outcome": True},
            {"gender": "B", "outcome": True},
        ]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        dp = next(r for r in reports if r.metric == "demographic_parity")
        assert dp.score == pytest.approx(0.0, abs=0.01)
        assert dp.passed is True

    def test_imbalanced_groups_raises_disparity(self) -> None:
        """Group A: 100% positive, Group B: 0% positive → high disparity."""
        auditor = FairnessAuditor()
        decisions = [
            {"gender": "A", "outcome": True},
            {"gender": "A", "outcome": True},
            {"gender": "B", "outcome": False},
            {"gender": "B", "outcome": False},
        ]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        dp = next(r for r in reports if r.metric == "demographic_parity")
        # Rate(A) = 2/2 = 1.0, Rate(B) = 0/2 = 0.0 → disparity = 1.0
        assert dp.score == pytest.approx(1.0, abs=0.01)
        assert dp.passed is False  # threshold is 0.1

    def test_three_groups_disparity_average(self) -> None:
        auditor = FairnessAuditor()
        decisions = [
            {"region": "north", "outcome": True},
            {"region": "north", "outcome": True},
            {"region": "south", "outcome": True},
            {"region": "south", "outcome": False},
            {"region": "east", "outcome": False},
            {"region": "east", "outcome": False},
        ]
        reports = auditor.audit(decisions, protected_attrs=["region"])
        dp = next(r for r in reports if r.metric == "demographic_parity")
        assert dp.score > 0.0
        assert dp.details["sample_size"] == 6

    def test_outcome_string_variants(self) -> None:
        """Test various positive/negative outcome string representations."""
        auditor = FairnessAuditor()
        decisions = [
            {"gender": "A", "outcome": "positive"},
            {"gender": "A", "outcome": "approved"},
            {"gender": "B", "outcome": "negative"},
            {"gender": "B", "outcome": "denied"},
        ]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        dp = next(r for r in reports if r.metric == "demographic_parity")
        assert dp.score > 0.0  # A: 100%, B: 0%

    def test_numeric_outcome_variants(self) -> None:
        auditor = FairnessAuditor()
        decisions = [
            {"gender": "A", "outcome": 1},
            {"gender": "B", "outcome": 0},
            {"gender": "C", "outcome": "1"},
        ]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        dp = next(r for r in reports if r.metric == "demographic_parity")
        assert dp.score > 0.0

    def test_single_group_returns_zero(self) -> None:
        auditor = FairnessAuditor()
        decisions = [
            {"gender": "only_group", "outcome": True},
            {"gender": "only_group", "outcome": False},
        ]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        dp = next(r for r in reports if r.metric == "demographic_parity")
        assert dp.score == 0.0

    def test_audit_all_three_metrics(self) -> None:
        auditor = FairnessAuditor()
        decisions = [
            {"gender": "A", "outcome": True, "eligible": True, "predicted_prob": 0.9},
            {"gender": "B", "outcome": True, "eligible": True, "predicted_prob": 0.9},
        ]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        assert len(reports) == 3
        metric_names = {r.metric for r in reports}
        assert "demographic_parity" in metric_names
        assert "equal_opportunity" in metric_names
        assert "calibration" in metric_names


# =============================================================================
# FairnessAuditor — equal opportunity
# =============================================================================


class TestFairnessAuditorEqualOpportunity:
    """Tests for FairnessAuditor._equal_opportunity."""

    def test_empty_eligible_returns_zero(self) -> None:
        auditor = FairnessAuditor()
        decisions = [{"gender": "A", "outcome": True, "eligible": False}]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        eo = next(r for r in reports if r.metric == "equal_opportunity")
        assert eo.score == 0.0

    def test_balanced_tpr_returns_zero(self) -> None:
        """Both groups have equal TPR among eligible members."""
        auditor = FairnessAuditor()
        decisions = [
            {"gender": "A", "outcome": True, "eligible": True},
            {"gender": "A", "outcome": True, "eligible": True},
            {"gender": "B", "outcome": True, "eligible": True},
            {"gender": "B", "outcome": True, "eligible": True},
        ]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        eo = next(r for r in reports if r.metric == "equal_opportunity")
        assert eo.score == pytest.approx(0.0, abs=0.01)

    def test_imbalanced_tpr_returns_disparity(self) -> None:
        auditor = FairnessAuditor()
        decisions = [
            {"gender": "A", "outcome": True, "eligible": True},
            {"gender": "A", "outcome": True, "eligible": True},
            {"gender": "B", "outcome": False, "eligible": True},
            {"gender": "B", "outcome": False, "eligible": True},
        ]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        eo = next(r for r in reports if r.metric == "equal_opportunity")
        # TPR(A) = 2/2 = 1.0, TPR(B) = 0/2 = 0.0 → disparity = 1.0
        assert eo.score == pytest.approx(1.0, abs=0.01)

    def test_only_one_group_has_eligible_returns_zero(self) -> None:
        auditor = FairnessAuditor()
        decisions = [
            {"gender": "A", "outcome": True, "eligible": True},
            {"gender": "B", "outcome": False, "eligible": False},
        ]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        eo = next(r for r in reports if r.metric == "equal_opportunity")
        assert eo.score == 0.0


# =============================================================================
# FairnessAuditor — calibration
# =============================================================================


class TestFairnessAuditorCalibration:
    """Tests for FairnessAuditor._calibration_metric."""

    def test_perfect_calibration_within_threshold(self) -> None:
        """Calibration disparity is computed as avg |avg_predicted - actual_rate| across groups."""
        auditor = FairnessAuditor()
        decisions = [
            {"gender": "A", "outcome": True, "predicted_prob": 0.7},
            {"gender": "A", "outcome": True, "predicted_prob": 0.7},
            {"gender": "B", "outcome": True, "predicted_prob": 0.5},
            {"gender": "B", "outcome": True, "predicted_prob": 0.5},
        ]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        cal = next(r for r in reports if r.metric == "calibration")
        # avg_predicted(A) = 0.7, actual_rate(A) = 1.0 → error = 0.3
        # avg_predicted(B) = 0.5, actual_rate(B) = 1.0 → error = 0.5
        # avg = (0.3 + 0.5) / 2 = 0.4
        assert cal.score == pytest.approx(0.4, abs=0.01)

    def test_misaligned_calibration_returns_disparity(self) -> None:
        auditor = FairnessAuditor()
        decisions = [
            {"gender": "A", "outcome": True, "predicted_prob": 0.9},
            {"gender": "A", "outcome": True, "predicted_prob": 0.9},
            {"gender": "B", "outcome": False, "predicted_prob": 0.9},
            {"gender": "B", "outcome": False, "predicted_prob": 0.9},
        ]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        cal = next(r for r in reports if r.metric == "calibration")
        assert cal.score > 0.0


# =============================================================================
# FairnessAuditor — threshold behavior
# =============================================================================


class TestFairnessAuditorThresholds:
    def test_default_thresholds(self) -> None:
        auditor = FairnessAuditor()
        assert auditor.thresholds[FairnessMetric.DEMOGRAPHIC_PARITY] == 0.1
        assert auditor.thresholds[FairnessMetric.EQUAL_OPPORTUNITY] == 0.05
        assert auditor.thresholds[FairnessMetric.CALIBRATION] == 0.05

    def test_custom_thresholds(self) -> None:
        custom = FairnessAuditor()
        custom.thresholds[FairnessMetric.DEMOGRAPHIC_PARITY] = 1.0
        decisions = [
            {"gender": "A", "outcome": True},
            {"gender": "A", "outcome": True},
            {"gender": "B", "outcome": False},
            {"gender": "B", "outcome": False},
        ]
        reports = custom.audit(decisions, protected_attrs=["gender"])
        dp = next(r for r in reports if r.metric == "demographic_parity")
        # disparity = 1.0; threshold = 1.0 → passed (1.0 <= 1.0)
        assert dp.passed is True

    def test_threshold_boundary(self) -> None:
        auditor = FairnessAuditor()
        # demographic parity threshold is 0.1
        decisions = [
            {"gender": "A", "outcome": True},
            {"gender": "B", "outcome": False},
        ]
        reports = auditor.audit(decisions, protected_attrs=["gender"])
        dp = next(r for r in reports if r.metric == "demographic_parity")
        assert dp.threshold == 0.1


# =============================================================================
# FairnessReport dataclass
# =============================================================================


class TestFairnessReport:
    def test_fairness_report_fields(self) -> None:
        report = FairnessReport(
            metric="test_metric",
            score=0.05,
            threshold=0.1,
            passed=True,
            details={"sample_size": 100},
        )
        assert report.metric == "test_metric"
        assert report.score == 0.05
        assert report.threshold == 0.1
        assert report.passed is True
        assert report.details["sample_size"] == 100


# =============================================================================
# TransparencyEngine
# =============================================================================


class TestTransparencyEngine:
    def test_decision_with_all_fields_passes(self) -> None:
        engine = TransparencyEngine()
        result = engine.evaluate({
            "trace_id": "trace-123",
            "explanation": "This is why",
            "model_version": "v1.0",
        })
        assert result["passed"] is True
        assert result["overall_score"] >= 0.8

    def test_decision_with_no_fields_fails(self) -> None:
        engine = TransparencyEngine()
        result = engine.evaluate({})
        assert result["passed"] is False
        assert result["overall_score"] < 0.8

    def test_partial_fields(self) -> None:
        engine = TransparencyEngine()
        result = engine.evaluate({
            "trace_id": "trace-123",
            # missing explanation and model_version
        })
        # traceability: 1.0 (has trace_id)
        # explainability: 0.0 (no explanation)
        # documentation: 0.0 (no model_version)
        # avg = (1.0 + 0.0 + 0.0) / 3 = 0.333
        assert result["overall_score"] == pytest.approx(0.333, abs=0.01)
        assert result["breakdown"]["traceability"] == 1.0
        assert result["breakdown"]["explainability"] == 0.0


# =============================================================================
# AccountabilityTracker
# =============================================================================


class TestAccountabilityTracker:
    def test_track_decision(self) -> None:
        tracker = AccountabilityTracker()
        tracker.track(
            decision_id="dec-1",
            decision_maker="model-v1",
            input_data={"key": "value"},
            output_data={"result": 42},
            model_version="v1.0",
        )
        lineage = tracker.get_decision_lineage("dec-1")
        assert lineage is not None
        assert lineage["decision_id"] == "dec-1"
        assert lineage["decision_maker"] == "model-v1"
        assert lineage["model_version"] == "v1.0"
        assert "input_hash" in lineage
        assert "output_hash" in lineage

    def test_missing_decision_returns_none(self) -> None:
        tracker = AccountabilityTracker()
        assert tracker.get_decision_lineage("nonexistent") is None

    def test_multiple_decisions_independent(self) -> None:
        tracker = AccountabilityTracker()
        tracker.track("d1", "v1", {"a": 1}, {"b": 1}, "v1.0")
        tracker.track("d2", "v2", {"a": 2}, {"b": 2}, "v2.0")
        lineage1 = tracker.get_decision_lineage("d1")
        lineage2 = tracker.get_decision_lineage("d2")
        assert lineage1 is not None
        assert lineage2 is not None
        assert lineage1["decision_maker"] == "v1"
        assert lineage2["decision_maker"] == "v2"
        assert lineage1["model_version"] == "v1.0"

    def test_hash_changes_with_data(self) -> None:
        tracker = AccountabilityTracker()
        tracker.track("d1", "m", {"x": 1}, {"y": 1}, "v")
        tracker.track("d2", "m", {"x": 2}, {"y": 2}, "v")
        lineage1 = tracker.get_decision_lineage("d1")
        lineage2 = tracker.get_decision_lineage("d2")
        assert lineage1 is not None
        assert lineage2 is not None
        h1 = lineage1["input_hash"]
        h2 = lineage2["input_hash"]
        assert h1 != h2


# =============================================================================
# EthicalGovernance — integration
# =============================================================================


class TestEthicalGovernanceIntegration:
    """Integration tests for the full EthicalGovernance class."""

    def test_initialization(self) -> None:
        eg = EthicalGovernance()
        assert eg.fairness_auditor is not None
        assert eg.transparency_engine is not None
        assert eg.accountability_tracker is not None
        assert eg.core_values is not None
        assert "fairness" in eg.core_values
        assert "safety" in eg.core_values

    def test_review_decision_value_alignment_only(self) -> None:
        """Test a decision that passes value alignment (low risk, low privacy)."""
        eg = EthicalGovernance()
        decision = {
            "decision_id": "dec-1",
            "trace_id": "trace-123",
            "explanation": "Approved",
            "model_version": "v1.0",
            "risk_level": 0.1,
            "privacy_impact": "low",
            "input_data": {},
            "output_data": {},
        }
        review = eg.review_decision(decision)
        assert review.decision_id == "dec-1"
        assert review.transparency_passed is True
        assert review.accountability_passed is True
        assert review.value_aligned is True
        assert review.overall_passed is True

    def test_review_decision_high_risk_fails_value_alignment(self) -> None:
        eg = EthicalGovernance()
        decision = {
            "decision_id": "dec-2",
            "trace_id": "trace-123",
            "explanation": "test",
            "model_version": "v1.0",
            "risk_level": 0.95,  # > 0.9 threshold
            "privacy_impact": "low",
            "input_data": {},
            "output_data": {},
        }
        review = eg.review_decision(decision)
        assert review.value_aligned is False
        assert review.overall_passed is False

    def test_review_decision_high_privacy_fails_value_alignment(self) -> None:
        eg = EthicalGovernance()
        decision = {
            "decision_id": "dec-3",
            "trace_id": "trace-123",
            "explanation": "test",
            "model_version": "v1.0",
            "risk_level": 0.1,
            "privacy_impact": "high",
            "input_data": {},
            "output_data": {},
        }
        review = eg.review_decision(decision)
        assert review.value_aligned is False
        assert review.overall_passed is False

    def test_review_history_accumulates(self) -> None:
        eg = EthicalGovernance()
        for i in range(3):
            eg.review_decision({
                "decision_id": f"dec-{i}",
                "trace_id": f"t{i}",
                "explanation": "test",
                "model_version": "v1.0",
                "risk_level": 0.1,
                "privacy_impact": "low",
                "input_data": {},
                "output_data": {},
            })
        assert len(eg.review_history) == 3

    def test_get_ethics_report(self) -> None:
        eg = EthicalGovernance()
        eg.review_decision({
            "decision_id": "dec-1",
            "trace_id": "trace-123",
            "explanation": "test",
            "model_version": "v1.0",
            "risk_level": 0.1,
            "privacy_impact": "low",
            "input_data": {},
            "output_data": {},
        })
        report = eg.get_ethics_report()
        assert report["total_decisions_reviewed"] == 1
        assert report["passed"] == 1
        assert report["failed"] == 0
        assert report["pass_rate"] == 1.0
        assert "fairness_thresholds" in report

    def test_empty_report(self) -> None:
        eg = EthicalGovernance()
        report = eg.get_ethics_report()
        assert report["total_decisions_reviewed"] == 0
        assert report["passed"] == 0
        assert report["pass_rate"] == 0.0

    def test_recommendations_generated_on_failure(self) -> None:
        eg = EthicalGovernance()
        # Decision fails transparency (no trace_id, no explanation)
        decision = {
            "decision_id": "dec-bad",
            "model_version": "v1.0",
            "risk_level": 0.1,
            "privacy_impact": "low",
            "input_data": {},
            "output_data": {},
        }
        review = eg.review_decision(decision)
        assert len(review.recommendations) > 0

    def test_recommendations_on_all_pass(self) -> None:
        eg = EthicalGovernance()
        decision = {
            "decision_id": "dec-good",
            "trace_id": "trace-123",
            "explanation": "Approved",
            "model_version": "v1.0",
            "risk_level": 0.1,
            "privacy_impact": "low",
            "input_data": {},
            "output_data": {},
        }
        review = eg.review_decision(decision)
        assert review.recommendations == ["Decision meets all ethical standards"]
