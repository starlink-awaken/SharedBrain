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
# Test Approval Router Audit ≡ Test
# 内涵 ≝ {Test, Approval, Router, Audit}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestApprovalRouterAudit)}
# 功能 ⊢ {Test_Approval, Approval_Router, Router_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

"""Tests for ApprovalRouter audit trail integration."""


from organs.D_Governance.organs.approval_router import ApprovalRouter

# ---------------------------------------------------------------------------
# Minimal audit trail stub
# ---------------------------------------------------------------------------


class _AuditStub:
    """Captures log_operation calls for test assertions."""

    def __init__(self) -> None:
        self.entries: list[dict] = []

    def log_operation(
        self,
        operation_type: str,
        actor: str,
        target: str,
        changes: dict,
        **kwargs,
    ) -> None:
        self.entries.append(
            {
                "operation_type": operation_type,
                "actor": actor,
                "target": target,
                "changes": changes,
            }
        )


class _FailingAudit:
    """Always raises on log_operation to test error handling."""

    def log_operation(self, **kwargs) -> None:
        raise RuntimeError("audit backend unavailable")


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestApprovalRouterAuditIntegration:
    """Verify optional audit_trail wiring in ApprovalRouter."""

    def test_init_without_audit_trail(self) -> None:
        """Default construction without audit_trail should still work."""
        router = ApprovalRouter()
        assert router._audit_trail is None

    def test_init_with_audit_trail(self) -> None:
        """Audit trail object is stored when provided."""
        stub = _AuditStub()
        router = ApprovalRouter(audit_trail=stub)
        assert router._audit_trail is stub

    def test_record_decision_logs_to_audit(self) -> None:
        """record_decision should auto-log to audit trail when configured."""
        stub = _AuditStub()
        router = ApprovalRouter(audit_trail=stub)

        req = router.submit_request("policy", {"title": "test"}, "alice")
        router.route_to_committee(req.id, "cto-committee")
        result = router.record_decision(req.id, "approved", "Looks good", "@Prime")

        assert result is True
        # At least one audit entry should reference this request
        matching = [e for e in stub.entries if e["target"] == req.id]
        assert len(matching) >= 1
        entry = matching[-1]
        assert entry["operation_type"] == "decision.approved"
        assert entry["actor"] == "@Prime"
        assert entry["changes"]["decision"] == "approved"
        assert entry["changes"]["reason"] == "Looks good"

    def test_record_decision_rejected_logs_to_audit(self) -> None:
        """Rejected decisions are also logged."""
        stub = _AuditStub()
        router = ApprovalRouter(audit_trail=stub)

        req = router.submit_request("budget", {"amount": 5000}, "bob")
        router.route_to_committee(req.id, "finance")
        router.record_decision(req.id, "rejected", "Over budget", "cfo")

        matching = [e for e in stub.entries if e["target"] == req.id]
        assert len(matching) >= 1
        assert matching[-1]["operation_type"] == "decision.rejected"
        assert matching[-1]["actor"] == "cfo"

    def test_audit_trail_failure_does_not_break_decision(self) -> None:
        """If audit trail raises, the decision should still succeed."""
        failing = _FailingAudit()
        router = ApprovalRouter(audit_trail=failing)

        req = router.submit_request("ops", {"action": "deploy"}, "dev")
        router.route_to_committee(req.id, "ops-committee")
        result = router.record_decision(req.id, "approved", "Ship it", "lead")

        assert result is True
        assert router.get_request(req.id).status == "approved"

    def test_no_audit_logging_without_trail(self) -> None:
        """Without audit_trail, record_decision still works normally."""
        router = ApprovalRouter()

        req = router.submit_request("arch", {"rfc": "RFC-042"}, "team-a")
        router.route_to_committee(req.id, "arch-committee")
        result = router.record_decision(req.id, "approved", "Approved", "architect")

        assert result is True
        assert router.get_request(req.id).status == "approved"
