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
import sqlite3
import uuid
from datetime import UTC, datetime
from pathlib import Path

from organs.D_Governance.organs.voting.approval_router import (
    STATUS_PENDING,
    STATUS_ROUTED,
    ApprovalRequest,
    Decision,
)
from organs.D_Governance.organs.voting.approval_router_persistence import ApprovalPersistence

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


def test_approval_router_persistence_surface_lives_in_helper_module() -> None:
    forbidden_methods = {
        "_init_db",
        "_db_insert_request",
        "_db_update_request",
        "_db_insert_decision",
    }

    method_names = _approval_router_method_names()

    assert forbidden_methods.isdisjoint(method_names)


def test_persistence_helper_writes_request_and_decision_rows(tmp_path) -> None:
    db_path = tmp_path / "approvals.db"
    persistence = ApprovalPersistence(str(db_path))
    request = ApprovalRequest(
        id=str(uuid.uuid4()),
        type="architecture",
        payload={"title": "Use async workers"},
        requester="team-a",
        status=STATUS_PENDING,
    )

    persistence.insert_request(request)
    request.status = STATUS_ROUTED
    request.committee_id = "arch-board"
    request.updated_at = datetime.now(UTC)
    persistence.update_request(request)
    persistence.insert_decision(
        Decision(
            id=str(uuid.uuid4()),
            request_id=request.id,
            decision="routed",
            reason="Routed to arch-board",
            approver="system",
        )
    )

    with sqlite3.connect(db_path) as conn:
        request_row = conn.execute(
            "SELECT status, committee_id FROM approval_requests WHERE id = ?",
            (request.id,),
        ).fetchone()
        decision_row = conn.execute(
            "SELECT decision FROM approval_decisions WHERE request_id = ?",
            (request.id,),
        ).fetchone()

    assert request_row == (STATUS_ROUTED, "arch-board")
    assert decision_row == ("routed",)


def test_persistence_helper_close_is_idempotent(tmp_path) -> None:
    persistence = ApprovalPersistence(str(tmp_path / "approvals.db"))

    persistence.close()
    persistence.close()
