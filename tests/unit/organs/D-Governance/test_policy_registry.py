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
# Test Policy Registry ≡ Test
# 内涵 ≝ {Test, Policy, Registry}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestPolicyRegistry)}
# 功能 ⊢ {Test_Policy, Policy_Registry, Registry_Init}
# =============================================================================


# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import pytest

pytestmark = pytest.mark.skip(reason="Module not yet implemented (M4)")



from organs.D_Governance.organs.policy_registry import Policy, PolicyEvalResult, PolicyRegistry


@pytest.fixture
def registry() -> PolicyRegistry:
    return PolicyRegistry()


def _make_policy(
    policy_id: str = "pol-1",
    name: str = "Test Policy",
    rules: list[dict] | None = None,
    **kwargs,
) -> Policy:
    return Policy(
        policy_id=policy_id,
        name=name,
        description=kwargs.pop("description", "A test policy"),
        rules=rules or [],
        **kwargs,
    )


# ------------------------------------------------------------------
# CRUD
# ------------------------------------------------------------------


def test_register_policy(registry: PolicyRegistry) -> None:
    policy = _make_policy()
    registry.register_policy(policy)
    retrieved = registry.get_policy("pol-1")
    assert retrieved is not None
    assert retrieved.name == "Test Policy"
    assert retrieved.status == "active"


def test_register_policy_update_version(registry: PolicyRegistry) -> None:
    registry.register_policy(_make_policy())
    registry.register_policy(_make_policy())
    p = registry.get_policy("pol-1")
    assert p is not None
    assert p.version == "1.1.0"


def test_get_policy_not_found(registry: PolicyRegistry) -> None:
    assert registry.get_policy("nonexistent") is None


def test_list_active_policies(registry: PolicyRegistry) -> None:
    registry.register_policy(_make_policy("p1", "P1"))
    registry.register_policy(_make_policy("p2", "P2"))
    registry.register_policy(_make_policy("p3", "P3"))
    registry.suspend_policy("p2")
    active = registry.list_active_policies()
    ids = {p.policy_id for p in active}
    assert ids == {"p1", "p3"}


# ------------------------------------------------------------------
# Suspend / retire
# ------------------------------------------------------------------


def test_suspend_policy(registry: PolicyRegistry) -> None:
    registry.register_policy(_make_policy())
    assert registry.suspend_policy("pol-1") is True
    assert registry.get_policy("pol-1").status == "suspended"


def test_suspend_already_suspended(registry: PolicyRegistry) -> None:
    registry.register_policy(_make_policy())
    registry.suspend_policy("pol-1")
    assert registry.suspend_policy("pol-1") is False


def test_retire_policy(registry: PolicyRegistry) -> None:
    registry.register_policy(_make_policy())
    assert registry.retire_policy("pol-1") is True
    assert registry.get_policy("pol-1").status == "retired"


# ------------------------------------------------------------------
# Evaluation
# ------------------------------------------------------------------


def test_can_execute_allowed(registry: PolicyRegistry) -> None:
    registry.register_policy(_make_policy(rules=[{"type": "allow_action", "action": "deploy"}]))
    result = registry.can_execute("pol-1", actor="alice", action="deploy")
    assert result.allowed is True
    assert result.reason == "allowed"


def test_can_execute_denied_by_actor(registry: PolicyRegistry) -> None:
    rules = [{"type": "deny_actor", "actor": "mallory"}]
    registry.register_policy(_make_policy(rules=rules))
    result = registry.can_execute("pol-1", actor="mallory", action="deploy")
    assert result.allowed is False
    assert "denied" in result.reason


def test_can_execute_require_context_missing(registry: PolicyRegistry) -> None:
    rules = [{"type": "require_context", "key": "approval_token"}]
    registry.register_policy(_make_policy(rules=rules))
    result = registry.can_execute("pol-1", actor="alice", action="deploy", context={})
    assert result.allowed is False
    assert "approval_token" in result.reason
    assert len(result.conditions) == 1


# ------------------------------------------------------------------
# Enforcement & history
# ------------------------------------------------------------------


def test_enforce_logs_result(registry: PolicyRegistry) -> None:
    registry.register_policy(_make_policy())
    result = registry.enforce("pol-1", actor="alice", action="read")
    assert isinstance(result, PolicyEvalResult)
    assert result.allowed is True


def test_get_policy_history(registry: PolicyRegistry) -> None:
    registry.register_policy(_make_policy())
    registry.register_policy(_make_policy())
    registry.suspend_policy("pol-1")
    history = registry.get_policy_history("pol-1")
    assert len(history) == 3
    actions = [h["action"] for h in history]
    assert actions == ["registered", "updated", "suspended"]
