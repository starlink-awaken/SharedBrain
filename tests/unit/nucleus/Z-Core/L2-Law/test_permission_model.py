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
# Test Permission Model ≡ Test
# 内涵 ≝ {Test, Permission, Model}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPermissionModel)}
# 功能 ⊢ {Test_Permission, Permission_Model, Model_Init}
# =============================================================================

# ---
# domain: Z-Core
# layer: law
# status: active
# ---
"""Tests for permission_model — PermissionAction, PermissionRule, RoleDefinition, IPermissionChecker."""

import pytest

from nucleus.Z_Core.L2_Law.permission_model import (
    IPermissionChecker,
    PermissionAction,
    PermissionRule,
    RoleDefinition,
)

# ---------------------------------------------------------------------------
# PermissionAction enum
# ---------------------------------------------------------------------------

class TestPermissionAction:
    def test_read_value(self) -> None:
        assert PermissionAction.READ.value == "read"

    def test_write_value(self) -> None:
        assert PermissionAction.WRITE.value == "write"

    def test_execute_value(self) -> None:
        assert PermissionAction.EXECUTE.value == "execute"

    def test_admin_value(self) -> None:
        assert PermissionAction.ADMIN.value == "admin"

    def test_member_count(self) -> None:
        assert len(PermissionAction) == 4

    def test_lookup_by_value(self) -> None:
        assert PermissionAction("read") is PermissionAction.READ

    def test_invalid_value_raises(self) -> None:
        with pytest.raises(ValueError):
            PermissionAction("superadmin")


# ---------------------------------------------------------------------------
# PermissionRule dataclass
# ---------------------------------------------------------------------------

class TestPermissionRule:
    def test_creation(self) -> None:
        rule = PermissionRule(
            role="admin",
            resource_pattern="bos://*",
            actions=[PermissionAction.ADMIN],
        )
        assert rule.role == "admin"
        assert rule.resource_pattern == "bos://*"
        assert rule.actions == [PermissionAction.ADMIN]

    def test_default_effect(self) -> None:
        rule = PermissionRule("viewer", "bos://docs/*", [PermissionAction.READ])
        assert rule.effect == "allow"

    def test_deny_effect(self) -> None:
        rule = PermissionRule("guest", "bos://secret/*", [], effect="deny")
        assert rule.effect == "deny"

    def test_multiple_actions(self) -> None:
        actions = [PermissionAction.READ, PermissionAction.WRITE]
        rule = PermissionRule("editor", "bos://content/*", actions)
        assert len(rule.actions) == 2

    def test_equality(self) -> None:
        a = PermissionRule("r", "p", [PermissionAction.READ])
        b = PermissionRule("r", "p", [PermissionAction.READ])
        assert a == b

    def test_inequality(self) -> None:
        a = PermissionRule("r", "p", [PermissionAction.READ])
        b = PermissionRule("r", "p", [PermissionAction.WRITE])
        assert a != b


# ---------------------------------------------------------------------------
# RoleDefinition dataclass
# ---------------------------------------------------------------------------

class TestRoleDefinition:
    def test_creation(self) -> None:
        perms = [PermissionRule("admin", "*", [PermissionAction.ADMIN])]
        rd = RoleDefinition(role_id="admin", name="Administrator", permissions=perms)
        assert rd.role_id == "admin"
        assert rd.name == "Administrator"
        assert rd.permissions == perms

    def test_default_parent_role(self) -> None:
        rd = RoleDefinition("viewer", "Viewer", [])
        assert rd.parent_role is None

    def test_parent_role_inheritance(self) -> None:
        rd = RoleDefinition("editor", "Editor", [], parent_role="viewer")
        assert rd.parent_role == "viewer"

    def test_empty_permissions(self) -> None:
        rd = RoleDefinition("none", "No Access", [])
        assert rd.permissions == []

    def test_equality(self) -> None:
        a = RoleDefinition("r1", "R1", [])
        b = RoleDefinition("r1", "R1", [])
        assert a == b

    def test_inequality(self) -> None:
        a = RoleDefinition("r1", "R1", [])
        b = RoleDefinition("r2", "R2", [])
        assert a != b


# ---------------------------------------------------------------------------
# IPermissionChecker ABC
# ---------------------------------------------------------------------------

class _StubChecker(IPermissionChecker):
    """Concrete stub implementing IPermissionChecker."""

    def __init__(self, roles: list[RoleDefinition] | None = None) -> None:
        self._roles = roles or []

    def check(self, role: str, resource: str, action: PermissionAction) -> bool:
        for rd in self._roles:
            if rd.role_id == role:
                for perm in rd.permissions:
                    if action in perm.actions and perm.effect == "allow":
                        return True
        return False

    def list_roles(self) -> list[RoleDefinition]:
        return list(self._roles)


class TestIPermissionChecker:
    def test_cannot_instantiate_abc(self) -> None:
        with pytest.raises(TypeError):
            IPermissionChecker()  # type: ignore[abstract]

    def test_stub_is_instance(self) -> None:
        assert isinstance(_StubChecker(), IPermissionChecker)

    def test_check_allowed(self) -> None:
        role = RoleDefinition(
            "admin", "Admin",
            [PermissionRule("admin", "*", [PermissionAction.ADMIN])],
        )
        checker = _StubChecker([role])
        assert checker.check("admin", "bos://any", PermissionAction.ADMIN) is True

    def test_check_denied_no_role(self) -> None:
        checker = _StubChecker([])
        assert checker.check("ghost", "bos://x", PermissionAction.READ) is False

    def test_check_denied_wrong_action(self) -> None:
        role = RoleDefinition(
            "viewer", "Viewer",
            [PermissionRule("viewer", "*", [PermissionAction.READ])],
        )
        checker = _StubChecker([role])
        assert checker.check("viewer", "bos://x", PermissionAction.WRITE) is False

    def test_list_roles_empty(self) -> None:
        checker = _StubChecker()
        assert checker.list_roles() == []

    def test_list_roles(self) -> None:
        roles = [
            RoleDefinition("r1", "R1", []),
            RoleDefinition("r2", "R2", []),
        ]
        checker = _StubChecker(roles)
        assert len(checker.list_roles()) == 2
