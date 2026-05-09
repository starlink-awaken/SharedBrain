"""
---
Type: Tests
Status: ACTIVE
Layer: L3-Immunity
Summary: Unit tests for the rbac module — Decision dataclass, is_allowed(),
         default_policy(), ensure_policy_shape().
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

import importlib.util

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Rbac Module ≡ Test
# 内涵 ≝ {Test, Rbac, Module}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestRbacModule)}
# 功能 ⊢ {Test_Rbac, Rbac_Module, Module_Init}
# =============================================================================
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

@pytest.fixture(autouse=True)
def _set_bos_test_mode(monkeypatch):
    monkeypatch.setenv("BOS_TEST_MODE", "1")

from organs.D_Immunity.organs.rbac import (
    ACTIONS,
    RESOURCES,
    ROLES,
    Decision,
    default_policy,
    ensure_policy_shape,
    is_allowed,
)

# ---------------------------------------------------------------------------
# default_policy() tests
# ---------------------------------------------------------------------------


def test_default_policy_has_all_roles():
    p = default_policy()
    for role in ROLES:
        assert role in p, f"Role '{role}' missing from default_policy"


def test_admin_has_all_permissions():
    p = default_policy()
    for resource in RESOURCES:
        for action in ACTIONS:
            d = is_allowed("admin", resource, action, policy=p)
            assert d.allowed, f"admin should have {action} on {resource}"


def test_reviewer_read_only_for_files():
    p = default_policy()
    assert is_allowed("reviewer", "file", "read", policy=p).allowed
    assert not is_allowed("reviewer", "file", "write", policy=p).allowed
    assert not is_allowed("reviewer", "file", "delete", policy=p).allowed


def test_developer_no_delete():
    p = default_policy()
    for resource in RESOURCES:
        d = is_allowed("developer", resource, "delete", policy=p)
        assert not d.allowed, f"developer should not have delete on {resource}"


def test_executor_workspace_execute():
    p = default_policy()
    assert is_allowed("executor", "workspace", "execute", policy=p).allowed


# ---------------------------------------------------------------------------
# is_allowed() decision tests
# ---------------------------------------------------------------------------


def test_unknown_role_denied():
    d = is_allowed("superadmin", "file", "read")
    assert not d.allowed
    assert d.reason == "unknown_role"


def test_unknown_resource_denied():
    d = is_allowed("admin", "database", "read")
    assert not d.allowed
    assert d.reason == "unknown_resource"


def test_unknown_action_denied():
    d = is_allowed("admin", "file", "hack")
    assert not d.allowed
    assert d.reason == "unknown_action"


def test_decision_allowed_returns_true():
    d = is_allowed("admin", "file", "write")
    assert isinstance(d, Decision)
    assert d.allowed is True
    assert d.role == "admin"
    assert d.resource == "file"
    assert d.action == "write"


def test_decision_denied_reason_set():
    d = is_allowed("reviewer", "file", "write")
    assert not d.allowed
    assert d.reason != ""


def test_case_insensitive_normalization():
    """Role/resource/action matching must be case-insensitive."""
    d = is_allowed("ADMIN", "FILE", "READ")
    assert d.allowed


def test_custom_policy_overrides_default():
    custom = {
        "admin": {"file": {"read"}},
    }
    d = is_allowed("admin", "file", "write", policy=custom)
    assert not d.allowed


def test_empty_policy_denies_all():
    # When a role exists in ROLES but has no permissions in a custom policy,
    # it should be denied. Pass a policy that has the role key but empty resources.
    custom_empty = {"admin": {}}
    d = is_allowed("admin", "file", "read", policy=custom_empty)
    assert not d.allowed


# ---------------------------------------------------------------------------
# ensure_policy_shape() tests
# ---------------------------------------------------------------------------


def test_ensure_policy_shape_normalizes_case():
    raw = {"ADMIN": {"FILE": {"READ", "WRITE"}}}
    normalized = ensure_policy_shape(raw)
    assert "admin" in normalized
    assert "file" in normalized["admin"]
    assert "read" in normalized["admin"]["file"]


def test_ensure_policy_shape_strips_whitespace():
    raw = {" admin ": {" file ": {" read "}}}
    normalized = ensure_policy_shape(raw)
    assert "admin" in normalized
    assert "file" in normalized["admin"]
    assert "read" in normalized["admin"]["file"]


def test_ensure_policy_shape_empty_input():
    result = ensure_policy_shape({})
    assert result == {}


def test_ensure_policy_shape_skips_empty_role():
    raw = {"": {"file": {"read"}}, "admin": {"file": {"write"}}}
    result = ensure_policy_shape(raw)
    assert "" not in result
    assert "admin" in result
