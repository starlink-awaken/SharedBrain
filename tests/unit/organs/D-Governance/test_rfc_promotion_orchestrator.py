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
# Test Rfc Promotion Orchestrator ≡ Test
# 内涵 ≝ {Test, Rfc, Promotion, Orchestrator}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestRfcPromotionOrchestrator)}
# 功能 ⊢ {Test_Rfc, Rfc_Promotion, Promotion_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import pytest

from organs.D_Governance.organs.decision_receipt import DecisionReceiptManager
from organs.D_Governance.organs.policy_registry import PolicyRegistry
from organs.D_Governance.organs.rfc_promotion_orchestrator import RFCPromotionOrchestrator


@pytest.fixture()
def registry() -> PolicyRegistry:
    return PolicyRegistry()


@pytest.fixture()
def receipt_manager() -> DecisionReceiptManager:
    return DecisionReceiptManager()


@pytest.fixture()
def orchestrator(registry: PolicyRegistry, receipt_manager: DecisionReceiptManager) -> RFCPromotionOrchestrator:
    return RFCPromotionOrchestrator(policy_registry=registry, receipt_manager=receipt_manager)


# ------------------------------------------------------------------
# Tests
# ------------------------------------------------------------------


def test_promote_rfc_creates_policy(
    orchestrator: RFCPromotionOrchestrator,
    registry: PolicyRegistry,
) -> None:
    rules = [{"type": "require_context", "key": "env"}]
    policy = orchestrator.promote_rfc("001", "Security Baseline", rules, "admin")

    assert policy.policy_id == "rfc-001"
    assert policy.name == "Security Baseline"
    assert policy.rules == rules

    stored = registry.get_policy("rfc-001")
    assert stored is not None
    assert stored.name == "Security Baseline"


def test_promote_rfc_creates_receipt(
    orchestrator: RFCPromotionOrchestrator,
    receipt_manager: DecisionReceiptManager,
) -> None:
    orchestrator.promote_rfc("002", "Logging Standard", [], "admin")

    receipts = receipt_manager.list_receipts(filter_by={"request_id": "002"})
    assert len(receipts) == 1
    assert receipts[0].decision == "approved"
    assert "RFC 002" in receipts[0].rationale


def test_promote_rfc_records_promotion(orchestrator: RFCPromotionOrchestrator) -> None:
    orchestrator.promote_rfc("003", "Naming Convention", [], "lead")

    promotions = orchestrator.get_promotions()
    assert len(promotions) == 1
    assert promotions[0]["rfc_id"] == "003"
    assert promotions[0]["policy_id"] == "rfc-003"
    assert "receipt_id" in promotions[0]
    assert "timestamp" in promotions[0]


def test_revoke_promotion(
    orchestrator: RFCPromotionOrchestrator,
    registry: PolicyRegistry,
) -> None:
    orchestrator.promote_rfc("004", "Data Retention", [], "admin")
    assert registry.get_policy("rfc-004") is not None

    result = orchestrator.revoke_promotion("rfc-004", "Superseded by RFC 010", "admin")
    assert result is True

    policy = registry.get_policy("rfc-004")
    assert policy is not None
    assert policy.status == "retired"


def test_revoke_promotion_creates_receipt(
    orchestrator: RFCPromotionOrchestrator,
    receipt_manager: DecisionReceiptManager,
) -> None:
    orchestrator.promote_rfc("005", "Access Control", [], "admin")
    orchestrator.revoke_promotion("rfc-005", "No longer needed", "ops")

    receipts = receipt_manager.list_receipts(filter_by={"request_id": "rfc-005"})
    assert len(receipts) == 1
    assert receipts[0].decision == "rejected"
    assert receipts[0].decided_by == "ops"


def test_revoke_nonexistent_policy(orchestrator: RFCPromotionOrchestrator) -> None:
    result = orchestrator.revoke_promotion("no-such-policy", "reason", "admin")
    assert result is False


def test_get_promotions_empty(orchestrator: RFCPromotionOrchestrator) -> None:
    assert orchestrator.get_promotions() == []


def test_multiple_promotions(orchestrator: RFCPromotionOrchestrator) -> None:
    orchestrator.promote_rfc("010", "First Policy", [{"type": "deny_actor", "actor": "x"}], "a")
    orchestrator.promote_rfc("011", "Second Policy", [], "b")

    promotions = orchestrator.get_promotions()
    assert len(promotions) == 2
    rfc_ids = {p["rfc_id"] for p in promotions}
    assert rfc_ids == {"010", "011"}
