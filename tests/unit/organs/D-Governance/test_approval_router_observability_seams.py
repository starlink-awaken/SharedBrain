from __future__ import annotations

"""
# ---
# Type: Test
# Status: ACTIVE
# Version: 1.0.0
# Authority: organs/D_Governance/AGENTS.md
# Layer: tests/unit
# Domain: D-Governance
# ---
"""

import ast
from pathlib import Path
from types import SimpleNamespace

from organs.D_Governance.organs.voting import approval_router_observability as observability_module
from organs.D_Governance.organs.voting.approval_router_observability import ApprovalObservability

ROOT = Path(__file__).resolve().parents[4]
APPROVAL_ROUTER_PATH = (
    ROOT / "organs" / "D_Governance" / "organs" / "voting" / "approval_router.py"
)


def _approval_router_method_names() -> set[str]:
    module = ast.parse(APPROVAL_ROUTER_PATH.read_text(encoding="utf-8"))
    approval_router = next(
        node
        for node in module.body
        if isinstance(node, ast.ClassDef) and node.name == "ApprovalRouter"
    )
    return {
        node.name
        for node in approval_router.body
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
    }


class _AuditStub:
    def __init__(self) -> None:
        self.entries: list[dict[str, object]] = []

    def log_operation(
        self,
        operation_type: str,
        actor: str,
        target: str,
        changes: dict[str, object],
        **_: object,
    ) -> None:
        self.entries.append(
            {
                "operation_type": operation_type,
                "actor": actor,
                "target": target,
                "changes": changes,
            }
        )


def test_approval_router_observability_surface_lives_in_helper_module() -> None:
    assert "_log_to_audit" not in _approval_router_method_names()


def test_approval_observability_logs_decision_to_audit_trail() -> None:
    audit = _AuditStub()
    observability = ApprovalObservability(audit_trail=audit)

    observability.log_decision(
        request_id="req-1",
        decision="approved",
        reason="Looks good",
        approver="@Prime",
    )

    assert audit.entries == [
        {
            "operation_type": "decision.approved",
            "actor": "@Prime",
            "target": "req-1",
            "changes": {
                "decision": "approved",
                "reason": "Looks good",
                "request_id": "req-1",
            },
        }
    ]


def test_approval_observability_emits_decision_event(monkeypatch) -> None:
    published: list[dict[str, object]] = []

    class _FakeEventBus:
        @staticmethod
        def get_instance() -> _FakeEventBus:
            return _FakeEventBus()

        def publish(self, event: dict[str, object]) -> None:
            published.append(event)

    fake_module = SimpleNamespace(
        EventBus=_FakeEventBus,
        make_event=lambda event_type, source, payload: {
            "event_type": event_type,
            "source": source,
            "payload": payload,
        },
    )
    original_import_module = observability_module.importlib.import_module

    def _fake_import_module(name: str) -> object:
        if name == "organs.D_Execution.organs.engine.event_bus":
            return fake_module
        return original_import_module(name)

    monkeypatch.setattr(observability_module.importlib, "import_module", _fake_import_module)

    observability = ApprovalObservability()
    observability.emit_decision_recorded(
        request_id="req-1",
        decision="approved",
        approver="@Prime",
    )

    assert published == [
        {
            "event_type": "approval.granted",
            "source": "approval_router",
            "payload": {
                "request_id": "req-1",
                "decision": "approved",
                "approver": "@Prime",
            },
        }
    ]
