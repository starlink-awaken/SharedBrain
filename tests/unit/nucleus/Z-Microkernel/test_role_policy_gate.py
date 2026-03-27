# ---
# domain: nucleus
# layer: test
# status: active
# ---
from __future__ import annotations

from nucleus.Z_Microkernel.syscall.role_policy_gate import RolePolicyGate


def _role_state(role_id: str = "@architect") -> dict[str, object]:
    return {
        "role_id": role_id,
        "binding_strategy": "on_demand",
        "current_worker": "worker-1",
        "current_task_id": "TASK_1",
        "session_id": "sess-1",
        "last_active": "2026-03-16T12:10:00Z",
        "accumulated_load": 0.1,
        "version": 1,
    }


def test_gate_denies_without_runtime_state() -> None:
    decision = RolePolicyGate().evaluate(
        None,
        [],
        resource="bos://governance/approval/submit",
        action="submit",
    )

    assert decision.allowed is False
    assert decision.effect == "deny"


def test_gate_allows_matching_policy() -> None:
    decision = RolePolicyGate().evaluate(
        _role_state(),
        [
            {
                "role_id": "@architect",
                "resource": "bos://governance/approval/*",
                "action": "submit",
                "effect": "allow",
            }
        ],
        resource="bos://governance/approval/submit",
        action="submit",
    )

    assert decision.allowed is True
    assert decision.effect == "allow"


def test_gate_returns_require_approval_for_guarded_policy() -> None:
    decision = RolePolicyGate().evaluate(
        _role_state(),
        [
            {
                "role_id": "@architect",
                "resource": "bos://governance/approval/*",
                "action": "submit",
                "effect": "require_approval",
                "required_approval_type": "architecture",
            }
        ],
        resource="bos://governance/approval/submit",
        action="submit",
    )

    assert decision.allowed is False
    assert decision.requires_approval is True
    assert decision.approval_type == "architecture"


def test_gate_star_does_not_match_multi_segment() -> None:
    """Security regression: bos://workers/* must NOT match bos://workers/foo/bar."""
    decision = RolePolicyGate().evaluate(
        _role_state(),
        [
            {
                "role_id": "@architect",
                "resource": "bos://workers/*",
                "action": "*",
                "effect": "allow",
            }
        ],
        resource="bos://workers/foo/bar",
        action="read",
    )

    assert decision.allowed is False
    assert decision.effect == "deny"


def test_gate_star_matches_single_segment() -> None:
    """bos://workers/* SHOULD match bos://workers/foo (single segment)."""
    decision = RolePolicyGate().evaluate(
        _role_state(),
        [
            {
                "role_id": "@architect",
                "resource": "bos://workers/*",
                "action": "*",
                "effect": "allow",
            }
        ],
        resource="bos://workers/foo",
        action="read",
    )

    assert decision.allowed is True
    assert decision.effect == "allow"


def test_gate_preserves_explicit_deny_precedence() -> None:
    decision = RolePolicyGate().evaluate(
        _role_state(),
        [
            {
                "role_id": "@architect",
                "resource": "bos://governance/approval/*",
                "action": "submit",
                "effect": "allow",
            },
            {
                "role_id": "@architect",
                "resource": "bos://governance/approval/submit",
                "action": "submit",
                "effect": "deny",
                "reason": "blocked for maintenance",
            },
        ],
        resource="bos://governance/approval/submit",
        action="submit",
    )

    assert decision.allowed is False
    assert decision.reason == "blocked for maintenance"
