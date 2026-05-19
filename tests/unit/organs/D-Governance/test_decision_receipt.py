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
# Test Decision Receipt ≡ Test
# 内涵 ≝ {Test, Decision, Receipt}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestDecisionReceipt)}
# 功能 ⊢ {Test_Decision, Decision_Receipt, Receipt_Init}
# =============================================================================


# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import pytest

pytestmark = pytest.mark.skip(reason="Module not yet implemented (M4)")



from organs.D_Governance.organs.decision_receipt import DecisionReceipt, DecisionReceiptManager


@pytest.fixture()
def manager() -> DecisionReceiptManager:
    return DecisionReceiptManager()


def _make_receipt(mgr: DecisionReceiptManager, **overrides) -> DecisionReceipt:
    defaults = {
        "request_id": "req-001",
        "decision": "approved",
        "rationale": "meets policy",
        "decided_by": "admin",
        "change_summary": "enable feature X",
    }
    defaults.update(overrides)
    return mgr.create_receipt(**defaults)


# ------------------------------------------------------------------
# Creation
# ------------------------------------------------------------------

class TestCreateReceipt:
    def test_create_receipt(self, manager: DecisionReceiptManager) -> None:
        r = _make_receipt(manager)
        assert r.receipt_id
        assert r.request_id == "req-001"
        assert r.decision == "approved"
        assert r.rationale == "meets policy"
        assert r.decided_by == "admin"
        assert r.decided_at  # ISO timestamp present
        assert r.change_summary == "enable feature X"
        assert r.fingerprint  # non-empty HMAC

    def test_create_receipt_generates_unique_ids(self, manager: DecisionReceiptManager) -> None:
        r1 = _make_receipt(manager)
        r2 = _make_receipt(manager)
        assert r1.receipt_id != r2.receipt_id

    def test_create_receipt_invalid_decision(self, manager: DecisionReceiptManager) -> None:
        with pytest.raises(ValueError, match="Invalid decision"):
            _make_receipt(manager, decision="maybe")


# ------------------------------------------------------------------
# Verification
# ------------------------------------------------------------------

class TestVerifyReceipt:
    def test_verify_receipt_valid(self, manager: DecisionReceiptManager) -> None:
        r = _make_receipt(manager)
        assert manager.verify_receipt(r) is True

    def test_verify_receipt_tampered_rationale(self, manager: DecisionReceiptManager) -> None:
        r = _make_receipt(manager)
        r.rationale = "tampered rationale"
        assert manager.verify_receipt(r) is False

    def test_verify_receipt_tampered_decision(self, manager: DecisionReceiptManager) -> None:
        r = _make_receipt(manager)
        r.decision = "rejected"
        assert manager.verify_receipt(r) is False


# ------------------------------------------------------------------
# Retrieval
# ------------------------------------------------------------------

class TestGetReceipt:
    def test_get_receipt(self, manager: DecisionReceiptManager) -> None:
        r = _make_receipt(manager)
        fetched = manager.get_receipt(r.receipt_id)
        assert fetched is not None
        assert fetched.receipt_id == r.receipt_id

    def test_get_receipt_not_found(self, manager: DecisionReceiptManager) -> None:
        assert manager.get_receipt("nonexistent-id") is None


# ------------------------------------------------------------------
# Listing / filtering
# ------------------------------------------------------------------

class TestListReceipts:
    def test_list_receipts_no_filter(self, manager: DecisionReceiptManager) -> None:
        _make_receipt(manager, request_id="r1")
        _make_receipt(manager, request_id="r2")
        assert len(manager.list_receipts()) == 2

    def test_list_receipts_filter_by_decision(self, manager: DecisionReceiptManager) -> None:
        _make_receipt(manager, decision="approved")
        _make_receipt(manager, decision="rejected")
        _make_receipt(manager, decision="approved")
        approved = manager.list_receipts(filter_by={"decision": "approved"})
        assert len(approved) == 2
        assert all(r.decision == "approved" for r in approved)

    def test_list_receipts_filter_by_decided_by(self, manager: DecisionReceiptManager) -> None:
        _make_receipt(manager, decided_by="alice")
        _make_receipt(manager, decided_by="bob")
        _make_receipt(manager, decided_by="alice")
        alice = manager.list_receipts(filter_by={"decided_by": "alice"})
        assert len(alice) == 2
        assert all(r.decided_by == "alice" for r in alice)
