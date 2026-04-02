# ---
# domain: D-Governance
# layer: test
# status: active
# ---
from __future__ import annotations

import json
import sqlite3

from organs.D_Governance.organs.governance.governance_engine import (
    GovernanceEngine,
    PolicyType,
    Priority,
)


def test_resolve_conflicts_keeps_policy_ids_in_serialized_payload(tmp_path) -> None:
    db_path = tmp_path / "governance_engine.db"
    engine = GovernanceEngine(db_path=str(db_path))

    low_priority = engine.register_policy(
        name="low-priority",
        policy_type=PolicyType.CUSTOM,
        rules=[{"type": "allow"}],
        priority=Priority.LOW,
    )
    high_priority = engine.register_policy(
        name="high-priority",
        policy_type=PolicyType.CUSTOM,
        rules=[{"type": "deny"}],
        priority=Priority.HIGH,
    )

    resolution = engine.resolve_conflicts([low_priority.id, high_priority.id], strategy="priority")
    payload = resolution.to_dict()

    assert payload["policy_ids"] == [low_priority.id, high_priority.id]
    assert "policy_ids_json" not in payload
    assert payload["resolved_policy_id"] == high_priority.id

    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            "SELECT policy_ids_json FROM conflict_resolutions WHERE conflict_id = ?",
            (resolution.conflict_id,),
        ).fetchone()

    assert row is not None
    assert json.loads(row[0]) == [low_priority.id, high_priority.id]
